"""Domain models."""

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
