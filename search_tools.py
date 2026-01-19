"""
Search utilities for the Ethical AI risk engine.

Uses Tavily to run targeted queries about a company's potential labor and environmental issues.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional, Set

from dotenv import load_dotenv
from tavily import TavilyClient


load_dotenv()


@dataclass
class SearchResult:
    url: str
    snippet: str


class SearchAgent:
    """Runs focused Tavily searches for risk-related events."""

    def __init__(self, api_key: Optional[str] = None, max_results: int = 5) -> None:
        self.client = TavilyClient(api_key=api_key)
        self.max_results = max_results

    @staticmethod
    def _queries(company_name: str) -> List[str]:
        base = company_name.strip()
        return [
            f"{base} labor violations",
            f"{base} environmental fines",
            f"{base} supply chain scandal",
        ]

    def search(self, company_name: str) -> List[SearchResult]:
        """Run multiple risk-focused searches and combine results."""
        deduped_urls: Set[str] = set()
        combined: List[SearchResult] = []

        for query in self._queries(company_name):
            response = self.client.search(query, max_results=self.max_results, search_depth="advanced")
            results = response.get("results", []) if isinstance(response, dict) else []

            for item in results:
                url = item.get("url")
                if not url or url in deduped_urls:
                    continue
                snippet = item.get("content") or item.get("snippet") or ""
                combined.append(SearchResult(url=url, snippet=snippet))
                deduped_urls.add(url)

        return combined

