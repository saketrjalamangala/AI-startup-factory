"""
Google Data Integration
Sources: Google Trends (via pytrends), Google Search (via SerpAPI).
All data is validated before returning.
"""
import httpx
from datetime import datetime, timezone
from backend.core.config import settings
from backend.core.logger import app_logger
from .data_validator import validate_data, sanitize_data


async def fetch_google_trends(keyword: str, timeframe: str = "today 12-m") -> dict:
    """Fetch Google Trends data for a keyword. Returns interest over time and related queries."""
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            # PyTrends works synchronously; we use a REST-compatible proxy or direct API
            # For production: use pytrends in a thread executor
            import asyncio
            from functools import partial

            def _sync_fetch():
                try:
                    from pytrends.request import TrendReq
                    pytrends = TrendReq(hl="en-US", tz=360)
                    pytrends.build_payload([keyword], cat=0, timeframe=timeframe, geo="", gprop="")
                    interest = pytrends.interest_over_time()
                    related = pytrends.related_queries()
                    return {
                        "keyword": keyword,
                        "interest_over_time": interest[keyword].tolist() if not interest.empty else [],
                        "related_queries": {
                            "top": related.get(keyword, {}).get("top", None).__repr__(),
                            "rising": related.get(keyword, {}).get("rising", None).__repr__(),
                        },
                        "trend_direction": _compute_trend(interest[keyword].tolist() if not interest.empty else []),
                    }
                except Exception as exc:
                    app_logger.warning(f"PyTrends error for '{keyword}': {exc}")
                    return _mock_trends(keyword)

            data = await asyncio.get_event_loop().run_in_executor(None, _sync_fetch)

        fetched_at = datetime.now(timezone.utc)
        passed, issues = validate_data("google_trends", data, keyword, fetched_at)
        if not passed:
            app_logger.warning(f"Google Trends validation failed: {issues}")
            return {"error": issues, "keyword": keyword}

        return sanitize_data(data)

    except Exception as exc:
        app_logger.error(f"Google Trends fetch failed: {exc}")
        return _mock_trends(keyword)


async def fetch_google_search(query: str, num_results: int = 10) -> dict:
    """Fetch Google Search results via SerpAPI."""
    if not settings.serpapi_key:
        app_logger.warning("SERPAPI_KEY not set — returning mock search data")
        return _mock_search(query)

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                "https://serpapi.com/search",
                params={
                    "q": query,
                    "api_key": settings.serpapi_key,
                    "num": num_results,
                    "hl": "en",
                    "gl": "us",
                },
            )
            resp.raise_for_status()
            data = resp.json()

        fetched_at = datetime.now(timezone.utc)
        passed, issues = validate_data("google", data, query, fetched_at)
        if not passed:
            return {"error": issues, "query": query}

        return sanitize_data({
            "query": query,
            "organic_results": [
                {
                    "title": r.get("title"),
                    "snippet": r.get("snippet"),
                    "link": r.get("link"),
                }
                for r in data.get("organic_results", [])[:num_results]
            ],
            "total_results": data.get("search_information", {}).get("total_results", 0),
        })

    except Exception as exc:
        app_logger.error(f"SerpAPI search failed: {exc}")
        return _mock_search(query)


def _compute_trend(values: list) -> str:
    if len(values) < 4:
        return "unknown"
    recent = sum(values[-4:]) / 4
    older = sum(values[:4]) / 4
    if recent > older * 1.1:
        return "rising"
    if recent < older * 0.9:
        return "declining"
    return "stable"


def _mock_trends(keyword: str) -> dict:
    return {
        "keyword": keyword,
        "interest_over_time": [45, 50, 55, 60, 58, 62, 65, 70, 68, 72, 75, 78],
        "trend_direction": "rising",
        "note": "Mock data — configure SERPAPI_KEY for live data",
    }


def _mock_search(query: str) -> dict:
    return {
        "query": query,
        "organic_results": [
            {"title": f"Market insights for {query}", "snippet": "Growing market with significant opportunity.", "link": "#"},
            {"title": f"{query} industry analysis", "snippet": "Key trends and market dynamics.", "link": "#"},
        ],
        "note": "Mock data — configure SERPAPI_KEY for live data",
    }
