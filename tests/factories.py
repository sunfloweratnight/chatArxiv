"""Shared test factories."""

from core.models import Paper


def make_paper(**kwargs) -> Paper:
    """Create a Paper with sensible defaults for tests."""
    defaults = {
        "title": "Test Paper Title",
        "authors": ["Author One"],
        "summary": "A test summary.",
        "published": "2026-05-01T00:00:00",
        "categories": ["cs.AI"],
        "pdf_url": "https://arxiv.org/pdf/2605.00001",
        "arxiv_id": "http://arxiv.org/abs/2605.00001",
        "short_id": "2605.00001",
    }
    defaults.update(kwargs)
    return Paper(**defaults)
