import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { opportunitiesApi } from '../services/api'
import { Search, Sparkles, BookmarkPlus, BookmarkCheck, TrendingUp, DollarSign } from 'lucide-react'
import ScoreRing from '../components/common/ScoreRing'
import FeedbackModal from '../components/common/FeedbackModal'
import ValidationBadge from '../components/common/ValidationBadge'
import type { Opportunity, FeedbackPrompt, ValidationResult } from '../types'

const INDUSTRIES = [
  'all','health','sports','construction','agriculture','education',
  'ai','manufacturing','finance','gaming','travel','religion',
  'automotive','robotics','space','climate','energy','fashion','food','pets','technology',
]

export default function OpportunityDiscovery() {
  const [selectedIndustry, setSelectedIndustry] = useState('all')
  const [discoverIndustry, setDiscoverIndustry] = useState('technology')
  const [feedbackPrompt, setFeedbackPrompt] = useState<FeedbackPrompt | null>(null)
  const [lastValidation, setLastValidation] = useState<ValidationResult | null>(null)
  const qc = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['opportunities', selectedIndustry],
    queryFn: () => opportunitiesApi.list(selectedIndustry === 'all' ? undefined : selectedIndustry),
  })

  const discoverMutation = useMutation({
    mutationFn: () => opportunitiesApi.discover({ industry: discoverIndustry }),
    onSuccess: (res) => {
      qc.invalidateQueries({ queryKey: ['opportunities'] })
      if (res._feedback_prompt) setFeedbackPrompt(res._feedback_prompt)
      if (res._validation) setLastValidation(res._validation)
    },
  })

  const saveMutation = useMutation({
    mutationFn: (id: string) => opportunitiesApi.save(id),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['opportunities'] }),
  })

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-white">Opportunity Discovery</h1>
        <p className="text-gray-400 mt-1">AI scans Google Trends, Bing, and stock data to surface unmet needs</p>
      </div>

      {/* Discover Bar */}
      <div className="card">
        <h2 className="text-white font-semibold mb-4">Find New Opportunities</h2>
        <div className="flex gap-3">
          <select
            className="input flex-1"
            value={discoverIndustry}
            onChange={(e) => setDiscoverIndustry(e.target.value)}
          >
            {INDUSTRIES.filter(i => i !== 'all').map((ind) => (
              <option key={ind} value={ind} className="capitalize">{ind.charAt(0).toUpperCase() + ind.slice(1)}</option>
            ))}
          </select>
          <button
            onClick={() => discoverMutation.mutate()}
            disabled={discoverMutation.isPending}
            className="btn-primary flex items-center gap-2 px-6"
          >
            <Sparkles className="w-4 h-4" />
            {discoverMutation.isPending ? 'Discovering...' : 'Discover'}
          </button>
        </div>

        {lastValidation && (
          <div className="mt-4">
            <ValidationBadge validation={lastValidation} />
          </div>
        )}
      </div>

      {/* Industry Filter */}
      <div className="flex flex-wrap gap-2">
        {INDUSTRIES.map((ind) => (
          <button
            key={ind}
            onClick={() => setSelectedIndustry(ind)}
            className={`px-4 py-1.5 rounded-full text-sm font-medium transition-all capitalize ${
              selectedIndustry === ind
                ? 'bg-brand-500 text-white'
                : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
            }`}
          >
            {ind}
          </button>
        ))}
      </div>

      {/* Opportunity Cards */}
      {isLoading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {[...Array(6)].map((_, i) => (
            <div key={i} className="h-52 bg-gray-800 rounded-2xl animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {(data?.opportunities ?? []).map((opp: Opportunity) => (
            <OpportunityCard
              key={opp.id}
              opportunity={opp}
              onSave={() => saveMutation.mutate(opp.id)}
              saving={saveMutation.isPending}
            />
          ))}
          {(data?.opportunities ?? []).length === 0 && (
            <div className="col-span-2 text-center py-16 text-gray-400">
              <Search className="w-10 h-10 mx-auto mb-3 opacity-40" />
              <p>No opportunities yet. Click Discover to find ideas.</p>
            </div>
          )}
        </div>
      )}

      {feedbackPrompt && (
        <FeedbackModal prompt={feedbackPrompt} onClose={() => setFeedbackPrompt(null)} />
      )}
    </div>
  )
}

function OpportunityCard({ opportunity: o, onSave, saving }: {
  opportunity: Opportunity
  onSave: () => void
  saving: boolean
}) {
  return (
    <div className="card-hover group relative">
      {/* Score + Header */}
      <div className="flex items-start gap-4 mb-4">
        <ScoreRing score={o.overall_score} size="md" label="Score" />
        <div className="flex-1 min-w-0">
          <h3 className="text-white font-semibold text-base leading-tight mb-1">{o.title}</h3>
          <span className="badge-blue capitalize">{o.industry}</span>
          {o.validated && <span className="badge-green ml-1.5">Validated</span>}
        </div>
        <button
          onClick={onSave}
          disabled={saving}
          className="text-gray-500 hover:text-amber-400 transition-colors shrink-0"
        >
          {o.saved ? <BookmarkCheck className="w-5 h-5 text-amber-400" /> : <BookmarkPlus className="w-5 h-5" />}
        </button>
      </div>

      {/* Problem */}
      <p className="text-gray-300 text-sm mb-4 line-clamp-2">{o.problem_statement}</p>

      {/* Score Bars */}
      <div className="grid grid-cols-2 gap-3 mb-4">
        <ScoreBar label="Demand" value={o.demand_score} color="emerald" />
        <ScoreBar label="Competition" value={100 - o.competition_score} color="amber" invert />
        <ScoreBar label="Growth" value={o.growth_score} color="brand" />
        <ScoreBar label="Ease" value={100 - o.difficulty_score} color="purple" invert />
      </div>

      {/* Market Size */}
      {o.estimated_market_size_usd > 0 && (
        <div className="flex items-center gap-1.5 text-xs text-gray-400">
          <DollarSign className="w-3.5 h-3.5" />
          Market: ${(o.estimated_market_size_usd / 1e9).toFixed(1)}B
          <TrendingUp className="w-3.5 h-3.5 ml-auto text-emerald-400" />
          Growth: {o.growth_score.toFixed(0)}%
        </div>
      )}
    </div>
  )
}

function ScoreBar({ label, value, color, invert = false }: {
  label: string; value: number; color: string; invert?: boolean
}) {
  const colors: Record<string, string> = {
    emerald: 'bg-emerald-500', amber: 'bg-amber-500',
    brand: 'bg-brand-500', purple: 'bg-purple-500',
  }
  return (
    <div>
      <div className="flex justify-between text-xs mb-1">
        <span className="text-gray-400">{label}</span>
        <span className="text-gray-300 font-medium">{value.toFixed(0)}</span>
      </div>
      <div className="h-1.5 bg-gray-700 rounded-full overflow-hidden">
        <div
          className={`h-full rounded-full transition-all ${colors[color]}`}
          style={{ width: `${Math.min(value, 100)}%` }}
        />
      </div>
    </div>
  )
}
