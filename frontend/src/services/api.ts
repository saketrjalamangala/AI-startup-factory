import axios from 'axios'

const BASE_URL = import.meta.env.VITE_API_URL ?? '/api'

const api = axios.create({
  baseURL: BASE_URL,
  headers: { 'Content-Type': 'application/json' },
})

// Attach auth token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('sf_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 — redirect to login
api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('sf_token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  },
)

// --- Auth ---
export const authApi = {
  register: (data: { email: string; password: string; full_name?: string }) =>
    api.post('/auth/register', data).then((r) => r.data),
  login: (data: { email: string; password: string }) =>
    api.post('/auth/login', data).then((r) => r.data),
}

// --- Dashboard ---
export const dashboardApi = {
  get: () => api.get('/dashboard').then((r) => r.data),
}

// --- Opportunities ---
export const opportunitiesApi = {
  list: (industry?: string) =>
    api.get('/opportunities', { params: { industry } }).then((r) => r.data),
  discover: (data: { industry: string; count?: number }) =>
    api.post('/opportunities/discover', data).then((r) => r.data),
  save: (id: string) => api.post(`/opportunities/${id}/save`).then((r) => r.data),
  industries: () => api.get('/opportunities/industries').then((r) => r.data),
}

// --- Startups ---
export const startupsApi = {
  list: () => api.get('/startups').then((r) => r.data),
  get: (id: string) => api.get(`/startups/${id}`).then((r) => r.data),
  create: (data: { industry: string; opportunity_id?: string; name?: string }) =>
    api.post('/startups', data).then((r) => r.data),
  runAgent: (startupId: string, agentName: string, inputs: Record<string, unknown> = {}) =>
    api.post(`/startups/${startupId}/run-agent`, { agent_name: agentName, inputs }).then((r) => r.data),
  runPipeline: (startupId: string) =>
    api.post(`/startups/${startupId}/run-pipeline`).then((r) => r.data),
  debate: (startupId: string) =>
    api.post(`/startups/${startupId}/debate`).then((r) => r.data),
}

// --- Agents ---
export const agentsApi = {
  list: () => api.get('/agents').then((r) => r.data),
  run: (agentName: string, inputs: Record<string, unknown>, startupId?: string) =>
    api.post('/agents/run', { agent_name: agentName, inputs, startup_id: startupId }).then((r) => r.data),
  runParallel: (tasks: Array<{ agent: string; inputs: Record<string, unknown> }>, startupId?: string) =>
    api.post('/agents/run-parallel', { tasks, startup_id: startupId }).then((r) => r.data),
}

// --- Feedback ---
export const feedbackApi = {
  submit: (data: {
    action_id: string
    agent_name: string
    startup_id?: string
    rating: number
    comment?: string
    correction?: string
  }) => api.post('/feedback', data).then((r) => r.data),
  summary: () => api.get('/feedback/summary').then((r) => r.data),
}

// --- User ---
export const userApi = {
  profile: () => api.get('/user/profile').then((r) => r.data),
  updateLearnedProfile: (data: Record<string, unknown>) =>
    api.patch('/user/learned-profile', data).then((r) => r.data),
}

export default api
