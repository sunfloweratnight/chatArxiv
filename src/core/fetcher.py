"""arXiv API access — shared fetch, dedupe, and sort logic."""

import asyncio
import logging
from datetime import datetime
from typing import List, Optional

import arxiv

from core.models import Paper

logger = logging.getLogger(__name__)

ARXIV_DELAY_SECONDS = 3.0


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


def merge_papers(existing: List[Paper], new: List[Paper]) -> List[Paper]:
    """Merge two paper lists, dedupe by short_id, sort by date desc."""
    return dedupe_and_sort(existing + new)


def _iso_to_arxiv_date(iso: str) -> str:
    """Convert ISO datetime to arXiv submittedDate token YYYYMMDD."""
    if not iso:
        return "19910101"
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return dt.strftime("%Y%m%d")
    except ValueError:
        return iso[:10].replace("-", "")


class ArxivFetcher:
    """Low-level arXiv API wrapper — one responsibility: fetch papers."""

    def __init__(self, delay_seconds: float = ARXIV_DELAY_SECONDS):
        self._delay = delay_seconds

    def fetch_category_sync(
        self,
        category: str,
        max_results: int,
        before_iso: Optional[str] = None,
    ) -> List[Paper]:
        """Synchronous fetch for a single arXiv category."""
        if before_iso:
            before = _iso_to_arxiv_date(before_iso)
            query = f"cat:{category} AND submittedDate:[19910101 TO {before}0000]"
        else:
            query = f"cat:{category}"

        client = arxiv.Client(page_size=100, delay_seconds=self._delay, num_retries=3)
        search = arxiv.Search(
            query=query,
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

    async def fetch_older_batch(
        self,
        category_codes: List[str],
        oldest_by_category: dict[str, str],
        batch_per_category: int = 30,
        known_ids: Optional[set[str]] = None,
    ) -> List[Paper]:
        """Fetch older papers per category sequentially (arXiv rate limits)."""
        known = known_ids or set()
        collected: List[Paper] = []

        for code in category_codes:
            before = oldest_by_category.get(code)
            if not before:
                continue
            try:
                batch = await asyncio.to_thread(
                    self.fetch_category_sync,
                    code,
                    batch_per_category,
                    before,
                )
                for paper in batch:
                    if paper.short_id not in known:
                        collected.append(paper)
                        known.add(paper.short_id)
            except Exception as e:
                logger.warning("Older fetch failed for %s: %s", code, e)
            await asyncio.sleep(self._delay)

        return collected
