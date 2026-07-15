"""arXiv API access — shared fetch, dedupe, and sort logic."""

import asyncio
import logging
from typing import List

import arxiv

from core.models import Paper

logger = logging.getLogger(__name__)


def dedupe_and_sort(papers: List[Paper]) -> List[Paper]:
    """Remove duplicate short_ids, keeping first occurrence; sort by date desc."""
    seen: set[str] = set()
    unique: List[Paper] = []
    for paper in papers:
        if paper.short_id not in seen:
            seen.add(paper.short_id)
            unique.append(paper)
    unique.sort(key=lambda p: p.published, reverse=True)
    return unique


class ArxivFetcher:
    """Low-level arXiv API wrapper — one responsibility: fetch papers."""

    def fetch_category_sync(self, category: str, max_results: int) -> List[Paper]:
        """Synchronous fetch for a single arXiv category."""
        client = arxiv.Client()
        search = arxiv.Search(
            query=f"cat:{category}",
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )
        return [Paper.from_arxiv_result(r) for r in client.results(search)]

    async def fetch_categories(
        self,
        category_codes: List[str],
        max_per_category: int = 50,
    ) -> List[Paper]:
        """Fetch papers for multiple categories concurrently."""
        tasks = [
            asyncio.to_thread(self.fetch_category_sync, code, max_per_category)
            for code in category_codes
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        papers: List[Paper] = []
        for code, result in zip(category_codes, results):
            if isinstance(result, Exception):
                logger.warning("Category fetch failed for %s: %s", code, result)
                continue
            papers.extend(result)

        return dedupe_and_sort(papers)
