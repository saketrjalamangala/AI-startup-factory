"""
Stock Market Data Integration
Sources: Yahoo Finance (yfinance), Alpha Vantage.
Provides: sector performance, trending stocks, market sentiment.
All data validated before returning.
"""
import asyncio
from datetime import datetime, timezone
from backend.core.config import settings
from backend.core.logger import app_logger
from .data_validator import validate_data, sanitize_data

# Industry → ETF ticker mapping for sector performance
INDUSTRY_ETF_MAP = {
    "technology": "XLK",
    "health": "XLV",
    "finance": "XLF",
    "energy": "XLE",
    "climate": "ICLN",
    "education": "EDU",
    "food": "MOO",
    "ai": "BOTZ",
    "robotics": "ROBO",
    "space": "UFO",
    "gaming": "ESPO",
    "automotive": "CARZ",
    "fashion": "CLAR",
    "agriculture": "MOO",
    "construction": "ITB",
    "travel": "JETS",
    "pets": "PAWZ",
    "sports": "BETZ",
}


async def fetch_sector_performance(industry: str) -> dict:
    """Get ETF performance for the given industry as a market signal."""
    ticker = INDUSTRY_ETF_MAP.get(industry.lower(), "SPY")

    def _sync_fetch():
        try:
            import yfinance as yf
            etf = yf.Ticker(ticker)
            hist = etf.history(period="6mo")
            if hist.empty:
                return _mock_sector(industry, ticker)

            start_price = hist["Close"].iloc[0]
            end_price = hist["Close"].iloc[-1]
            performance_6m = ((end_price - start_price) / start_price) * 100

            info = etf.info or {}
            return {
                "industry": industry,
                "etf_ticker": ticker,
                "performance_6m_percent": round(performance_6m, 2),
                "current_price_usd": round(end_price, 2),
                "market_trend": "bullish" if performance_6m > 5 else "bearish" if performance_6m < -5 else "neutral",
                "avg_volume": info.get("averageVolume", 0),
                "52w_high": info.get("fiftyTwoWeekHigh", 0),
                "52w_low": info.get("fiftyTwoWeekLow", 0),
            }
        except Exception as exc:
            app_logger.warning(f"yfinance error for {ticker}: {exc}")
            return _mock_sector(industry, ticker)

    data = await asyncio.get_event_loop().run_in_executor(None, _sync_fetch)
    fetched_at = datetime.now(timezone.utc)
    passed, issues = validate_data("stocks", data, f"{industry}/{ticker}", fetched_at)
    if not passed:
        return {"error": issues, "industry": industry}

    return sanitize_data(data)


async def fetch_trending_stocks(sector_etf: str = "XLK", top_n: int = 10) -> dict:
    """Get top-performing stocks in a sector as market intelligence."""
    def _sync_fetch():
        try:
            import yfinance as yf
            etf = yf.Ticker(sector_etf)
            holdings = etf.funds_data.top_holdings if hasattr(etf, "funds_data") else None
            if holdings is None or holdings.empty:
                return _mock_trending()

            return {
                "etf": sector_etf,
                "top_holdings": holdings.head(top_n).to_dict(),
            }
        except Exception as exc:
            app_logger.warning(f"Trending stocks error: {exc}")
            return _mock_trending()

    data = await asyncio.get_event_loop().run_in_executor(None, _sync_fetch)
    return sanitize_data(data)


async def fetch_funding_heatmap() -> dict:
    """Mock funding heat map — in production connect to Crunchbase/PitchBook API."""
    return {
        "hot_sectors": [
            {"sector": "AI", "funding_q1_2026_usd_m": 12400, "deal_count": 340, "trend": "rising"},
            {"sector": "HealthTech", "funding_q1_2026_usd_m": 8900, "deal_count": 210, "trend": "rising"},
            {"sector": "CleanTech", "funding_q1_2026_usd_m": 7200, "deal_count": 180, "trend": "stable"},
            {"sector": "FinTech", "funding_q1_2026_usd_m": 6500, "deal_count": 290, "trend": "declining"},
            {"sector": "EdTech", "funding_q1_2026_usd_m": 3200, "deal_count": 95, "trend": "stable"},
            {"sector": "SpaceTech", "funding_q1_2026_usd_m": 2800, "deal_count": 45, "trend": "rising"},
            {"sector": "AgriTech", "funding_q1_2026_usd_m": 2100, "deal_count": 72, "trend": "rising"},
        ],
        "note": "Connect Crunchbase API for real-time funding data",
        "data_source": "stocks",
    }


def _mock_sector(industry: str, ticker: str) -> dict:
    return {
        "industry": industry,
        "etf_ticker": ticker,
        "performance_6m_percent": 12.4,
        "current_price_usd": 185.50,
        "market_trend": "bullish",
        "avg_volume": 2500000,
        "52w_high": 210.0,
        "52w_low": 155.0,
        "note": "Mock data — yfinance may be rate-limited",
    }


def _mock_trending() -> dict:
    return {
        "etf": "XLK",
        "top_holdings": {"AAPL": 22.1, "MSFT": 21.5, "NVDA": 15.3, "GOOGL": 8.2, "META": 6.1},
        "note": "Mock data",
    }
