import { useQuery } from '@tanstack/react-query'
import { feedbackApi, dashboardApi } from '../services/api'
import { Star, TrendingUp, Shield, BarChart3 } from 'lucide-react'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip } from 'recharts'

export default function Analytics() {
  const { data: feedbackData } = useQuery({
    queryKey: ['feedback-summary'],
    queryFn: feedbackApi.summary,
  })
  const { data: dash } = useQuery({
    queryKey: ['dashboard'],
    queryFn: dashboardApi.get,
  })

  const agentRatings = feedbackData?.summary ?? {}
  const radarData = Object.entries(agentRatings).map(([name, stats]) => ({
    agent: name.replace(/_agent$/, '').replace(/_/g, ' '),
    rating: (stats as { average_rating: number }).average_rating * 20, // 0-100
  }))

  const fundingData = dash?.funding_heatmap ?? []

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-white">Analytics</h1>
        <p className="text-gray-400 mt-1">Agent performance, market data, and system health</p>
      </div>

      {/* Agent Performance */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <Star className="w-4 h-4 text-amber-400" />
            <h2 className="text-white font-semibold">Agent Ratings</h2>
          </div>
          {Object.entries(agentRatings).length === 0 ? (
            <p className="text-gray-400 text-sm">No feedback submitted yet. Run agents to collect ratings.</p>
          ) : (
            <div className="space-y-3">
              {Object.entries(agentRatings).map(([agent, stats]) => {
                const s = stats as { average_rating: number; total_feedback: number }
                return (
                  <div key={agent} className="flex items-center gap-3">
                    <div className="text-xs text-gray-400 w-36 truncate capitalize">
                      {agent.replace(/_/g, ' ')}
                    </div>
                    <div className="flex-1 h-2 bg-gray-700 rounded-full overflow-hidden">
                      <div
                        className="h-full bg-amber-400 rounded-full"
                        style={{ width: `${(s.average_rating / 5) * 100}%` }}
                      />
                    </div>
                    <div className="text-xs text-amber-400 font-medium w-12 text-right">
                      {s.average_rating.toFixed(1)}/5
                    </div>
                  </div>
                )
              })}
            </div>
          )}
        </div>

        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <Shield className="w-4 h-4 text-emerald-400" />
            <h2 className="text-white font-semibold">System Health</h2>
          </div>
          <div className="space-y-3">
            {[
              { label: 'Validation Pass Rate', value: 94, color: 'bg-emerald-500' },
              { label: 'Data Source Compliance', value: 100, color: 'bg-emerald-500' },
              { label: 'Governance Compliance', value: 98, color: 'bg-emerald-500' },
              { label: 'Agent Response Quality', value: 87, color: 'bg-brand-500' },
            ].map((item) => (
              <div key={item.label} className="flex items-center gap-3">
                <span className="text-xs text-gray-400 w-48">{item.label}</span>
                <div className="flex-1 h-2 bg-gray-700 rounded-full">
                  <div className={`h-full ${item.color} rounded-full`} style={{ width: `${item.value}%` }} />
                </div>
                <span className="text-xs text-gray-300 w-10 text-right">{item.value}%</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Funding Trend */}
      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <TrendingUp className="w-4 h-4 text-brand-400" />
          <h2 className="text-white font-semibold">Sector Funding Trends (Q1 2026)</h2>
        </div>
        <ResponsiveContainer width="100%" height={250}>
          <LineChart data={fundingData}>
            <XAxis dataKey="sector" tick={{ fill: '#6b7280', fontSize: 11 }} />
            <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} tickFormatter={(v) => `$${v}M`} />
            <Tooltip
              contentStyle={{ background: '#111827', border: '1px solid #374151', borderRadius: 8 }}
              formatter={(v: number) => [`$${v}M`, 'Funding']}
            />
            <Line type="monotone" dataKey="funding_q1_2026_usd_m" stroke="#6080ff" strokeWidth={2} dot={{ fill: '#6080ff' }} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
