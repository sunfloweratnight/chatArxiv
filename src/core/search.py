"""Full-text search over paper fields."""

from typing import List, Optional

from core.models import Paper


def paper_matches_query(paper: Paper, query: str) -> bool:
    """Return True if query matches title, authors, summary, or arxiv id."""
    q = query.lower().strip()
    if not q:
        return True

    haystack = " ".join([
        paper.title,
        " ".join(paper.authors),
        paper.summary,
        paper.short_id,
        " ".join(paper.categories),
    ]).lower()

    return all(term in haystack for term in q.split())


def filter_papers(
    papers: List[Paper],
    query: Optional[str] = None,
    categories: Optional[List[str]] = None,
) -> List[Paper]:
    """Filter papers by optional search query and category codes."""
    result = papers

    if categories:
        cat_set = set(categories)
        result = [p for p in result if any(c in cat_set for c in p.categories)]

    if query and query.strip():
        result = [p for p in result if paper_matches_query(p, query)]

    return result
