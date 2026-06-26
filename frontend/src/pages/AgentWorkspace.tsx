import { useState } from 'react'
import { useQuery, useMutation } from '@tanstack/react-query'
import { agentsApi } from '../services/api'
import { Bot, Play, Zap, Shield, Clock, ChevronDown, ChevronRight } from 'lucide-react'
import FeedbackModal from '../components/common/FeedbackModal'
import ValidationBadge from '../components/common/ValidationBadge'
import type { FeedbackPrompt } from '../types'

export default function AgentWorkspace() {
  const [selectedAgent, setSelectedAgent] = useState<string>('')
  const [inputsJson, setInputsJson] = useState('{}')
  const [result, setResult] = useState<Record<string, unknown> | null>(null)
  const [feedbackPrompt, setFeedbackPrompt] = useState<FeedbackPrompt | null>(null)
  const [jsonError, setJsonError] = useState('')
  const [expanded, setExpanded] = useState<Record<string, boolean>>({})

  const { data: agentList } = useQuery({
    queryKey: ['agents'],
    queryFn: agentsApi.list,
  })

  const runMutation = useMutation({
    mutationFn: () => {
      let inputs = {}
      try {
        inputs = JSON.parse(inputsJson)
        setJsonError('')
      } catch {
        setJsonError('Invalid JSON inputs')
        throw new Error('Invalid JSON')
      }
      return agentsApi.run(selectedAgent, inputs)
    },
    onSuccess: (res) => {
      setResult(res)
      if (res._feedback_prompt) setFeedbackPrompt(res._feedback_prompt as FeedbackPrompt)
    },
  })

  const agents = agentList?.agents ?? []

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-white">AI Agent Workspace</h1>
        <p className="text-gray-400 mt-1">Run any agent directly with custom inputs</p>
      </div>

      {/* Agent Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
        {agents.map((agent: { name: string; description: string }) => (
          <button
            key={agent.name}
            onClick={() => setSelectedAgent(agent.name)}
            className={`p-4 rounded-2xl border text-left transition-all ${
              selectedAgent === agent.name
                ? 'border-brand-500/50 bg-brand-500/10'
                : 'border-gray-700 bg-gray-800/50 hover:border-gray-600 hover:bg-gray-800'
            }`}
          >
            <div className="flex items-center gap-2 mb-2">
              <div className={`w-8 h-8 rounded-xl flex items-center justify-center ${
                selectedAgent === agent.name ? 'bg-brand-500/20' : 'bg-gray-700'
              }`}>
                <Bot className={`w-4 h-4 ${selectedAgent === agent.name ? 'text-brand-400' : 'text-gray-400'}`} />
              </div>
              <span className={`font-medium text-sm ${selectedAgent === agent.name ? 'text-brand-300' : 'text-gray-200'}`}>
                {agent.name.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
              </span>
            </div>
            <p className="text-xs text-gray-400 line-clamp-2">{agent.description}</p>
          </button>
        ))}
      </div>

      {/* Runner */}
      {selectedAgent && (
        <div className="card">
          <h2 className="text-white font-semibold mb-4 flex items-center gap-2">
            <Zap className="w-4 h-4 text-brand-400" />
            Run: {selectedAgent.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
          </h2>

          <label className="block text-sm font-medium text-gray-300 mb-1.5">
            Inputs (JSON)
          </label>
          <textarea
            className={`input font-mono text-sm resize-none mb-1 ${jsonError ? 'border-red-500' : ''}`}
            rows={6}
            value={inputsJson}
            onChange={(e) => setInputsJson(e.target.value)}
            placeholder='{"industry": "health", "count": 3}'
          />
          {jsonError && <p className="text-red-400 text-xs mb-3">{jsonError}</p>}

          <button
            onClick={() => runMutation.mutate()}
            disabled={runMutation.isPending || !selectedAgent}
            className="btn-primary flex items-center gap-2"
          >
            <Play className="w-4 h-4" />
            {runMutation.isPending ? 'Running agent...' : 'Run Agent'}
          </button>
        </div>
      )}

      {/* Result */}
      {result && (
        <div className="card space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-white font-semibold flex items-center gap-2">
              <Bot className="w-4 h-4 text-brand-400" />
              Agent Output
            </h3>
            <div className="flex items-center gap-3">
              {!!result._validation && (
                <ValidationBadge validation={result._validation as never} compact />
              )}
              {result.confidence !== undefined && (
                <span className="text-xs text-gray-400">
                  Confidence: {Math.round((result.confidence as number) * 100)}%
                </span>
              )}
            </div>
          </div>

          {!!result._validation && !((result._validation as Record<string, unknown>).passed) && (
            <ValidationBadge validation={result._validation as never} />
          )}

          {/* Render top-level keys as expandable sections */}
          {Object.entries(result).filter(([k]) => !k.startsWith('_')).map(([key, val]) => (
            <div key={key} className="border border-gray-700 rounded-xl overflow-hidden">
              <button
                className="w-full flex items-center justify-between px-4 py-3 text-left hover:bg-gray-800/50"
                onClick={() => setExpanded(e => ({ ...e, [key]: !e[key] }))}
              >
                <span className="text-gray-200 font-medium text-sm capitalize">{key.replace(/_/g, ' ')}</span>
                {expanded[key] ? <ChevronDown className="w-4 h-4 text-gray-400" /> : <ChevronRight className="w-4 h-4 text-gray-400" />}
              </button>
              {expanded[key] && (
                <pre className="px-4 pb-4 text-xs text-gray-300 overflow-auto max-h-64 font-mono bg-gray-800/30">
                  {JSON.stringify(val, null, 2)}
                </pre>
              )}
            </div>
          ))}
        </div>
      )}

      {feedbackPrompt && (
        <FeedbackModal prompt={feedbackPrompt} onClose={() => setFeedbackPrompt(null)} />
      )}
    </div>
  )
}
