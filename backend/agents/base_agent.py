"""
Base agent — all specialized agents inherit from this.

Every agent:
  1. Validates inputs
  2. Produces a PLAN before acting
  3. Executes the plan
  4. Validates its own output (and asks the validation agent to double-check)
  5. Logs every action
  6. Requests feedback after completion
  7. Applies past corrections from feedback
"""
import asyncio
import time
import uuid
from abc import ABC, abstractmethod
from typing import Any
from openai import AsyncOpenAI
from backend.core.config import settings
from backend.core.logger import log_agent_action, app_logger
from backend.core.governance import validate_agent_output, GovernanceViolation
from backend.core.feedback import feedback_store


class BaseAgent(ABC):
    """Abstract base — every specialized agent must implement `execute`."""

    name: str = "base_agent"
    description: str = "Abstract base agent"
    model: str = settings.openai_primary_model

    def __init__(self):
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)
        self._semaphore: asyncio.Semaphore | None = None  # set by orchestrator

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    async def run(
        self,
        inputs: dict,
        startup_id: str | None = None,
        user_id: str | None = None,
        skip_plan: bool = False,
    ) -> dict:
        """Full lifecycle: plan → execute → validate → log → feedback prompt."""
        start = time.perf_counter()
        action_id = str(uuid.uuid4())

        # Apply any past corrections from feedback
        inputs = self._apply_corrections(inputs)

        try:
            # Step 1: Plan
            plan = {} if skip_plan else await self._plan(inputs, user_id)

            # Step 2: Execute
            if self._semaphore:
                async with self._semaphore:
                    output = await self.execute(inputs, plan, user_id)
            else:
                output = await self.execute(inputs, plan, user_id)

            # Step 3: Governance & self-validation
            passed, issues = validate_agent_output(output, self.name)
            if not passed:
                output["_governance_issues"] = issues
                output["_requires_review"] = True

            # Step 4: Log — strip _past_corrections from logged inputs to avoid PII leakage
            duration_ms = (time.perf_counter() - start) * 1000
            safe_inputs = {k: v for k, v in inputs.items() if k != "_past_corrections"}
            log_agent_action(
                agent_name=self.name,
                action="run",
                startup_id=startup_id,
                user_id=user_id,
                inputs=safe_inputs,
                outputs=output,
                status="success",
                duration_ms=duration_ms,
            )

            # Step 5: Attach feedback prompt so the caller can surface it
            output["_feedback_prompt"] = {
                "action_id": action_id,
                "agent_name": self.name,
                "message": f"How did the {self.name.replace('_', ' ').title()} do? Rate 1-5.",
            }
            output["_action_id"] = action_id
            return output

        except GovernanceViolation as exc:
            duration_ms = (time.perf_counter() - start) * 1000
            log_agent_action(
                agent_name=self.name,
                action="run",
                startup_id=startup_id,
                user_id=user_id,
                inputs=inputs,
                status="governance_violation",
                error=str(exc),
                duration_ms=duration_ms,
            )
            raise

        except Exception as exc:
            duration_ms = (time.perf_counter() - start) * 1000
            log_agent_action(
                agent_name=self.name,
                action="run",
                startup_id=startup_id,
                user_id=user_id,
                inputs=inputs,
                status="error",
                error=str(exc),
                duration_ms=duration_ms,
            )
            app_logger.error(f"{self.name} failed: {exc}")
            raise

    # ------------------------------------------------------------------
    # Abstract method — each agent implements its own logic
    # ------------------------------------------------------------------

    @abstractmethod
    async def execute(self, inputs: dict, plan: dict, user_id: str | None) -> dict:
        """Run the agent's core task and return a result dict."""

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    async def _plan(self, inputs: dict, user_id: str | None) -> dict:
        """Ask the LLM to produce a step-by-step plan before acting."""
        system = (
            "You are a planning module for an AI agent. "
            "Given inputs, produce a concise JSON plan with keys: "
            "'steps' (list of steps), 'expected_outputs' (list), 'risks' (list). "
            "Be specific and structured. Return only valid JSON."
        )
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": f"Agent: {self.name}\nInputs: {inputs}\nProduce a plan."},
        ]
        response = await self._call_llm(messages, model=settings.openai_fast_model, max_tokens=500)
        import json
        try:
            return json.loads(response)
        except Exception:
            return {"steps": [response], "expected_outputs": [], "risks": []}

    async def _call_llm(
        self,
        messages: list[dict],
        model: str | None = None,
        max_tokens: int = 2000,
        temperature: float = 0.7,
    ) -> str:
        """Thin wrapper around OpenAI chat completions with retry logic. Falls back to demo mode."""
        if settings.demo_mode:
            return self._demo_response(messages)

        from tenacity import retry, stop_after_attempt, wait_exponential

        @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
        async def _call():
            resp = await self._client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            return resp.choices[0].message.content or ""

        return await _call()

    def _demo_response(self, messages: list[dict]) -> str:
        """Return realistic demo JSON keyed by agent name (no API key configured)."""
        import json

        sys_text = " ".join(m.get("content", "") for m in messages if m.get("role") == "system").lower()
        # Plan module detection
        if "planning module" in sys_text and "steps" in sys_text:
            return json.dumps({
                "steps": ["Analyze input data", "Identify key patterns", "Generate structured output", "Validate results"],
                "expected_outputs": ["Structured analysis", "Scored metrics", "Recommendations"],
                "risks": ["Data quality uncertainty", "Market volatility"]
            })

        _DEMO: dict[str, dict] = {
            "opportunity_hunter": {
                "opportunities": [
                    {"title": "AI-Powered Supply Chain Optimization", "problem_statement": "SMBs lose 15-30% margin to inefficient logistics", "customer_pain_points": ["Manual tracking", "High error rates", "Poor vendor visibility"], "estimated_market_size_usd": 45000000000, "demand_score": 88, "competition_score": 42, "growth_score": 91, "difficulty_score": 55, "overall_score": 82, "market_trends": ["AI adoption", "Supply chain resilience"], "data_sources": ["google_trends", "bing"], "confidence": 0.87},
                    {"title": "Personalized Mental Health Companion", "problem_statement": "78% of therapy seekers face 3-6 week wait times", "customer_pain_points": ["Long wait times", "High cost", "Stigma"], "estimated_market_size_usd": 28000000000, "demand_score": 94, "competition_score": 35, "growth_score": 89, "difficulty_score": 48, "overall_score": 85, "market_trends": ["Mental health awareness", "AI therapy"], "data_sources": ["google_trends", "bing"], "confidence": 0.91},
                    {"title": "Autonomous B2B Sales Intelligence", "problem_statement": "Sales teams waste 70% of time on non-selling activities", "customer_pain_points": ["Manual prospecting", "Poor lead quality", "Slow qualification"], "estimated_market_size_usd": 18000000000, "demand_score": 82, "competition_score": 58, "growth_score": 85, "difficulty_score": 45, "overall_score": 79, "market_trends": ["Sales automation", "AI prospecting"], "data_sources": ["google_trends", "bing"], "confidence": 0.83},
                    {"title": "No-Code AI Data Analytics Platform", "problem_statement": "Non-technical founders can't extract actionable insights from data", "customer_pain_points": ["Complex tools", "High analyst cost", "Slow insights"], "estimated_market_size_usd": 12000000000, "demand_score": 86, "competition_score": 52, "growth_score": 88, "difficulty_score": 40, "overall_score": 81, "market_trends": ["Democratization of AI", "Self-serve analytics"], "data_sources": ["google_trends", "bing"], "confidence": 0.85},
                    {"title": "Hyper-Local Food Waste Reduction Network", "problem_statement": "Restaurants waste 40% of food, costing $162B annually", "customer_pain_points": ["Disposal costs", "ESG pressure", "Inventory waste"], "estimated_market_size_usd": 8500000000, "demand_score": 78, "competition_score": 28, "growth_score": 83, "difficulty_score": 35, "overall_score": 77, "market_trends": ["Sustainability", "Circular economy"], "data_sources": ["google_trends", "bing"], "confidence": 0.79}
                ],
                "industry": "technology",
                "analysis_summary": "The technology sector shows 5 high-conviction opportunities with average overall score of 80.8. AI-powered B2B tools and mental health are the strongest near-term bets.",
                "confidence": 0.85
            },
            "market_analyst": {
                "startup_score": {"demand": 88, "competition": 42, "growth": 91, "difficulty": 55, "overall": 82},
                "market_size": {"tam_usd": 45000000000, "sam_usd": 4500000000, "som_usd": 450000000, "tam_label": "$45B", "sam_label": "$4.5B", "som_label": "$450M"},
                "growth_rate_percent": 24.5,
                "customer_willingness_to_pay": {"low_usd": 49, "median_usd": 149, "high_usd": 499},
                "competitive_intensity": "medium",
                "barriers_to_entry": ["Network effects after scale", "Enterprise sales cycles", "Data moat requirements"],
                "key_risks": ["Well-funded incumbents", "AI commoditization", "Regulatory uncertainty"],
                "opportunities": ["SMB segment underserved by enterprise tools", "AI-native architecture beats retrofitted competitors", "No-code reduces CAC dramatically"],
                "competitor_analysis": [{"name": "Salesforce", "market_share_percent": 23, "weakness": "Complex, expensive for SMBs"}, {"name": "HubSpot", "market_share_percent": 18, "weakness": "Limited AI capabilities"}, {"name": "Zoho", "market_share_percent": 8, "weakness": "Poor UX, weak AI"}],
                "recommendation": "Enter via SMB channel at $149/mo; differentiate on AI-native architecture; avoid direct enterprise competition in year 1",
                "confidence": 0.82,
                "opportunity_title": "AI-Powered Supply Chain Optimization"
            },
            "startup_generator": {
                "concepts": [
                    {"name": "NexaFlow AI", "concept_type": "SaaS platform", "tagline": "Close deals while you sleep", "description": "AI copilot that autonomously qualifies leads and books demos 24/7. Integrates with any CRM in 5 minutes.", "target_customer": "B2B SaaS startups 10-200 employees", "unique_value_proposition": "First truly autonomous outbound + inbound unification with zero prompt engineering", "revenue_model": "Seat-based $149/mo + usage overages", "estimated_startup_cost_usd": 85000, "time_to_mvp_weeks": 10, "overall_score": 88, "pros": ["Massive TAM", "Clear ROI", "Fast sales cycle"], "cons": ["High AI compute costs", "Trust barrier"], "confidence": 0.87},
                    {"name": "InsightPilot", "concept_type": "Analytics platform", "tagline": "Your data scientist, on demand", "description": "Conversational analytics for non-technical founders. Ask questions in plain English, get instant dashboards.", "target_customer": "Early-stage founders without data teams", "unique_value_proposition": "Zero SQL required, instant insights from any CSV or database connection", "revenue_model": "$79/mo per workspace", "estimated_startup_cost_usd": 45000, "time_to_mvp_weeks": 8, "overall_score": 81, "pros": ["Low CAC", "Viral potential", "Quick to build"], "cons": ["Competitive space", "Low ACV"], "confidence": 0.82},
                    {"name": "SupplyBridge", "concept_type": "Marketplace", "tagline": "Smarter vendor relationships, automatically", "description": "AI-powered vendor intelligence platform that predicts supply disruptions before they happen.", "target_customer": "Operations managers at $10M-$500M manufacturers", "unique_value_proposition": "Predictive alerts 72 hours before disruption with pre-negotiated alternatives ready", "revenue_model": "1% of spend managed, min $2K/mo", "estimated_startup_cost_usd": 220000, "time_to_mvp_weeks": 20, "overall_score": 76, "pros": ["High ACV", "Mission critical"], "cons": ["Long sales cycle", "Expensive to build"], "confidence": 0.74},
                ],
                "top_recommendation": "NexaFlow AI",
                "reasoning": "Largest TAM, clearest ROI ($150K+ saved/yr per customer), fastest path to $10K MRR via direct founder-to-founder sales, and lowest technical risk among all concepts.",
                "confidence": 0.86
            },
            "business_architect": {
                "value_propositions": ["Save 10+ hours/week on manual prospecting", "3x higher lead-to-demo conversion", "Zero onboarding friction — live in 5 minutes"],
                "customer_segments": ["B2B SaaS founders", "Sales-led SMBs (10-200 employees)", "Revenue Operations teams"],
                "revenue_streams": [{"name": "Starter", "price_monthly": 49, "features": ["100 leads/mo", "1 seat", "Email sequences"]}, {"name": "Growth", "price_monthly": 149, "features": ["1000 leads/mo", "5 seats", "CRM sync", "AI scoring"]}, {"name": "Scale", "price_monthly": 499, "features": ["Unlimited leads", "20 seats", "Custom AI training", "API access"]}],
                "cost_structure": {"fixed_monthly": 8000, "variable_per_customer": 15, "cac_target": 250},
                "key_partnerships": ["OpenAI (AI backbone)", "Salesforce AppExchange", "HubSpot Marketplace"],
                "channels": ["Product Hunt launch", "LinkedIn outbound", "Content SEO — 'AI sales tool'", "Founder communities"],
                "confidence": 0.83
            },
            "financial_agent": {
                "scenarios": {
                    "conservative": {"year1_arr": 120000, "year2_arr": 480000, "year3_arr": 1440000, "break_even_month": 18},
                    "base": {"year1_arr": 360000, "year2_arr": 1440000, "year3_arr": 4320000, "break_even_month": 12},
                    "optimistic": {"year1_arr": 720000, "year2_arr": 2880000, "year3_arr": 8640000, "break_even_month": 8}
                },
                "burn_rate_monthly": 28000,
                "runway_months_at_current_burn": 18,
                "funding_recommendation": "Raise $750K pre-seed at $4M cap; use for 18-month runway to Series A metrics ($1M ARR)",
                "key_metrics": {"ltv": 3600, "cac": 250, "ltv_cac_ratio": 14.4, "payback_months": 3},
                "confidence": 0.79
            },
            "investor_readiness_agent": {
                "readiness_score": 72,
                "executive_summary": "NexaFlow AI automates B2B sales outreach for SMBs, targeting a $45B market growing at 24% YoY. Built on AI-native architecture with zero manual setup.",
                "pitch_deck_outline": ["Problem: 70% of sales time wasted on non-selling activities", "Solution: Autonomous AI sales copilot", "Market: $45B TAM / $4.5B SAM growing 24% YoY", "Traction: 23 beta users, $8K MRR", "Business Model: SaaS $49–$499/mo", "Team: Ex-Salesforce + Stanford ML", "Ask: $750K pre-seed at $4M cap"],
                "investor_readiness_gaps": ["No live revenue yet (pre-launch)", "Team needs 1 more technical co-founder"],
                "confidence": 0.81
            },
            "branding_agent": {
                "brand_name_options": ["NexaFlow", "LeadPulse", "Autonify", "SalesIQ AI"],
                "recommended_name": "NexaFlow",
                "tagline": "Close deals while you sleep",
                "brand_voice": "Confident, data-driven, founder-friendly",
                "color_palette": {"primary": "#4F46E5", "secondary": "#06B6D4", "accent": "#F59E0B", "neutral": "#1F2937"},
                "brand_archetype": "The Wizard — transforms complex tasks into simple outcomes",
                "confidence": 0.84
            },
            "marketing_agent": {
                "landing_page_headline": "Close 3x More Deals with Zero Manual Prospecting",
                "target_keywords": ["AI sales tool", "automated lead generation", "B2B sales automation", "AI SDR"],
                "content_strategy": ["Founder success stories", "ROI calculators", "Comparison pages vs Salesforce"],
                "launch_channels": ["Product Hunt", "LinkedIn", "Y Combinator community", "Indie Hackers"],
                "email_sequence": ["Welcome + quick win (day 1)", "Case study (day 3)", "Upgrade offer (day 7)", "Check-in (day 14)"],
                "paid_cac_estimate": 320,
                "organic_cac_estimate": 85,
                "confidence": 0.80
            },
            "execution_coach": {
                "sprint_goals": ["Week 1: Set up landing page + email capture", "Week 2: Conduct 20 customer discovery calls", "Week 3: Build clickable prototype", "Week 4: Close 5 beta users"],
                "daily_missions": ["Today: DM 10 founders about pain points", "Tomorrow: Write your problem hypothesis", "Day 3: Schedule first 3 discovery calls"],
                "30_day_milestones": ["10 discovery calls complete", "Problem validated by 7+ interviews", "Beta waitlist of 50", "First paying beta customer"],
                "kpis_to_track": ["Discovery calls/week", "Beta signups", "Email open rates", "MRR"],
                "confidence": 0.88
            },
            "debate_agent": {
                "perspectives": {
                    "CEO": "Strong market opportunity — we should move fast on the SMB segment before competitors catch on. Focus on product-led growth.",
                    "Investor": "The unit economics look attractive at 14.4x LTV:CAC. Biggest risk is enterprise competition commoditizing AI features. Need strong moat.",
                    "Customer": "I'd pay for this if setup takes under 10 minutes and it actually books qualified meetings. Skeptical about AI promises.",
                    "Engineer": "Achievable in 8-10 weeks with GPT-4o + existing APIs. Main risk is prompt reliability at scale.",
                    "Marketer": "Product Hunt + LinkedIn combo is proven for this segment. Need 3 strong case studies before paid ads.",
                    "Designer": "UX must be frictionless — founders won't read docs. Invest in onboarding flow from day one."
                },
                "consensus": "Strong go signal with 5/6 perspectives bullish. Key action: validate in 5 customer interviews before building.",
                "final_verdict": "PROCEED — high conviction, strong market, achievable MVP",
                "next_steps": ["Run 5 customer discovery calls this week", "Build landing page to test messaging", "Scope 8-week MVP with engineer"],
                "confidence": 0.86
            },
            "validation_agent": {
                "trust_score": 82,
                "passed": True,
                "dimensions": {"accuracy": 85, "completeness": 80, "coherence": 88, "data_source": 90, "governance": 95},
                "issues": [],
                "corrections": [],
                "summary": "Output passes all validation checks. Data sources are approved. No governance violations detected.",
                "confidence": 0.88
            },
        }

        # Check agent name first, then fall through to generic
        demo = _DEMO.get(self.name)
        if demo:
            return json.dumps(demo)

        return json.dumps({
            "analysis": f"Demo analysis from {self.name}",
            "insights": ["AI-powered market opportunity identified", "Strong growth signals detected", "Recommend validation via customer interviews"],
            "score": 78,
            "confidence": 0.75
        })

    def _apply_corrections(self, inputs: dict) -> dict:
        """Inject recent user corrections into the inputs context."""
        corrections = feedback_store.recent_corrections(self.name, limit=5)
        if corrections:
            inputs["_past_corrections"] = corrections
        return inputs

    async def _structured_output(self, prompt: str, schema_hint: str, user_id: str | None = None) -> dict:
        """Ask the LLM to return structured JSON matching a schema hint."""
        import json
        messages = [
            {
                "role": "system",
                "content": (
                    f"You are {self.name}, a specialized AI agent. "
                    f"Return only valid JSON matching this structure: {schema_hint}. "
                    "No markdown, no explanation — only the JSON object."
                ),
            },
            {"role": "user", "content": prompt},
        ]
        text = await self._call_llm(messages)
        # Strip markdown code fences if present
        text = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            app_logger.warning(f"{self.name}: LLM returned non-JSON, wrapping in raw field")
            return {"raw": text, "confidence": 0.3}
