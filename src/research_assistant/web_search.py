"""Google Custom Search calls. This module must only ever receive short
search-query strings that a human has approved via query_gate — never raw
document text.
"""
import requests

from research_assistant.config import Config

SEARCH_URL = "https://www.googleapis.com/customsearch/v1"


def search(config: Config, query: str, num: int = 5) -> list[dict]:
    if not config.google_api_key or not config.google_cse_id:
        raise RuntimeError(
            "GOOGLE_API_KEY and GOOGLE_CSE_ID must be set in .env to use web research."
        )
    resp = requests.get(
        SEARCH_URL,
        params={
            "key": config.google_api_key,
            "cx": config.google_cse_id,
            "q": query,
            "num": num,
        },
        timeout=30,
    )
    resp.raise_for_status()
    items = resp.json().get("items", [])
    return [
        {"title": i.get("title", ""), "link": i.get("link", ""), "snippet": i.get("snippet", "")}
        for i in items
    ]
