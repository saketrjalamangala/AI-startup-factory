import { useQuery } from '@tanstack/react-query'
import { dashboardApi } from '../services/api'
import {
  TrendingUp, Lightbulb, Building2, BookmarkCheck,
  Zap, ArrowRight, BarChart2, Target,
} from 'lucide-react'
import { Link } from 'react-router-dom'
import ScoreRing from '../components/common/ScoreRing'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from 'recharts'
import type { DashboardData } from '../types'

export default function Dashboard() {
  const { data, isLoading } = useQuery<DashboardData>({
    queryKey: ['dashboard'],
    queryFn: dashboardApi.get,
  })

  if (isLoading) return <DashboardSkeleton />

  const d = data!

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white">Command Center</h1>
        <p className="text-gray-400 mt-1">Your autonomous startup incubator is running</p>
      </div>

      {/* AI Recommendations */}
      {d.ai_recommendations?.length > 0 && (
        <div className="bg-gradient-to-r from-brand-500/10 to-purple-500/10 border border-brand-500/20 rounded-2xl p-5">
          <div className="flex items-center gap-2 mb-3">
            <Zap className="w-4 h-4 text-brand-400" />
            <span className="text-brand-400 font-semibold text-sm">AI Recommendations</span>
          </div>
          <div className="space-y-2">
            {d.ai_recommendations.map((rec, i) => (
              <div key={i} className="flex items-start gap-2 text-gray-200 text-sm">
                <ArrowRight className="w-4 h-4 text-brand-400 mt-0.5 shrink-0" />
                {rec}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Stats Row */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard
          icon={<Lightbulb className="w-5 h-5 text-amber-400" />}
          label="Opportunities Found"
          value={d.opportunity_feed?.length ?? 0}
          color="amber"
        />
        <StatCard
          icon={<Building2 className="w-5 h-5 text-brand-400" />}
          label="Active Startups"
          value={d.startup_summary?.active ?? 0}
          color="brand"
        />
        <StatCard
          icon={<Target className="w-5 h-5 text-emerald-400" />}
          label="Avg Investor Readiness"
          value={`${Math.round(d.startup_summary?.avg_investor_readiness ?? 0)}%`}
          color="emerald"
        />
        <StatCard
          icon={<BookmarkCheck className="w-5 h-5 text-purple-400" />}
          label="Saved Ideas"
          value={d.saved_ideas?.length ?? 0}
          color="purple"
        />
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Opportunity Feed */}
        <div className="lg:col-span-2 card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-white font-semibold">Opportunity Feed</h2>
            <Link to="/discover" className="text-brand-400 text-sm hover:text-brand-300">
              Discover more →
            </Link>
          </div>
          <div className="space-y-3">
            {d.opportunity_feed?.length === 0 && (
              <div className="text-center py-8 text-gray-400">
                <Lightbulb className="w-8 h-8 mx-auto mb-2 opacity-50" />
                <p className="text-sm">No opportunities yet. Go to Discover to find your first idea.</p>
              </div>
            )}
            {d.opportunity_feed?.map((opp) => (
              <div key={opp.id} className="flex items-center gap-4 p-3 bg-gray-800/50 rounded-xl hover:bg-gray-800 transition-colors">
                <ScoreRing score={opp.overall_score ?? 0} size="sm" />
                <div className="flex-1 min-w-0">
                  <p className="text-white font-medium text-sm truncate">{opp.title}</p>
                  <p className="text-gray-400 text-xs capitalize">{opp.industry}</p>
                </div>
                <div className="text-right">
                  <div className="text-xs text-emerald-400">D: {opp.demand_score?.toFixed(0)}</div>
                  <div className="text-xs text-amber-400">G: {opp.growth_score?.toFixed(0)}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Right Column */}
        <div className="space-y-6">
          {/* Trending Industries */}
          <div className="card">
            <div className="flex items-center gap-2 mb-3">
              <TrendingUp className="w-4 h-4 text-brand-400" />
              <h2 className="text-white font-semibold text-sm">Trending Industries</h2>
            </div>
            <div className="flex flex-wrap gap-2">
              {d.trending_industries?.map((ind) => (
                <Link
                  key={ind}
                  to={`/discover?industry=${ind}`}
                  className="badge-blue text-xs cursor-pointer hover:opacity-80 transition-opacity capitalize"
                >
                  {ind}
                </Link>
              ))}
            </div>
          </div>

          {/* Build Progress */}
          {d.startups?.map((s) => (
            <div key={s.id} className="card">
              <h3 className="text-white font-semibold text-sm mb-3">{s.name || 'Startup'}</h3>
              <div className="space-y-2">
                {s.build_progress && Object.entries(s.build_progress).map(([key, done]) => (
                  <div key={key} className="flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${done ? 'bg-emerald-400' : 'bg-gray-600'}`} />
                    <span className={`text-xs capitalize ${done ? 'text-gray-300' : 'text-gray-500'}`}>
                      {key.replace(/_/g, ' ')}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Funding Heat Map */}
      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <BarChart2 className="w-4 h-4 text-brand-400" />
          <h2 className="text-white font-semibold">Funding Heat Map — Q1 2026</h2>
        </div>
        <ResponsiveContainer width="100%" height={200}>
          <BarChart data={d.funding_heatmap} margin={{ top: 0, right: 0, bottom: 0, left: 0 }}>
            <XAxis dataKey="sector" tick={{ fill: '#6b7280', fontSize: 11 }} />
            <YAxis tick={{ fill: '#6b7280', fontSize: 11 }} tickFormatter={(v) => `$${v}M`} />
            <Tooltip
              contentStyle={{ background: '#111827', border: '1px solid #374151', borderRadius: 8 }}
              labelStyle={{ color: '#f9fafb' }}
              formatter={(v: number) => [`$${v.toLocaleString()}M`, 'Funding']}
            />
            <Bar dataKey="funding_q1_2026_usd_m" radius={[4, 4, 0, 0]}>
              {d.funding_heatmap?.map((entry, i) => (
                <Cell
                  key={i}
                  fill={entry.trend === 'rising' ? '#10b981' : entry.trend === 'stable' ? '#6080ff' : '#ef4444'}
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

function StatCard({ icon, label, value, color }: {
  icon: React.ReactNode
  label: string
  value: string | number
  color: string
}) {
  return (
    <div className="card-hover">
      <div className={`w-10 h-10 rounded-xl flex items-center justify-center mb-3 bg-${color}-500/10`}>
        {icon}
      </div>
      <div className="text-2xl font-bold text-white">{value}</div>
      <div className="text-gray-400 text-sm mt-0.5">{label}</div>
    </div>
  )
}

function DashboardSkeleton() {
  return (
    <div className="space-y-8 animate-pulse">
      <div className="h-8 bg-gray-800 rounded w-64" />
      <div className="grid grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="h-28 bg-gray-800 rounded-2xl" />
        ))}
      </div>
      <div className="grid grid-cols-3 gap-6">
        <div className="col-span-2 h-80 bg-gray-800 rounded-2xl" />
        <div className="space-y-4">
          <div className="h-36 bg-gray-800 rounded-2xl" />
          <div className="h-36 bg-gray-800 rounded-2xl" />
        </div>
      </div>
    </div>
  )
}
