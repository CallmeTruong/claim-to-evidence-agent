from __future__ import annotations

import hashlib

from tavily import TavilyClient


def stable_id(text: str, prefix: str) -> str:
    digest = hashlib.md5(text.encode("utf-8")).hexdigest()[:8]
    return f"{prefix}{digest}"


class WebSearcher:
    def __init__(self, api_key: str, max_results: int = 5):
        self.client = TavilyClient(api_key=api_key)
        self.max_results = max_results

    def search(self, query: str) -> list[dict]:
        response = self.client.search(
            query=query,
            max_results=self.max_results,
            search_depth="basic",
            include_answer=False,
        )

        sources = []
        for item in response.get("results", []):
            title = item.get("title") or "Untitled source"
            url = item.get("url") or ""
            content = item.get("content") or ""
            source_key = url or f"{title}-{content}"
            sources.append(
                {
                    "source_id": stable_id(source_key, "S"),
                    "title": title,
                    "url": url,
                    "content": content,
                    "search_score": float(item.get("score") or 0),
                    "query": query,
                }
            )

        return sources


def unique_sources(sources: list[dict]) -> list[dict]:
    seen = set()
    output = []
    for source in sources:
        source_id = source["source_id"]
        if source_id in seen:
            continue
        seen.add(source_id)
        output.append(source)
    return output

