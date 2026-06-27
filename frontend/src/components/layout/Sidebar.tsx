import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, Lightbulb, Building2, Bot, BarChart3,
  MessageSquare, Settings, LogOut, Rocket, Zap, Github,
} from 'lucide-react'
import { useAuthStore } from '../../services/store'
import { clsx } from 'clsx'

const GITHUB_URL = 'https://github.com/saketrjalamangala/AI-startup-factory'

const NAV = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/discover', icon: Lightbulb, label: 'Discover' },
  { to: '/startups', icon: Building2, label: 'My Startups' },
  { to: '/agents', icon: Bot, label: 'AI Agents' },
  { to: '/analytics', icon: BarChart3, label: 'Analytics' },
  { to: '/feedback', icon: MessageSquare, label: 'Feedback' },
  { to: '/settings', icon: Settings, label: 'Settings' },
]

export default function Sidebar() {
  const { clearAuth, user } = useAuthStore()

  return (
    <aside className="fixed left-0 top-0 h-full w-64 bg-gray-900 border-r border-gray-800/60 flex flex-col z-40"
      style={{ boxShadow: '2px 0 20px rgba(0, 240, 255, 0.04)' }}>
      {/* Logo */}
      <div className="p-6 border-b border-gray-800/60">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-neon-purple flex items-center justify-center neon-pulse">
            <Rocket className="w-5 h-5 text-gray-950" />
          </div>
          <div>
            <div className="font-bold text-white text-sm leading-tight">AI Startup</div>
            <div className="font-bold text-brand-400 text-sm leading-tight" style={{ textShadow: '0 0 8px rgba(0,240,255,0.5)' }}>Factory</div>
          </div>
        </div>
        <div className="mt-3 flex items-center gap-1.5">
          <Zap className="w-3 h-3 text-neon-green" style={{ filter: 'drop-shadow(0 0 4px #39ff14)' }} />
          <span className="text-xs font-medium" style={{ color: '#39ff14', textShadow: '0 0 6px rgba(57,255,20,0.6)' }}>Agents Active</span>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 p-4 space-y-1 overflow-y-auto">
        {NAV.map(({ to, icon: Icon, label }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              clsx(
                'flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-150',
                isActive
                  ? 'bg-brand-400/10 text-brand-400 border border-brand-400/30'
                  : 'text-gray-400 hover:text-brand-300 hover:bg-brand-400/5',
              )
            }
            style={({ isActive }) => isActive ? { boxShadow: '0 0 12px rgba(0,240,255,0.1)', textShadow: '0 0 6px rgba(0,240,255,0.4)' } : {}}
          >
            <Icon className="w-4 h-4 shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* User + Logout */}
      <div className="p-4 border-t border-gray-800/60">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-500 to-neon-purple flex items-center justify-center text-xs font-bold text-gray-950">
            {user?.email?.[0]?.toUpperCase() ?? 'U'}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-xs font-medium text-gray-200 truncate">{user?.email ?? 'User'}</p>
            <p className="text-xs text-gray-500 capitalize">{user?.plan ?? 'free'} plan</p>
          </div>
        </div>
        <button
          onClick={clearAuth}
          className="w-full flex items-center gap-2 px-3 py-2 text-xs text-gray-400 hover:text-red-400 hover:bg-red-500/10 rounded-xl transition-all mb-2"
        >
          <LogOut className="w-3.5 h-3.5" />
          Sign out
        </button>
        <a
          href={GITHUB_URL}
          target="_blank"
          rel="noopener noreferrer"
          className="w-full flex items-center gap-2 px-3 py-2 text-xs text-gray-500 hover:text-brand-400 hover:bg-brand-400/5 rounded-xl transition-all border border-transparent hover:border-brand-400/20"
        >
          <Github className="w-3.5 h-3.5" />
          View on GitHub
        </a>
      </div>
    </aside>
  )
}
