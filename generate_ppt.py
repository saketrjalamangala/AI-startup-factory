"""
AI Startup Factory — PowerPoint Generator
Run: python generate_ppt.py
Output: AI_Startup_Factory_Pitch.pptx
"""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import os

# ── Brand colours ────────────────────────────────────────────────────────────
DARK_BG     = RGBColor(0x0D, 0x11, 0x17)   # near-black navy
ACCENT      = RGBColor(0x6C, 0x63, 0xFF)   # electric violet
ACCENT2     = RGBColor(0x00, 0xD4, 0xAA)   # teal-green
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GREY  = RGBColor(0xB0, 0xB8, 0xC8)
CARD_BG     = RGBColor(0x16, 0x1D, 0x2E)   # dark card

SLIDE_W = Inches(13.33)
SLIDE_H = Inches(7.5)


# ── Helpers ───────────────────────────────────────────────────────────────────
def new_prs() -> Presentation:
    prs = Presentation()
    prs.slide_width  = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def blank_slide(prs: Presentation):
    blank_layout = prs.slide_layouts[6]   # completely blank
    return prs.slides.add_slide(blank_layout)


def fill_bg(slide, colour: RGBColor = DARK_BG):
    from pptx.util import Emu
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = colour


def add_rect(slide, left, top, width, height, fill_colour, alpha=None):
    shape = slide.shapes.add_shape(
        1,  # MSO_SHAPE_TYPE.RECTANGLE
        left, top, width, height
    )
    shape.line.fill.background()   # no border
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_colour
    return shape


def add_text(slide, text, left, top, width, height,
             font_size=24, bold=False, colour=WHITE,
             align=PP_ALIGN.LEFT, italic=False, wrap=True):
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = colour
    return txBox


def accent_bar(slide, top=Inches(0.08), height=Inches(0.06)):
    """Thin gradient-style accent bar at top."""
    add_rect(slide, 0, top, SLIDE_W, height, ACCENT)


def slide_number(slide, num: int, total: int):
    add_text(slide, f"{num} / {total}",
             SLIDE_W - Inches(1.2), SLIDE_H - Inches(0.4),
             Inches(1.0), Inches(0.35),
             font_size=10, colour=LIGHT_GREY, align=PP_ALIGN.RIGHT)


def section_tag(slide, label: str):
    """Small coloured pill label top-left."""
    add_rect(slide, Inches(0.5), Inches(0.3), Inches(2.2), Inches(0.35), ACCENT)
    add_text(slide, label.upper(),
             Inches(0.5), Inches(0.3), Inches(2.2), Inches(0.35),
             font_size=10, bold=True, colour=WHITE, align=PP_ALIGN.CENTER)


def heading(slide, text, top=Inches(0.85), size=36):
    add_text(slide, text,
             Inches(0.5), top, SLIDE_W - Inches(1.0), Inches(0.9),
             font_size=size, bold=True, colour=WHITE)


def body_text(slide, lines: list[str], top=Inches(1.9), size=18, colour=LIGHT_GREY):
    full = "\n".join(f"  •  {l}" for l in lines)
    add_text(slide, full,
             Inches(0.6), top, SLIDE_W - Inches(1.2), SLIDE_H - top - Inches(0.6),
             font_size=size, colour=colour)


def two_col(slide, left_lines, right_lines, top=Inches(1.9), size=17):
    mid = SLIDE_W / 2
    for lines, x in [(left_lines, Inches(0.6)), (right_lines, mid + Inches(0.2))]:
        full = "\n".join(f"  •  {l}" for l in lines)
        add_text(slide, full, x, top, mid - Inches(0.8), SLIDE_H - top - Inches(0.6),
                 font_size=size, colour=LIGHT_GREY)


def agent_card(slide, name, desc, left, top, w=Inches(2.9), h=Inches(1.15)):
    add_rect(slide, left, top, w, h, CARD_BG)
    add_text(slide, name, left + Inches(0.12), top + Inches(0.08),
             w - Inches(0.2), Inches(0.38), font_size=13, bold=True, colour=ACCENT2)
    add_text(slide, desc, left + Inches(0.12), top + Inches(0.48),
             w - Inches(0.2), h - Inches(0.5), font_size=11, colour=LIGHT_GREY)


def score_bar(slide, label, pct, left, top, w=Inches(3.8), h=Inches(0.42)):
    add_text(slide, label, left, top, Inches(1.4), h, font_size=13, colour=WHITE)
    bar_left = left + Inches(1.5)
    bar_w    = w - Inches(1.5)
    add_rect(slide, bar_left, top + Inches(0.1), bar_w, Inches(0.22), CARD_BG)
    fill_w = int(bar_w * pct / 100)
    add_rect(slide, bar_left, top + Inches(0.1), fill_w, Inches(0.22), ACCENT)
    add_text(slide, f"{pct}%", bar_left + bar_w + Inches(0.08), top,
             Inches(0.55), h, font_size=12, bold=True, colour=ACCENT2)


# ═══════════════════════════════════════════════════════════════════════════════
#  SLIDES
# ═══════════════════════════════════════════════════════════════════════════════

def slide_01_title(prs):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s, top=0, height=Inches(0.12))

    # Decorative violet rectangle right side
    add_rect(s, SLIDE_W - Inches(3.8), 0, Inches(3.8), SLIDE_H, RGBColor(0x10, 0x0E, 0x2A))
    add_rect(s, SLIDE_W - Inches(3.8), 0, Inches(0.06), SLIDE_H, ACCENT)

    add_text(s, "AI STARTUP FACTORY",
             Inches(0.7), Inches(1.8), Inches(8.5), Inches(1.1),
             font_size=52, bold=True, colour=WHITE)
    add_text(s, "The World's First Autonomous Startup Incubator",
             Inches(0.7), Inches(2.95), Inches(8.5), Inches(0.7),
             font_size=22, colour=ACCENT2, italic=True)
    add_text(s, (
        "Discovers opportunities  ·  Validates demand  ·  Designs the business\n"
        "Plans the product  ·  Prepares for launch  ·  Learns from results"
    ),
             Inches(0.7), Inches(3.85), Inches(8.5), Inches(1.1),
             font_size=15, colour=LIGHT_GREY)

    # Right panel callout
    add_text(s, "12+ AI Agents\nWorking In Parallel",
             SLIDE_W - Inches(3.4), Inches(2.4), Inches(3.0), Inches(0.9),
             font_size=22, bold=True, colour=ACCENT, align=PP_ALIGN.CENTER)
    add_text(s, "GPT-4o  ·  Validated Data\nLogged  ·  Governed  ·  Trusted",
             SLIDE_W - Inches(3.4), Inches(3.4), Inches(3.0), Inches(0.8),
             font_size=13, colour=LIGHT_GREY, align=PP_ALIGN.CENTER)

    add_text(s, "2026", Inches(0.7), SLIDE_H - Inches(0.65),
             Inches(2.0), Inches(0.4), font_size=13, colour=LIGHT_GREY)


def slide_02_problem(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "The Problem")
    heading(s, "Founders Struggle Alone", size=38)
    slide_number(s, num, total)

    pain = [
        "No continuous market intelligence — ideas come from gut, not data",
        "Fragmented tools: one for ideas, another for financials, another for branding",
        "Expensive advisors, slow feedback loops, costly pivots",
        "Most founders spend months validating what AI can assess in minutes",
        "No single system takes you from problem → validated business → launch",
    ]
    body_text(s, pain, top=Inches(1.9), size=19)

    # Stat callouts
    for i, (stat, label) in enumerate([
        ("90%", "of startups fail"),
        ("$250K", "avg. cost before product-market fit"),
        ("18 mo", "avg. time to first paying customer"),
    ]):
        lx = Inches(0.6) + i * Inches(4.2)
        add_rect(s, lx, Inches(5.5), Inches(3.8), Inches(1.3), CARD_BG)
        add_text(s, stat, lx + Inches(0.15), Inches(5.55), Inches(3.5), Inches(0.62),
                 font_size=32, bold=True, colour=ACCENT, align=PP_ALIGN.CENTER)
        add_text(s, label, lx + Inches(0.15), Inches(6.18), Inches(3.5), Inches(0.5),
                 font_size=13, colour=LIGHT_GREY, align=PP_ALIGN.CENTER)


def slide_03_solution(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "The Solution")
    heading(s, "An AI That Never Stops Looking\nfor the Next Great Business", size=34)
    slide_number(s, num, total)

    add_text(s, (
        "AI Startup Factory is a continuously-running autonomous incubator. "
        "It monitors markets, discovers opportunities, validates demand, designs the business, "
        "plans the product, prepares for launch, and learns from results — "
        "all without waiting for you to ask."
    ),
             Inches(0.6), Inches(2.55), Inches(8.0), Inches(1.5),
             font_size=17, colour=LIGHT_GREY)

    # Workflow arrows
    steps = ["Discover", "Rank", "Generate", "Validate", "Design", "Launch", "Learn"]
    colors = [ACCENT, ACCENT, ACCENT2, ACCENT2, ACCENT, ACCENT, ACCENT2]
    for i, (step, col) in enumerate(zip(steps, colors)):
        lx = Inches(0.5) + i * Inches(1.83)
        add_rect(s, lx, Inches(4.35), Inches(1.6), Inches(0.72), col)
        add_text(s, step, lx, Inches(4.35), Inches(1.6), Inches(0.72),
                 font_size=13, bold=True, colour=WHITE, align=PP_ALIGN.CENTER)
        if i < len(steps) - 1:
            add_text(s, "→", lx + Inches(1.62), Inches(4.38), Inches(0.2), Inches(0.65),
                     font_size=16, bold=True, colour=LIGHT_GREY)


def slide_04_dashboard(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Dashboard")
    heading(s, "Command Centre — Everything at a Glance", size=34)
    slide_number(s, num, total)

    widgets = [
        ("Opportunity Feed", "Live stream of scored\nmarket opportunities"),
        ("Startup Score",    "Demand · Competition\nGrowth · Difficulty"),
        ("Funding Heat Map", "Hot sectors by\ninvestor capital flow"),
        ("AI Recommendations", "Today's top action\nfor each startup"),
        ("Build Progress",   "Stage-by-stage tracker\nacross all projects"),
        ("Revenue Forecast", "3-year projections\nacross 3 scenarios"),
        ("Competitor Alerts","Real-time monitoring\nof market rivals"),
        ("Investor Readiness","0-100 score with\ngap analysis"),
        ("Saved Ideas",      "Bookmarked opportunities\nfor later review"),
    ]
    cols, rows = 3, 3
    for idx, (title, desc) in enumerate(widgets):
        col = idx % cols
        row = idx // cols
        lx = Inches(0.4) + col * Inches(4.3)
        ty = Inches(1.85) + row * Inches(1.65)
        add_rect(s, lx, ty, Inches(4.0), Inches(1.45), CARD_BG)
        add_text(s, title, lx + Inches(0.15), ty + Inches(0.1), Inches(3.7), Inches(0.45),
                 font_size=14, bold=True, colour=ACCENT2)
        add_text(s, desc, lx + Inches(0.15), ty + Inches(0.55), Inches(3.7), Inches(0.8),
                 font_size=12, colour=LIGHT_GREY)


def slide_05_agents(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "AI Agents")
    heading(s, "12 Specialized Agents — Running in Parallel", size=34)
    slide_number(s, num, total)

    agents = [
        ("Opportunity Hunter",   "Finds unmet market needs\nfrom Google, Bing & stocks"),
        ("Market Analyst",       "TAM/SAM/SOM, growth rate,\ncompetitor landscape"),
        ("Startup Generator",    "5+ distinct concepts\nper opportunity"),
        ("Business Architect",   "BMC, pricing tiers,\npositioning, personas"),
        ("Product Designer",     "MVP, user stories,\nroadmap V1→V3"),
        ("Branding Agent",       "Name, logo, colours,\nvoice & guidelines"),
        ("Marketing Agent",      "Landing page, SEO,\ncampaigns, referral"),
        ("Financial Agent",      "3-year model, burn rate,\nbreak-even, LTV/CAC"),
        ("Legal Advisor",        "Structure, IP, privacy —\nalways consult a lawyer"),
        ("Investor Readiness",   "Pitch deck, exec summary,\nreadiness score 0-100"),
        ("Execution Coach",      "Daily missions, sprints,\n30-day action plan"),
        ("Growth Agent",         "Post-launch metrics,\nexperiments, retention"),
    ]
    cols = 4
    for idx, (name, desc) in enumerate(agents):
        col = idx % cols
        row = idx // cols
        lx = Inches(0.3) + col * Inches(3.25)
        ty = Inches(1.85) + row * Inches(1.35)
        agent_card(s, name, desc, lx, ty, w=Inches(3.0), h=Inches(1.18))


def slide_06_validation_agents(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Validation Sub-Agents")
    heading(s, "Validate Before Building — 6 Dedicated Sub-Agents", size=32)
    slide_number(s, num, total)

    va = [
        ("Customer Interview", "Designs Mom-Test scripts,\nanalyses responses, extracts insights"),
        ("Survey Agent",       "Builds demand surveys,\nmeasures WTP, signals proceed/pivot/stop"),
        ("Landing Page Test",  "A/B frameworks, conversion\nanalysis, demand validation"),
        ("Pricing Experiment", "Van Westendorp, Gabor-Granger,\noptimal price-point modelling"),
        ("Prototype Feedback", "Usability sessions, task\ncompletion, improvement priority"),
        ("Validation Agent",   "Meta-agent: validates EVERY\nother agent's output before use"),
    ]
    for idx, (name, desc) in enumerate(va):
        col = idx % 3
        row = idx // 3
        lx = Inches(0.4) + col * Inches(4.3)
        ty = Inches(2.0) + row * Inches(2.1)
        bg = CARD_BG if name != "Validation Agent" else RGBColor(0x1A, 0x10, 0x35)
        add_rect(s, lx, ty, Inches(4.0), Inches(1.8), bg)
        col_c = ACCENT if name == "Validation Agent" else ACCENT2
        add_text(s, name, lx + Inches(0.15), ty + Inches(0.12),
                 Inches(3.7), Inches(0.45), font_size=14, bold=True, colour=col_c)
        add_text(s, desc, lx + Inches(0.15), ty + Inches(0.6),
                 Inches(3.7), Inches(1.0), font_size=12, colour=LIGHT_GREY)


def slide_07_debate(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "AI Debate Mode")
    heading(s, "Six Perspectives Before You Commit", size=36)
    slide_number(s, num, total)

    add_text(s,
             "Instead of one recommendation, 6 AI roles evaluate your startup simultaneously — "
             "each with their own lens, concerns, and questions.",
             Inches(0.6), Inches(1.9), Inches(12.2), Inches(0.75),
             font_size=16, colour=LIGHT_GREY)

    roles = [
        ("CEO",      ACCENT,  "Strategic vision,\nteam, execution risk"),
        ("Investor", ACCENT2, "Market size, returns,\ndefensibility"),
        ("Customer", RGBColor(0xFF,0xA5,0x00), "Does it solve\nmy real pain?"),
        ("Engineer", RGBColor(0x00,0xBF,0xFF), "Technical feasibility,\nbuild risk"),
        ("Marketer", RGBColor(0xFF,0x69,0xB4), "GTM, differentiation,\nacquisition cost"),
        ("Designer", RGBColor(0x7F,0xFF,0xD4), "UX, simplicity,\nproduct design"),
    ]
    for i, (role, col, desc) in enumerate(roles):
        lx = Inches(0.5) + i * Inches(2.13)
        add_rect(s, lx, Inches(2.9), Inches(1.9), Inches(2.5), CARD_BG)
        add_rect(s, lx, Inches(2.9), Inches(1.9), Inches(0.38), col)
        add_text(s, role, lx, Inches(2.9), Inches(1.9), Inches(0.38),
                 font_size=15, bold=True, colour=WHITE, align=PP_ALIGN.CENTER)
        add_text(s, desc, lx + Inches(0.12), Inches(3.35),
                 Inches(1.65), Inches(1.8), font_size=12, colour=LIGHT_GREY)

    add_text(s, "→  Final Synthesis: consensus verdict + critical questions + recommended next steps",
             Inches(0.6), Inches(5.75), Inches(12.0), Inches(0.55),
             font_size=15, bold=True, colour=ACCENT2)


def slide_08_data(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Data Sources")
    heading(s, "Trusted Data — Validated Before Every Use", size=34)
    slide_number(s, num, total)

    sources = [
        ("Google", "Google Trends (pytrends)\nSearch via SerpAPI\nIndustry interest over time"),
        ("Microsoft", "Bing Web Search API\nBing News API\nMarket signals from Azure"),
        ("Stocks",  "Yahoo Finance (yfinance)\nAlpha Vantage\nSector ETF performance"),
    ]
    for i, (name, detail) in enumerate(sources):
        lx = Inches(0.6) + i * Inches(4.2)
        add_rect(s, lx, Inches(1.9), Inches(3.8), Inches(2.2), CARD_BG)
        add_text(s, name, lx + Inches(0.2), Inches(2.0), Inches(3.4), Inches(0.5),
                 font_size=20, bold=True, colour=ACCENT2)
        add_text(s, detail, lx + Inches(0.2), Inches(2.55), Inches(3.4), Inches(1.5),
                 font_size=13, colour=LIGHT_GREY)

    add_text(s, "Validation Layer — every data point is checked before entering the system:",
             Inches(0.6), Inches(4.35), Inches(12.0), Inches(0.45),
             font_size=15, bold=True, colour=WHITE)

    checks = [
        "Source must be on approved list (Google · Microsoft · Stocks)",
        "Data must be non-empty and free of injection patterns",
        "Freshness check — data older than 24 h is flagged",
        "All validation results logged with source, query, and outcome",
    ]
    body_text(s, checks, top=Inches(4.9), size=15)


def slide_09_trust(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Trust & Governance")
    heading(s, "Every Output is Validated, Logged & Governed", size=32)
    slide_number(s, num, total)

    left_items = [
        "Validation Agent scores every output: Accuracy · Completeness · Coherence",
        "Trust score ≥ 70/100 required before output reaches the user",
        "Corrections generated automatically for any failing output",
        "Governance rules enforced: no guarantees, approved sources only",
        "User feedback collected after every agent action (1-5 rating + correction)",
    ]
    right_items = [
        "Every agent action logged: agent · action · inputs · outputs · duration",
        "Security: JWT auth, input sanitisation, injection detection",
        "Plan-first protocol: plan produced and visible before execution",
        "Legal disclaimer automatically injected for financial & legal outputs",
        "Feedback loop: corrections applied in every future agent run",
    ]
    two_col(s, left_items, right_items, top=Inches(1.85), size=14)

    add_text(s, "\"Trustable and perfect\" — the system corrects itself and learns from you.",
             Inches(0.6), Inches(6.45), Inches(12.0), Inches(0.5),
             font_size=14, italic=True, colour=ACCENT2, align=PP_ALIGN.CENTER)


def slide_10_score(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Startup Score")
    heading(s, "Every Opportunity Gets a Startup Score", size=34)
    slide_number(s, num, total)

    add_text(s, "Example: AI-Powered Youth Sports Scheduling Platform",
             Inches(0.6), Inches(1.85), Inches(9.0), Inches(0.5),
             font_size=16, italic=True, colour=LIGHT_GREY)

    bars = [
        ("Demand",      92),
        ("Growth",      88),
        ("Competition", 38),   # lower = better
        ("Difficulty",  41),   # lower = better
    ]
    for i, (label, pct) in enumerate(bars):
        score_bar(s, label, pct,
                  left=Inches(0.8),
                  top=Inches(2.55) + i * Inches(0.72))

    add_rect(s, Inches(6.5), Inches(2.3), Inches(3.0), Inches(2.8), CARD_BG)
    add_text(s, "Overall", Inches(6.5), Inches(2.38), Inches(3.0), Inches(0.5),
             font_size=15, colour=LIGHT_GREY, align=PP_ALIGN.CENTER)
    add_text(s, "89", Inches(6.5), Inches(2.85), Inches(3.0), Inches(1.3),
             font_size=72, bold=True, colour=ACCENT, align=PP_ALIGN.CENTER)
    add_text(s, "/ 100", Inches(6.5), Inches(4.0), Inches(3.0), Inches(0.45),
             font_size=18, colour=LIGHT_GREY, align=PP_ALIGN.CENTER)

    add_text(s, "Market size: $4.2B  ·  Growth rate: 18% YoY  ·  Willingess to pay: $29–$99/mo",
             Inches(0.6), Inches(5.7), Inches(12.0), Inches(0.45),
             font_size=14, colour=LIGHT_GREY)


def slide_11_financial(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Financial Model")
    heading(s, "Three-Scenario Financial Projections", size=34)
    slide_number(s, num, total)

    scenarios = [
        ("Conservative", "$180K", "$820K",  "$2.1M",  LIGHT_GREY),
        ("Expected",     "$310K", "$1.4M",  "$4.8M",  ACCENT2),
        ("Optimistic",   "$520K", "$2.9M",  "$9.6M",  ACCENT),
    ]
    for i, (name, y1, y2, y3, col) in enumerate(scenarios):
        lx = Inches(0.5) + i * Inches(4.25)
        add_rect(s, lx, Inches(1.85), Inches(3.95), Inches(3.2), CARD_BG)
        add_rect(s, lx, Inches(1.85), Inches(3.95), Inches(0.42), col)
        add_text(s, name, lx, Inches(1.85), Inches(3.95), Inches(0.42),
                 font_size=14, bold=True, colour=WHITE, align=PP_ALIGN.CENTER)
        for j, (yr, rev) in enumerate([("Year 1", y1), ("Year 2", y2), ("Year 3", y3)]):
            ty = Inches(2.45) + j * Inches(0.85)
            add_text(s, yr, lx + Inches(0.2), ty, Inches(1.5), Inches(0.5),
                     font_size=13, colour=LIGHT_GREY)
            add_text(s, rev, lx + Inches(1.7), ty, Inches(2.0), Inches(0.5),
                     font_size=18, bold=True, colour=col)

    add_text(s, "Key Metrics (Expected Scenario):",
             Inches(0.6), Inches(5.3), Inches(6.0), Inches(0.4),
             font_size=14, bold=True, colour=WHITE)
    metrics = [
        "LTV / CAC ratio: 4.2×",
        "Gross margin: 78%",
        "Break-even: Month 14",
        "Payback period: 11 months",
    ]
    two_col(s, metrics[:2], metrics[2:], top=Inches(5.75), size=14)

    add_text(s,
             "⚠  Projections are estimates only. Not financial advice. Consult a qualified advisor.",
             Inches(0.6), Inches(6.85), Inches(12.0), Inches(0.4),
             font_size=11, italic=True, colour=LIGHT_GREY)


def slide_12_revenue_model(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Revenue Model")
    heading(s, "Four Monetisation Tiers", size=36)
    slide_number(s, num, total)

    tiers = [
        ("Free",        "$0/mo",   LIGHT_GREY,
         "• 3 opportunities/month\n• Basic planning tools\n• 2 agent runs/day"),
        ("Pro",         "$49/mo",  ACCENT2,
         "• Unlimited opportunities\n• All 12 agents\n• Advanced forecasting\n• Collaboration"),
        ("Enterprise",  "$299/mo", ACCENT,
         "• Multi-team workspace\n• Custom agents\n• White-label\n• Priority support"),
        ("Marketplace", "Rev-share", RGBColor(0xFF,0xA5,0x00),
         "• Templates & plugins\n• Expert services\n• Partner integrations"),
    ]
    for i, (name, price, col, features) in enumerate(tiers):
        lx = Inches(0.4) + i * Inches(3.22)
        add_rect(s, lx, Inches(1.85), Inches(3.0), Inches(4.5), CARD_BG)
        add_rect(s, lx, Inches(1.85), Inches(3.0), Inches(0.45), col)
        add_text(s, name, lx, Inches(1.85), Inches(3.0), Inches(0.45),
                 font_size=15, bold=True, colour=WHITE, align=PP_ALIGN.CENTER)
        add_text(s, price, lx + Inches(0.15), Inches(2.4), Inches(2.7), Inches(0.55),
                 font_size=22, bold=True, colour=col)
        add_text(s, features, lx + Inches(0.15), Inches(3.05), Inches(2.7), Inches(3.0),
                 font_size=12, colour=LIGHT_GREY)


def slide_13_why(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Why We Win")
    heading(s, "End-to-End vs Point Solutions", size=36)
    slide_number(s, num, total)

    add_text(s, "Existing tools handle one slice. AI Startup Factory connects the entire lifecycle.",
             Inches(0.6), Inches(1.85), Inches(12.0), Inches(0.5),
             font_size=16, colour=LIGHT_GREY)

    rows = [
        ("Discovery",   "Manual research / luck",     "Opportunity Hunter + live data"),
        ("Validation",  "Expensive agencies",          "6 sub-agents, automated"),
        ("Business design", "Consultants ($$$)",       "Business Architect in minutes"),
        ("Financials",  "Excel models",                "Financial Agent, 3 scenarios"),
        ("Investor prep","Pitch coaches",              "Investor Readiness Agent"),
        ("Execution",   "Project management tools",   "Execution Coach, daily missions"),
        ("Growth",      "Analytics dashboards",        "Growth Agent, auto-experiments"),
    ]
    headers = ["Capability", "Today (Manual)", "AI Startup Factory"]
    col_widths = [Inches(3.0), Inches(4.5), Inches(4.5)]
    col_xs = [Inches(0.4), Inches(3.5), Inches(8.1)]

    for ci, (h, w, x) in enumerate(zip(headers, col_widths, col_xs)):
        add_rect(s, x, Inches(2.5), w, Inches(0.4), ACCENT)
        add_text(s, h, x + Inches(0.1), Inches(2.5), w - Inches(0.15), Inches(0.4),
                 font_size=13, bold=True, colour=WHITE)

    for ri, row in enumerate(rows):
        ty = Inches(2.95) + ri * Inches(0.53)
        bg = CARD_BG if ri % 2 == 0 else DARK_BG
        add_rect(s, col_xs[0], ty, sum(col_widths) + Inches(0.2), Inches(0.5), bg)
        for ci, (cell, w, x) in enumerate(zip(row, col_widths, col_xs)):
            colour = ACCENT2 if ci == 2 else WHITE if ci == 0 else LIGHT_GREY
            add_text(s, cell, x + Inches(0.1), ty, w - Inches(0.15), Inches(0.48),
                     font_size=12, colour=colour)


def slide_14_roadmap(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s)
    section_tag(s, "Roadmap")
    heading(s, "From MVP to Autonomous Incubator", size=36)
    slide_number(s, num, total)

    phases = [
        ("Phase 1\nQ3 2026", "MVP Launch",
         "• Core 12 agents live\n• Web dashboard\n• Free + Pro tiers\n• GPT-4o powered"),
        ("Phase 2\nQ4 2026", "Scale",
         "• Real-time data feeds\n• Enterprise tier\n• Team collaboration\n• Mobile app"),
        ("Phase 3\nQ1 2027", "Autonomy",
         "• Self-running pipelines\n• Agent marketplace\n• API for builders\n• Multi-model routing"),
    ]
    for i, (phase, title, items) in enumerate(phases):
        lx = Inches(0.5) + i * Inches(4.25)
        add_rect(s, lx, Inches(1.85), Inches(4.0), Inches(4.8), CARD_BG)
        add_rect(s, lx, Inches(1.85), Inches(4.0), Inches(0.5), ACCENT if i == 0 else ACCENT2 if i == 1 else RGBColor(0xFF,0xA5,0x00))
        add_text(s, phase, lx + Inches(0.15), Inches(1.85), Inches(3.7), Inches(0.5),
                 font_size=12, bold=True, colour=WHITE)
        add_text(s, title, lx + Inches(0.15), Inches(2.45), Inches(3.7), Inches(0.5),
                 font_size=17, bold=True, colour=WHITE)
        add_text(s, items, lx + Inches(0.15), Inches(3.0), Inches(3.7), Inches(3.4),
                 font_size=13, colour=LIGHT_GREY)


def slide_15_cta(prs, num, total):
    s = blank_slide(prs)
    fill_bg(s)
    accent_bar(s, top=0, height=Inches(0.12))
    add_rect(s, 0, SLIDE_H - Inches(0.12), SLIDE_W, Inches(0.12), ACCENT)

    add_text(s, "Ready to Build Your Next Startup?",
             Inches(0.8), Inches(1.6), Inches(11.5), Inches(1.0),
             font_size=42, bold=True, colour=WHITE, align=PP_ALIGN.CENTER)

    add_text(s,
             "AI Startup Factory turns market signals into funded companies.\n"
             "Continuously. Automatically. Trustably.",
             Inches(0.8), Inches(2.75), Inches(11.5), Inches(0.9),
             font_size=20, colour=ACCENT2, align=PP_ALIGN.CENTER, italic=True)

    ctas = [
        ("Try Free", "Start discovering\nopportunities today"),
        ("Invest",   "Back the next evolution\nin entrepreneurship"),
        ("Partner",  "Integrate your tools into\nthe AI Startup Factory"),
    ]
    for i, (label, sub) in enumerate(ctas):
        lx = Inches(1.2) + i * Inches(3.8)
        add_rect(s, lx, Inches(3.9), Inches(3.3), Inches(1.8),
                 ACCENT if i == 0 else CARD_BG)
        add_text(s, label, lx, Inches(3.95), Inches(3.3), Inches(0.6),
                 font_size=20, bold=True, colour=WHITE, align=PP_ALIGN.CENTER)
        add_text(s, sub, lx + Inches(0.15), Inches(4.55), Inches(3.0), Inches(0.95),
                 font_size=13, colour=LIGHT_GREY, align=PP_ALIGN.CENTER)

    add_text(s, "Built with Claude Opus  ·  Powered by GPT-4o  ·  Data: Google · Microsoft · Stocks",
             Inches(0.8), Inches(6.55), Inches(11.5), Inches(0.5),
             font_size=12, colour=LIGHT_GREY, align=PP_ALIGN.CENTER)


# ═══════════════════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    prs = new_prs()
    total = 15

    slide_01_title(prs)
    slide_02_problem(prs, 2, total)
    slide_03_solution(prs, 3, total)
    slide_04_dashboard(prs, 4, total)
    slide_05_agents(prs, 5, total)
    slide_06_validation_agents(prs, 6, total)
    slide_07_debate(prs, 7, total)
    slide_08_data(prs, 8, total)
    slide_09_trust(prs, 9, total)
    slide_10_score(prs, 10, total)
    slide_11_financial(prs, 11, total)
    slide_12_revenue_model(prs, 12, total)
    slide_13_why(prs, 13, total)
    slide_14_roadmap(prs, 14, total)
    slide_15_cta(prs, 15, total)

    out_path = os.path.join(os.path.dirname(__file__), "AI_Startup_Factory_Pitch.pptx")
    prs.save(out_path)
    print(f"[OK] Saved: {out_path}")
    print(f"     Slides: {total}")


if __name__ == "__main__":
    main()
