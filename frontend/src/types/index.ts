export interface User {
  id: string
  email: string
  full_name: string | null
  plan: 'free' | 'pro' | 'enterprise'
  learned_profile: LearnedProfile
  preferences: UserPreferences
  created_at: string
}

export interface LearnedProfile {
  industries_of_interest: string[]
  risk_appetite: 'low' | 'medium' | 'high'
  preferred_business_models: string[]
  past_startups: string[]
  feedback_patterns: Record<string, unknown>
  agent_preferences: Record<string, unknown>
  interaction_history: unknown[]
}

export interface UserPreferences {
  notifications: boolean
  auto_run_agents: boolean
  currency: string
  timezone: string
}

export interface Opportunity {
  id: string
  title: string
  problem_statement: string
  industry: string
  overall_score: number
  demand_score: number
  competition_score: number
  growth_score: number
  difficulty_score: number
  estimated_market_size_usd: number
  customer_pain_points: string[]
  market_trends: string[]
  validated: boolean
  saved: boolean
  created_at: string
}

export interface Startup {
  id: string
  name: string | null
  tagline: string | null
  vision: string | null
  mission: string | null
  industry: string
  stage: string
  investor_readiness_score: number
  build_progress: BuildProgress
  market_analysis: Record<string, unknown>
  business_model: Record<string, unknown>
  product_design: Record<string, unknown>
  branding: Record<string, unknown>
  marketing_plan: Record<string, unknown>
  financial_projections: Record<string, unknown>
  legal_guidance: Record<string, unknown>
  pitch_deck: Record<string, unknown>
  growth_metrics: Record<string, unknown>
  customer_personas: CustomerPersona[]
  debate_results: DebateResult[]
  created_at: string
  updated_at: string
}

export interface BuildProgress {
  opportunity_found: boolean
  market_analyzed: boolean
  business_designed: boolean
  product_planned: boolean
  brand_created: boolean
  marketing_ready: boolean
  financials_modeled: boolean
  launch_ready: boolean
}

export interface CustomerPersona {
  name: string
  age_range: string
  job_title: string
  goals: string[]
  frustrations: string[]
  preferred_channels: string[]
}

export interface DebateResult {
  evaluations: DebateEvaluation[]
  synthesis: DebateSynthesis
  debate_summary: string
}

export interface DebateEvaluation {
  role: string
  overall_verdict: string
  score: number
  key_strengths: string[]
  key_weaknesses: string[]
  top_concern: string
  recommendation: string
  one_question_id_ask: string
}

export interface DebateSynthesis {
  consensus: string
  for_count: number
  against_count: number
  strongest_argument_for: string
  strongest_argument_against: string
  critical_questions_to_answer: string[]
  recommended_next_steps: string[]
  final_verdict: string
}

export interface AgentResult {
  _action_id: string
  _feedback_prompt: FeedbackPrompt
  _validation?: ValidationResult
  [key: string]: unknown
}

export interface FeedbackPrompt {
  action_id: string
  agent_name: string
  message: string
}

export interface ValidationResult {
  passed: boolean
  trust_score: number
  dimensions: {
    accuracy: number
    completeness: number
    coherence: number
    data_source_approved: boolean
    governance_passed: boolean
  }
  issues: string[]
  corrections: string[]
}

export interface DashboardData {
  opportunity_feed: Partial<Opportunity>[]
  startup_summary: {
    total: number
    active: number
    avg_investor_readiness: number
  }
  startups: Partial<Startup>[]
  saved_ideas: Partial<Opportunity>[]
  funding_heatmap: FundingSector[]
  trending_industries: string[]
  ai_recommendations: string[]
  agent_performance: Record<string, { average_rating: number; total_feedback: number }>
}

export interface FundingSector {
  sector: string
  funding_q1_2026_usd_m: number
  deal_count: number
  trend: 'rising' | 'stable' | 'declining'
}

export interface AuthState {
  token: string | null
  user: { user_id: string; email: string; plan: string } | null
  isAuthenticated: boolean
  setAuth: (token: string, user: { user_id: string; email: string; plan: string }) => void
  clearAuth: () => void
}
