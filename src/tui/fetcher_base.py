"""Shared arXiv paper data model and base fetching logic.

Used by both the TUI (src/tui/fetcher.py) and the backend (backend/fetcher.py).
"""

import json
import os
from dataclasses import dataclass
from typing import List

import arxiv


@dataclass
class Paper:
    """A single arXiv paper with metadata extracted from the API response."""

    title: str
    authors: List[str]
    summary: str
    published: str  # ISO-formatted date string
    categories: List[str]
    pdf_url: str
    arxiv_id: str  # full entry ID
    short_id: str  # e.g. "2505.01234"

    @classmethod
    def from_arxiv_result(cls, result: arxiv.Result) -> "Paper":
        return cls(
            title=result.title,
            authors=[author.name for author in result.authors],
            summary=result.summary.replace("\n", " ").strip(),
            published=result.published.isoformat() if result.published else "",
            categories=result.categories,
            pdf_url=result.pdf_url,
            arxiv_id=result.entry_id,
            short_id=result.get_short_id(),
        )

    def to_dict(self) -> dict:
        return {
            "title": self.title,
            "authors": self.authors,
            "summary": self.summary,
            "published": self.published,
            "categories": self.categories,
            "pdf_url": self.pdf_url,
            "arxiv_id": self.arxiv_id,
            "short_id": self.short_id,
        }


class BaseFetcher:
    """Base arXiv fetcher — shared fetching logic for TUI and backend.

    Subclasses provide their own `CONFIG_PATH` and may override
    `load_categories()` or add pagination / caching layers.
    """

    DEFAULT_CATEGORIES = [
        {"code": "cs.AI", "label": "AI"},
        {"code": "cs.CL", "label": "NLP"},
        {"code": "cs.LG", "label": "ML"},
    ]

    CONFIG_PATH: str = "arxiv_categories.json"

    def load_categories(self) -> List[dict]:
        """Load categories from config file, falling back to defaults."""
        if os.path.exists(self.CONFIG_PATH):
            try:
                with open(self.CONFIG_PATH) as f:
                    data = json.load(f)
                return data.get("categories", self.DEFAULT_CATEGORIES)
            except (json.JSONDecodeError, KeyError):
                pass
        return self.DEFAULT_CATEGORIES

    def fetch_category_sync(
        self, category: str, max_results: int
    ) -> List[Paper]:
        """Synchronous fetch for a single arXiv category."""
        client = arxiv.Client()
        search = arxiv.Search(
            query=f"cat:{category}",
            max_results=max_results,
            sort_by=arxiv.SortCriterion.SubmittedDate,
            sort_order=arxiv.SortOrder.Descending,
        )
        return [Paper.from_arxiv_result(r) for r in client.results(search)]
