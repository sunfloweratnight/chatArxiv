"""TUI paper fetcher with client-side pagination."""

from pathlib import Path
from typing import List, Tuple

from core.categories import CategoryRepository
from core.fetcher import ArxivFetcher
from core.models import Paper
from core.pagination import Paginator

__all__ = ["Paper", "PaperFetcher"]


class PaperFetcher:
    """Fetches papers from arXiv and paginates them for the TUI feed."""

    DEFAULT_MAX_RESULTS = 50
    PAGE_SIZE = 20

    def __init__(self, config_path: Path | None = None) -> None:
        self._categories = CategoryRepository(config_path)
        self._arxiv = ArxivFetcher()
        self._paginator = Paginator(page_size=self.PAGE_SIZE)
        self.categories: List[dict] = []

    def load_categories(self) -> List[dict]:
        self.categories = self._categories.load()
        return self.categories

    async def fetch_all(self, max_per_category: int = DEFAULT_MAX_RESULTS) -> List[Paper]:
        """Fetch papers from all configured categories."""
        if not self.categories:
            self.load_categories()
        codes = [c["code"] for c in self.categories]
        papers = await self._arxiv.fetch_categories(codes, max_per_category)
        self._paginator.reset(papers)
        return papers

    def get_page(self) -> Tuple[List[Paper], bool]:
        return self._paginator.next_page()

    def reset_offset(self) -> None:
        self._paginator.rewind()

    @property
    def total_count(self) -> int:
        return self._paginator.total
