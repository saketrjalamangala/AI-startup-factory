import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './services/store'
import Layout from './components/layout/Layout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import OpportunityDiscovery from './pages/OpportunityDiscovery'
import StartupBuilder from './pages/StartupBuilder'
import AgentWorkspace from './pages/AgentWorkspace'
import Analytics from './pages/Analytics'
import FeedbackPage from './pages/FeedbackPage'
import Settings from './pages/Settings'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated)
  return isAuthenticated ? <>{children}</> : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route path="dashboard" element={<Dashboard />} />
        <Route path="discover" element={<OpportunityDiscovery />} />
        <Route path="startups" element={<StartupBuilder />} />
        <Route path="agents" element={<AgentWorkspace />} />
        <Route path="analytics" element={<Analytics />} />
        <Route path="feedback" element={<FeedbackPage />} />
        <Route path="settings" element={<Settings />} />
      </Route>
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  )
}
