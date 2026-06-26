import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { startupsApi, agentsApi } from '../services/api'
import {
  Plus, Play, Zap, CheckCircle, Circle, ChevronRight,
  Bot, MessageSquare, TrendingUp, FileText, Palette, DollarSign,
  Scale, Rocket, BarChart3, Users,
} from 'lucide-react'
import FeedbackModal from '../components/common/FeedbackModal'
import ValidationBadge from '../components/common/ValidationBadge'
import type { Startup, FeedbackPrompt } from '../types'

const PIPELINE_STEPS = [
  { key: 'opportunity_found', label: 'Opportunity', agent: 'opportunity_hunter', icon: Zap },
  { key: 'market_analyzed', label: 'Market Analysis', agent: 'market_analyst', icon: BarChart3 },
  { key: 'business_designed', label: 'Business Model', agent: 'business_architect', icon: FileText },
  { key: 'product_planned', label: 'Product Design', agent: 'product_designer', icon: Bot },
  { key: 'brand_created', label: 'Brand', agent: 'branding_agent', icon: Palette },
  { key: 'marketing_ready', label: 'Marketing', agent: 'marketing_agent', icon: TrendingUp },
  { key: 'financials_modeled', label: 'Financials', agent: 'financial_agent', icon: DollarSign },
  { key: 'launch_ready', label: 'Launch Ready', agent: 'investor_readiness_agent', icon: Rocket },
]

export default function StartupBuilder() {
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const [newIndustry, setNewIndustry] = useState('technology')
  const [feedbackPrompt, setFeedbackPrompt] = useState<FeedbackPrompt | null>(null)
  const [agentResult, setAgentResult] = useState<Record<string, unknown> | null>(null)
  const [runningAgent, setRunningAgent] = useState<string | null>(null)
  const qc = useQueryClient()

  const { data: list } = useQuery({ queryKey: ['startups'], queryFn: startupsApi.list })
  const { data: startup } = useQuery<Startup>({
    queryKey: ['startup', selectedId],
    queryFn: () => startupsApi.get(selectedId!),
    enabled: !!selectedId,
  })

  const createMutation = useMutation({
    mutationFn: () => startupsApi.create({ industry: newIndustry }),
    onSuccess: (res) => {
      qc.invalidateQueries({ queryKey: ['startups'] })
      setSelectedId(res.startup_id)
    },
  })

  const pipelineMutation = useMutation({
    mutationFn: () => startupsApi.runPipeline(selectedId!),
    onSuccess: (res) => {
      qc.invalidateQueries({ queryKey: ['startup', selectedId] })
      if (res._feedback_prompt) setFeedbackPrompt(res._feedback_prompt)
    },
  })

  const debateMutation = useMutation({
    mutationFn: () => startupsApi.debate(selectedId!),
    onSuccess: (res) => {
      setAgentResult(res)
      if (res._feedback_prompt) setFeedbackPrompt(res._feedback_prompt as FeedbackPrompt)
      qc.invalidateQueries({ queryKey: ['startup', selectedId] })
    },
  })

  const runAgent = async (agentName: string) => {
    if (!selectedId) return
    setRunningAgent(agentName)
    try {
      const res = await startupsApi.runAgent(selectedId, agentName)
      setAgentResult(res)
      if (res._feedback_prompt) setFeedbackPrompt(res._feedback_prompt as FeedbackPrompt)
      qc.invalidateQueries({ queryKey: ['startup', selectedId] })
    } finally {
      setRunningAgent(null)
    }
  }

  const startups = list?.startups ?? []
  const bp = startup?.build_progress ?? {}
  const progress = Object.values(bp).filter(Boolean).length
  const total = Object.keys(bp).length || 8

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">Startup Builder</h1>
          <p className="text-gray-400 mt-1">Build your startup step by step with AI agents</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Startup List */}
        <div className="card space-y-3">
          <h2 className="text-white font-semibold text-sm">My Startups</h2>

          {startups.map((s: Partial<Startup>) => (
            <button
              key={s.id}
              onClick={() => setSelectedId(s.id!)}
              className={`w-full text-left p-3 rounded-xl transition-all text-sm ${
                selectedId === s.id
                  ? 'bg-brand-500/10 border border-brand-500/30 text-brand-300'
                  : 'bg-gray-800/50 hover:bg-gray-800 text-gray-300'
              }`}
            >
              <div className="font-medium truncate">{s.name || 'Unnamed'}</div>
              <div className="text-xs opacity-60 capitalize">{s.industry}</div>
            </button>
          ))}

          {/* Create New */}
          <div className="border-t border-gray-700 pt-3 space-y-2">
            <select
              className="input text-sm"
              value={newIndustry}
              onChange={(e) => setNewIndustry(e.target.value)}
            >
              {['technology','health','finance','ai','climate','education','gaming'].map(i => (
                <option key={i} value={i} className="capitalize">{i}</option>
              ))}
            </select>
            <button
              onClick={() => createMutation.mutate()}
              disabled={createMutation.isPending}
              className="btn-secondary w-full flex items-center justify-center gap-2 text-sm"
            >
              <Plus className="w-4 h-4" />
              New Startup
            </button>
          </div>
        </div>

        {/* Main Workspace */}
        <div className="lg:col-span-3 space-y-6">
          {!selectedId ? (
            <div className="card text-center py-16 text-gray-400">
              <Building2Icon />
              <p className="mt-3">Select or create a startup to begin building</p>
            </div>
          ) : startup ? (
            <>
              {/* Header */}
              <div className="card">
                <div className="flex items-center justify-between mb-4">
                  <div>
                    <h2 className="text-white font-bold text-xl">{startup.name || 'Unnamed Startup'}</h2>
                    <p className="text-gray-400 text-sm capitalize">{startup.industry} · {startup.stage}</p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => debateMutation.mutate()}
                      disabled={debateMutation.isPending}
                      className="btn-secondary flex items-center gap-2 text-sm"
                    >
                      <Users className="w-4 h-4" />
                      {debateMutation.isPending ? 'Debating...' : 'AI Debate'}
                    </button>
                    <button
                      onClick={() => pipelineMutation.mutate()}
                      disabled={pipelineMutation.isPending}
                      className="btn-primary flex items-center gap-2 text-sm"
                    >
                      <Play className="w-4 h-4" />
                      {pipelineMutation.isPending ? 'Running...' : 'Run Full Pipeline'}
                    </button>
                  </div>
                </div>

                {/* Progress Bar */}
                <div className="mb-2 flex items-center justify-between text-xs text-gray-400">
                  <span>Build Progress</span>
                  <span>{progress}/{total} complete</span>
                </div>
                <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-brand-500 to-purple-500 rounded-full transition-all"
                    style={{ width: `${(progress / total) * 100}%` }}
                  />
                </div>
              </div>

              {/* Pipeline Steps */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
                {PIPELINE_STEPS.map(({ key, label, agent, icon: Icon }) => {
                  const done = bp[key as keyof typeof bp] === true
                  const running = runningAgent === agent
                  return (
                    <button
                      key={key}
                      onClick={() => runAgent(agent)}
                      disabled={!!runningAgent}
                      className={`p-4 rounded-2xl border text-left transition-all group ${
                        done
                          ? 'border-emerald-500/30 bg-emerald-500/5'
                          : 'border-gray-700 bg-gray-800/50 hover:border-brand-500/40 hover:bg-gray-800'
                      }`}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <Icon className={`w-4 h-4 ${done ? 'text-emerald-400' : 'text-gray-400 group-hover:text-brand-400'}`} />
                        {done ? (
                          <CheckCircle className="w-4 h-4 text-emerald-400" />
                        ) : running ? (
                          <div className="w-4 h-4 border-2 border-brand-400 border-t-transparent rounded-full animate-spin" />
                        ) : (
                          <Circle className="w-4 h-4 text-gray-600" />
                        )}
                      </div>
                      <div className={`text-xs font-medium ${done ? 'text-emerald-300' : 'text-gray-300'}`}>
                        {label}
                      </div>
                    </button>
                  )
                })}
              </div>

              {/* Agent Result */}
              {agentResult && (
                <div className="card">
                  <div className="flex items-center gap-2 mb-3">
                    <Bot className="w-4 h-4 text-brand-400" />
                    <span className="text-white font-medium text-sm">Agent Output</span>
                    {!!agentResult._validation && (
                      <div className="ml-auto">
                        <ValidationBadge
                          validation={agentResult._validation as never}
                          compact
                        />
                      </div>
                    )}
                  </div>
                  <pre className="text-xs text-gray-300 bg-gray-800/50 rounded-xl p-4 overflow-auto max-h-80 font-mono">
                    {JSON.stringify(agentResult, null, 2)}
                  </pre>
                </div>
              )}

              {/* AI Debate Results */}
              {startup.debate_results?.length > 0 && (
                <DebateSection debate={startup.debate_results[startup.debate_results.length - 1]} />
              )}
            </>
          ) : (
            <div className="card flex items-center justify-center h-40">
              <div className="w-6 h-6 border-2 border-brand-400 border-t-transparent rounded-full animate-spin" />
            </div>
          )}
        </div>
      </div>

      {feedbackPrompt && (
        <FeedbackModal prompt={feedbackPrompt} onClose={() => setFeedbackPrompt(null)} />
      )}
    </div>
  )
}

function DebateSection({ debate }: { debate: { evaluations: unknown[]; synthesis: { final_verdict: string; consensus: string; recommended_next_steps: string[] } } }) {
  const roleColors: Record<string, string> = {
    CEO: 'text-brand-400', Investor: 'text-emerald-400', Customer: 'text-amber-400',
    Engineer: 'text-purple-400', Marketer: 'text-pink-400', Designer: 'text-cyan-400',
  }

  return (
    <div className="card">
      <div className="flex items-center gap-2 mb-4">
        <Users className="w-4 h-4 text-brand-400" />
        <h3 className="text-white font-semibold">AI Debate Results</h3>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mb-4">
        {(debate.evaluations as Array<{ role: string; overall_verdict: string; score: number; top_concern: string }>).map((ev) => (
          <div key={ev.role} className="bg-gray-800/50 rounded-xl p-3">
            <div className={`text-xs font-bold mb-1 ${roleColors[ev.role] ?? 'text-gray-300'}`}>{ev.role}</div>
            <div className="text-white font-bold text-lg">{ev.score}</div>
            <div className="text-xs text-gray-400 capitalize">{ev.overall_verdict?.replace(/_/g, ' ')}</div>
            <div className="text-xs text-gray-500 mt-1 line-clamp-2">{ev.top_concern}</div>
          </div>
        ))}
      </div>

      {debate.synthesis && (
        <div className="bg-gray-800/30 rounded-xl p-4 border border-gray-700">
          <div className="text-xs text-brand-400 font-medium mb-1">Final Verdict</div>
          <p className="text-gray-200 text-sm">{debate.synthesis.final_verdict}</p>
          {debate.synthesis.recommended_next_steps?.length > 0 && (
            <div className="mt-3 space-y-1">
              {debate.synthesis.recommended_next_steps.map((step, i) => (
                <div key={i} className="flex items-start gap-2 text-xs text-gray-400">
                  <ChevronRight className="w-3 h-3 mt-0.5 shrink-0 text-brand-400" />
                  {step}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

function Building2Icon() {
  return (
    <div className="flex items-center justify-center">
      <div className="w-12 h-12 bg-gray-800 rounded-2xl flex items-center justify-center">
        <svg className="w-6 h-6 text-gray-500" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" />
        </svg>
      </div>
    </div>
  )
}
