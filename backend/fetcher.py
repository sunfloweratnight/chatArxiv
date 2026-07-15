"""Async arXiv fetcher with pre-fetch cache — uses shared BaseFetcher."""

import asyncio
import logging
import os
import time
from datetime import datetime, timezone
from typing import List, Optional


from tui.fetcher_base import BaseFetcher, Paper

logger = logging.getLogger("chatArxiv.fetcher")


class PaperFetcher(BaseFetcher):
    """Low-level arXiv API wrapper — fetches papers for given category codes."""

    CONFIG_PATH = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..",
        "arxiv_categories.json",
    )

    async def fetch_papers(
        self,
        categories: List[str],
        max_per_category: int = 50,
    ) -> List[Paper]:
        """Fetch papers for given categories concurrently, deduplicate, sort by date desc."""
        tasks = [
            asyncio.to_thread(self.fetch_category_sync, code, max_per_category)
            for code in categories
        ]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        seen: set[str] = set()
        papers: List[Paper] = []
        for result in results:
            if isinstance(result, Exception):
                logger.warning(f"Category fetch failed: {result}")
                continue
            for p in result:
                if p.short_id not in seen:
                    seen.add(p.short_id)
                    papers.append(p)

        papers.sort(key=lambda p: p.published, reverse=True)
        return papers


class PaperCache:
    """Pre-fetched paper cache.

    On construction, fetches a large batch of papers from all configured
    arXiv categories and stores them in memory, sorted by date descending.
    API reads are instant — no live arXiv calls per request.

    Cache can be refreshed manually or on a timer.
    """

    def __init__(
        self,
        fetcher: PaperFetcher,
        max_per_category: int = 200,
    ):
        self._fetcher = fetcher
        self._max_per_category = max_per_category
        self._papers: List[Paper] = []
        self._last_updated: Optional[datetime] = None
        self._fetching = False
        self._ready = asyncio.Event()

    @property
    def papers(self) -> List[Paper]:
        return self._papers

    @property
    def last_updated(self) -> Optional[str]:
        if self._last_updated is None:
            return None
        return self._last_updated.isoformat()

    @property
    def total(self) -> int:
        return len(self._papers)

    @property
    def is_ready(self) -> bool:
        return self._ready.is_set()

    async def wait_until_ready(self, timeout: float = 60.0):
        """Block until the initial fetch completes."""
        await asyncio.wait_for(self._ready.wait(), timeout=timeout)

    async def pre_fetch(self):
        """Fetch all configured categories and populate the cache.

        Called once on startup. Sets the ready event when done.
        """
        if self._fetching:
            return
        self._fetching = True
        logger.info("Pre-fetching papers for all configured categories...")
        t0 = time.monotonic()

        try:
            categories = self._fetcher.load_categories()
            codes = [c["code"] for c in categories]
            papers = await self._fetcher.fetch_papers(
                categories=codes,
                max_per_category=self._max_per_category,
            )
            self._papers = papers
            self._last_updated = datetime.now(timezone.utc)
            elapsed = time.monotonic() - t0
            logger.info(
                f"Cache populated: {len(papers)} papers across "
                f"{len(codes)} categories in {elapsed:.1f}s"
            )
        except Exception as e:
            logger.error(f"Pre-fetch failed: {e}")
            raise
        finally:
            self._fetching = False
            self._ready.set()

    async def refresh(self) -> dict:
        """Refresh the cache. Returns status info."""
        if self._fetching:
            return {"status": "skipped", "reason": "refresh already in progress"}

        logger.info("Refreshing paper cache...")
        t0 = time.monotonic()
        self._fetching = True

        try:
            old_total = self.total
            categories = self._fetcher.load_categories()
            codes = [c["code"] for c in categories]
            papers = await self._fetcher.fetch_papers(
                categories=codes,
                max_per_category=self._max_per_category,
            )
            self._papers = papers
            self._last_updated = datetime.now(timezone.utc)
            elapsed = time.monotonic() - t0
            logger.info(
                f"Cache refreshed: {len(papers)} papers "
                f"(was {old_total}) in {elapsed:.1f}s"
            )
            return {
                "status": "ok",
                "total": len(papers),
                "previous_total": old_total,
                "elapsed_seconds": round(elapsed, 1),
                "last_updated": self.last_updated,
            }
        except Exception as e:
            logger.error(f"Cache refresh failed: {e}")
            return {"status": "error", "reason": str(e)}
        finally:
            self._fetching = False

    def get_papers(
        self,
        categories: Optional[List[str]] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> dict:
        """Return a paginated slice of cached papers, optionally filtered by category.

        Returns a dict compatible with the /api/papers response shape,
        plus cache metadata.
        """
        # Filter by category if requested
        if categories:
            cat_set = set(categories)
            papers = [
                p for p in self._papers
                if any(c in cat_set for c in p.categories)
            ]
        else:
            papers = self._papers

        total = len(papers)
        start = (page - 1) * page_size
        end = start + page_size
        page_papers = papers[start:end]

        return {
            "papers": [p.to_dict() for p in page_papers],
            "total": total,
            "page": page,
            "page_size": page_size,
            "has_more": end < total,
            "cache_total": self.total,
            "last_updated": self.last_updated,
        }
