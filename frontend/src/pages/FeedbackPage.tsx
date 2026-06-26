import { useQuery } from '@tanstack/react-query'
import { feedbackApi } from '../services/api'
import { Star, MessageSquare, TrendingUp } from 'lucide-react'

export default function FeedbackPage() {
  const { data: recent } = useQuery({
    queryKey: ['feedback-recent'],
    queryFn: () => feedbackApi.summary(),
  })

  const summary = recent?.summary ?? {}

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-white">Feedback Center</h1>
        <p className="text-gray-400 mt-1">
          All agent feedback is used to improve future outputs automatically
        </p>
      </div>

      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <TrendingUp className="w-4 h-4 text-brand-400" />
          <h2 className="text-white font-semibold">Agent Performance Summary</h2>
        </div>
        {Object.entries(summary).length === 0 ? (
          <div className="text-center py-10 text-gray-400">
            <MessageSquare className="w-8 h-8 mx-auto mb-2 opacity-40" />
            <p className="text-sm">No feedback yet. Run agents and rate their outputs to improve performance.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {Object.entries(summary).map(([agent, stats]) => {
              const s = stats as { average_rating: number; total_feedback: number }
              const stars = Math.round(s.average_rating)
              return (
                <div key={agent} className="bg-gray-800/50 rounded-xl p-4">
                  <p className="text-white font-medium text-sm capitalize mb-2">
                    {agent.replace(/_/g, ' ')}
                  </p>
                  <div className="flex items-center gap-1 mb-1">
                    {[1, 2, 3, 4, 5].map((s) => (
                      <Star
                        key={s}
                        className="w-4 h-4"
                        fill={s <= stars ? '#f59e0b' : 'none'}
                        stroke={s <= stars ? '#f59e0b' : '#4b5563'}
                      />
                    ))}
                    <span className="ml-1 text-xs text-gray-400">{s.average_rating.toFixed(1)}</span>
                  </div>
                  <p className="text-xs text-gray-500">{s.total_feedback} ratings</p>
                </div>
              )
            })}
          </div>
        )}
      </div>

      <div className="card">
        <h2 className="text-white font-semibold mb-3">How Feedback Works</h2>
        <div className="space-y-3 text-sm text-gray-400">
          {[
            'After every agent action, you are asked to rate the output (1-5 stars)',
            'You can provide a text correction — this is injected into the next agent run',
            'Low-rated outputs trigger re-validation and can auto-request a re-run',
            'Agent average ratings are tracked and shown in Analytics',
            'Corrections accumulate over time, making each agent progressively more accurate',
          ].map((item, i) => (
            <div key={i} className="flex items-start gap-2">
              <div className="w-5 h-5 rounded-full bg-brand-500/20 text-brand-400 flex items-center justify-center text-xs font-bold shrink-0 mt-0.5">
                {i + 1}
              </div>
              {item}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
