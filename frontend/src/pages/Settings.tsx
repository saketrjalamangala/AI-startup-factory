import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { userApi } from '../services/api'
import { useState } from 'react'
import { User, Shield, Brain, Bell, Save } from 'lucide-react'

export default function Settings() {
  const qc = useQueryClient()
  const { data: profile } = useQuery({ queryKey: ['profile'], queryFn: userApi.profile })
  const [industries, setIndustries] = useState<string[]>([])
  const [riskAppetite, setRiskAppetite] = useState<string>('medium')
  const [saved, setSaved] = useState(false)

  const updateMutation = useMutation({
    mutationFn: () =>
      userApi.updateLearnedProfile({
        industries_of_interest: industries,
        risk_appetite: riskAppetite,
      }),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ['profile'] })
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    },
  })

  const industryOptions = ['technology', 'health', 'finance', 'ai', 'climate', 'education', 'gaming', 'food']

  return (
    <div className="space-y-8 max-w-2xl">
      <div>
        <h1 className="text-3xl font-bold text-white">Settings</h1>
        <p className="text-gray-400 mt-1">Manage your account and teach the AI about you</p>
      </div>

      {/* Account */}
      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <User className="w-4 h-4 text-brand-400" />
          <h2 className="text-white font-semibold">Account</h2>
        </div>
        <div className="space-y-3 text-sm">
          <div className="flex justify-between text-gray-300">
            <span className="text-gray-400">Email</span>
            <span>{profile?.email ?? '—'}</span>
          </div>
          <div className="flex justify-between text-gray-300">
            <span className="text-gray-400">Plan</span>
            <span className="capitalize badge-blue">{profile?.plan ?? 'free'}</span>
          </div>
          <div className="flex justify-between text-gray-300">
            <span className="text-gray-400">Member since</span>
            <span>{profile?.created_at ? new Date(profile.created_at).toLocaleDateString() : '—'}</span>
          </div>
        </div>
      </div>

      {/* AI Learned Profile */}
      <div className="card">
        <div className="flex items-center gap-2 mb-4">
          <Brain className="w-4 h-4 text-purple-400" />
          <h2 className="text-white font-semibold">AI Learned Profile</h2>
        </div>
        <p className="text-gray-400 text-sm mb-4">
          The AI learns about your interests over time. You can also set them explicitly here.
        </p>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-300 mb-2">Industries of Interest</label>
          <div className="flex flex-wrap gap-2">
            {industryOptions.map((ind) => (
              <button
                key={ind}
                onClick={() =>
                  setIndustries((prev) =>
                    prev.includes(ind) ? prev.filter((i) => i !== ind) : [...prev, ind]
                  )
                }
                className={`px-3 py-1.5 rounded-full text-sm capitalize transition-all ${
                  industries.includes(ind)
                    ? 'bg-brand-500 text-white'
                    : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
                }`}
              >
                {ind}
              </button>
            ))}
          </div>
        </div>

        <div className="mb-4">
          <label className="block text-sm font-medium text-gray-300 mb-2">Risk Appetite</label>
          <div className="flex gap-3">
            {['low', 'medium', 'high'].map((r) => (
              <button
                key={r}
                onClick={() => setRiskAppetite(r)}
                className={`flex-1 py-2 rounded-xl text-sm capitalize transition-all ${
                  riskAppetite === r ? 'bg-brand-500 text-white' : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
                }`}
              >
                {r}
              </button>
            ))}
          </div>
        </div>

        <button
          onClick={() => updateMutation.mutate()}
          disabled={updateMutation.isPending}
          className="btn-primary flex items-center gap-2"
        >
          <Save className="w-4 h-4" />
          {saved ? 'Saved!' : updateMutation.isPending ? 'Saving...' : 'Save Profile'}
        </button>
      </div>

      {/* Governance Info */}
      <div className="card border-emerald-500/20 bg-emerald-500/5">
        <div className="flex items-center gap-2 mb-3">
          <Shield className="w-4 h-4 text-emerald-400" />
          <h2 className="text-white font-semibold">Security & Governance</h2>
        </div>
        <div className="space-y-2 text-sm text-gray-300">
          <p>✓ All data sourced exclusively from Google, Microsoft, and Stock APIs</p>
          <p>✓ Every data point validated before use</p>
          <p>✓ All agent actions logged with full traceability</p>
          <p>✓ Governance rules enforced on every agent output</p>
          <p>✓ No PII stored beyond what you provide</p>
          <p>✓ Legal outputs always recommend professional consultation</p>
          <p>✓ Financial outputs always include appropriate disclaimers</p>
        </div>
      </div>
    </div>
  )
}
