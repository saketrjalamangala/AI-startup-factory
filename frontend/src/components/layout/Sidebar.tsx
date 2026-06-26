import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard, Lightbulb, Building2, Bot, BarChart3,
  MessageSquare, Settings, LogOut, Rocket, Zap,
} from 'lucide-react'
import { useAuthStore } from '../../services/store'
import { clsx } from 'clsx'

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
    <aside className="fixed left-0 top-0 h-full w-64 bg-gray-900 border-r border-gray-800 flex flex-col z-40">
      {/* Logo */}
      <div className="p-6 border-b border-gray-800">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center">
            <Rocket className="w-5 h-5 text-white" />
          </div>
          <div>
            <div className="font-bold text-white text-sm leading-tight">AI Startup</div>
            <div className="font-bold text-brand-400 text-sm leading-tight">Factory</div>
          </div>
        </div>
        <div className="mt-3 flex items-center gap-1.5">
          <Zap className="w-3 h-3 text-amber-400" />
          <span className="text-xs text-amber-400 font-medium">Agents Active</span>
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
                  ? 'bg-brand-500/10 text-brand-400 border border-brand-500/20'
                  : 'text-gray-400 hover:text-gray-100 hover:bg-gray-800',
              )
            }
          >
            <Icon className="w-4 h-4 shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* User + Logout */}
      <div className="p-4 border-t border-gray-800">
        <div className="flex items-center gap-3 mb-3">
          <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center text-xs font-bold text-white">
            {user?.email?.[0]?.toUpperCase() ?? 'U'}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-xs font-medium text-gray-200 truncate">{user?.email ?? 'User'}</p>
            <p className="text-xs text-gray-500 capitalize">{user?.plan ?? 'free'} plan</p>
          </div>
        </div>
        <button
          onClick={clearAuth}
          className="w-full flex items-center gap-2 px-3 py-2 text-xs text-gray-400 hover:text-red-400 hover:bg-red-500/10 rounded-xl transition-all"
        >
          <LogOut className="w-3.5 h-3.5" />
          Sign out
        </button>
      </div>
    </aside>
  )
}
