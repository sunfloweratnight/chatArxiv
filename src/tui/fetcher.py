"""Async wrapper around the arxiv library for fetching papers by category."""

import asyncio
from typing import List, Tuple

from tui.fetcher_base import BaseFetcher, Paper


class PaperFetcher(BaseFetcher):
    """Fetches papers from arXiv by category, with async wrapping and pagination.

    Extends BaseFetcher with async concurrent fetching across all configured
    categories and client-side pagination (PAGE_SIZE chunks).
    """

    CONFIG_PATH = "arxiv_categories.json"
    DEFAULT_MAX_RESULTS = 50
    PAGE_SIZE = 20

    def __init__(self):
        self.categories: List[dict] = []
        self._papers: List[Paper] = []
        self._offset: int = 0

    def load_categories(self) -> List[dict]:
        """Load categories from config file, falling back to defaults."""
        self.categories = super().load_categories()
        return self.categories

    async def fetch_all(self, max_per_category: int = DEFAULT_MAX_RESULTS) -> List[Paper]:
        """Fetch papers from all configured categories concurrently."""
        self._papers = []
        self._offset = 0

        tasks = [
            asyncio.to_thread(
                self.fetch_category_sync,
                cat["code"],
                max_per_category,
            )
            for cat in self.categories
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        seen_ids = set()
        all_papers: List[Paper] = []
        for result in results:
            if isinstance(result, Exception):
                continue  # skip categories that failed
            for paper in result:
                if paper.short_id not in seen_ids:
                    seen_ids.add(paper.short_id)
                    all_papers.append(paper)

        all_papers.sort(key=lambda p: p.published, reverse=True)
        self._papers = all_papers
        return all_papers

    def get_page(self) -> Tuple[List[Paper], bool]:
        """Return the next page of papers and whether more are available."""
        start = self._offset
        end = min(start + self.PAGE_SIZE, len(self._papers))
        self._offset = end
        has_more = end < len(self._papers)
        return self._papers[start:end], has_more

    def reset_offset(self) -> None:
        """Reset pagination to the beginning."""
        self._offset = 0

    @property
    def total_count(self) -> int:
        return len(self._papers)
