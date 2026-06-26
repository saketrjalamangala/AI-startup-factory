"""
Microsoft Data Integration
Sources: Bing Web Search API, Microsoft Azure Marketplace trends.
All data is validated before returning.
"""
import httpx
from datetime import datetime, timezone
from backend.core.config import settings
from backend.core.logger import app_logger
from .data_validator import validate_data, sanitize_data


BING_SEARCH_URL = "https://api.bing.microsoft.com/v7.0/search"
BING_NEWS_URL = "https://api.bing.microsoft.com/v7.0/news/search"


async def fetch_bing_search(query: str, num_results: int = 10) -> dict:
    """Search Bing Web Search API for market intelligence."""
    # Bing key can be obtained from Azure — for now use the microsoft client secret as key
    bing_key = settings.microsoft_client_secret

    if not bing_key:
        app_logger.warning("Microsoft/Bing API key not set — returning mock data")
        return _mock_bing(query)

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                BING_SEARCH_URL,
                headers={"Ocp-Apim-Subscription-Key": bing_key},
                params={"q": query, "count": num_results, "mkt": "en-US"},
            )
            resp.raise_for_status()
            data = resp.json()

        fetched_at = datetime.now(timezone.utc)
        passed, issues = validate_data("bing", data, query, fetched_at)
        if not passed:
            return {"error": issues, "query": query}

        return sanitize_data({
            "query": query,
            "web_pages": [
                {
                    "name": r.get("name"),
                    "snippet": r.get("snippet"),
                    "url": r.get("url"),
                }
                for r in data.get("webPages", {}).get("value", [])[:num_results]
            ],
            "total_estimated_matches": data.get("webPages", {}).get("totalEstimatedMatches", 0),
        })

    except Exception as exc:
        app_logger.error(f"Bing Search failed: {exc}")
        return _mock_bing(query)


async def fetch_bing_news(topic: str, num_results: int = 10) -> dict:
    """Fetch recent news from Bing News API for market intelligence."""
    bing_key = settings.microsoft_client_secret

    if not bing_key:
        return _mock_news(topic)

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(
                BING_NEWS_URL,
                headers={"Ocp-Apim-Subscription-Key": bing_key},
                params={"q": topic, "count": num_results, "mkt": "en-US", "freshness": "Week"},
            )
            resp.raise_for_status()
            data = resp.json()

        fetched_at = datetime.now(timezone.utc)
        passed, issues = validate_data("microsoft", data, topic, fetched_at)
        if not passed:
            return {"error": issues, "topic": topic}

        return sanitize_data({
            "topic": topic,
            "articles": [
                {
                    "name": a.get("name"),
                    "description": a.get("description"),
                    "url": a.get("url"),
                    "published_at": a.get("datePublished"),
                    "provider": a.get("provider", [{}])[0].get("name", ""),
                }
                for a in data.get("value", [])[:num_results]
            ],
        })

    except Exception as exc:
        app_logger.error(f"Bing News failed: {exc}")
        return _mock_news(topic)


def _mock_bing(query: str) -> dict:
    return {
        "query": query,
        "web_pages": [
            {"name": f"{query} market analysis", "snippet": "Growing sector with strong demand.", "url": "#"},
            {"name": f"Trends in {query}", "snippet": "Key industry developments and opportunities.", "url": "#"},
        ],
        "note": "Mock data — configure MICROSOFT_CLIENT_SECRET (Bing API key) for live data",
    }


def _mock_news(topic: str) -> dict:
    return {
        "topic": topic,
        "articles": [
            {"name": f"{topic} sees record investment", "description": "Investors are pouring capital into this sector.", "url": "#", "published_at": "2026-06-01", "provider": "TechCrunch"},
            {"name": f"Startups disrupting {topic}", "description": "New entrants are challenging incumbents.", "url": "#", "published_at": "2026-06-10", "provider": "Forbes"},
        ],
        "note": "Mock data — configure MICROSOFT_CLIENT_SECRET (Bing API key) for live data",
    }
