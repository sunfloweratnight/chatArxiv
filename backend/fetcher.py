"""Backend paper cache — pre-fetch, live endless fetch, and serve from memory."""

import asyncio
import logging
import os
import time
from datetime import datetime, timezone
from typing import List, Optional

from core.categories import CategoryRepository
from core.fetcher import ArxivFetcher, merge_papers
from core.models import Paper
from core.pagination import paginate
from core.search import filter_papers

logger = logging.getLogger("chatArxiv.fetcher")

LIVE_BATCH = int(os.getenv("LIVE_FETCH_BATCH", "30"))


class PaperCache:
    """Pre-fetched paper cache with on-demand live arXiv fetching."""

    def __init__(
        self,
        categories: CategoryRepository | None = None,
        arxiv: ArxivFetcher | None = None,
        max_per_category: int = 200,
    ):
        self._categories = categories or CategoryRepository()
        self._arxiv = arxiv or ArxivFetcher()
        self._max_per_category = max_per_category
        self._papers: List[Paper] = []
        self._last_updated: Optional[datetime] = None
        self._fetching = False
        self._live_lock = asyncio.Lock()
        self._live_fetching = False
        self._ready = asyncio.Event()
        self._known_ids: set[str] = set()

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

    @property
    def live_fetching(self) -> bool:
        return self._live_fetching

    async def wait_until_ready(self, timeout: float = 120.0) -> None:
        await asyncio.wait_for(self._ready.wait(), timeout=timeout)

    def get_category_counts(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for paper in self._papers:
            for cat in paper.categories:
                counts[cat] = counts.get(cat, 0) + 1
        return counts

    def _reindex(self) -> None:
        self._known_ids = {p.short_id for p in self._papers}

    def _oldest_per_category(self, codes: List[str]) -> dict[str, str]:
        """Map category code → oldest published ISO among cached papers."""
        oldest: dict[str, str] = {}
        for paper in self._papers:
            for cat in paper.categories:
                if cat not in codes:
                    continue
                if cat not in oldest or paper.published < oldest[cat]:
                    oldest[cat] = paper.published
        return oldest

    async def fetch_more_live(self, category_codes: List[str]) -> int:
        """Fetch older papers from arXiv for selected categories. Returns count added."""
        if not category_codes:
            return 0

        async with self._live_lock:
            self._live_fetching = True
            try:
                oldest = self._oldest_per_category(category_codes)
                # Categories with no cached papers yet — skip live cursor
                codes_with_data = [c for c in category_codes if c in oldest]
                if not codes_with_data:
                    return 0

                logger.info(
                    "Live fetch: %d categories, batch=%d",
                    len(codes_with_data),
                    LIVE_BATCH,
                )
                new_papers = await self._arxiv.fetch_older_batch(
                    codes_with_data,
                    oldest,
                    batch_per_category=LIVE_BATCH,
                    known_ids=self._known_ids,
                )
                if not new_papers:
                    return 0

                before = len(self._papers)
                self._papers = merge_papers(self._papers, new_papers)
                self._reindex()
                added = len(self._papers) - before
                logger.info("Live fetch added %d papers (total %d)", added, len(self._papers))
                return added
            finally:
                self._live_fetching = False

    async def pre_fetch(self) -> None:
        if self._fetching:
            return
        self._fetching = True
        logger.info("Pre-fetching papers for all configured categories...")
        t0 = time.monotonic()

        try:
            categories = self._categories.load()
            codes = [c["code"] for c in categories]
            self._papers = await self._arxiv.fetch_categories(
                codes, max_per_category=self._max_per_category
            )
            self._reindex()
            self._last_updated = datetime.now(timezone.utc)
            elapsed = time.monotonic() - t0
            logger.info(
                "Cache populated: %d papers across %d categories in %.1fs",
                len(self._papers),
                len(codes),
                elapsed,
            )
        except Exception as e:
            logger.error("Pre-fetch failed: %s", e)
            raise
        finally:
            self._fetching = False
            self._ready.set()

    async def refresh(self) -> dict:
        if self._fetching:
            return {"status": "skipped", "reason": "refresh already in progress"}

        logger.info("Refreshing paper cache...")
        t0 = time.monotonic()
        self._fetching = True

        try:
            old_total = self.total
            categories = self._categories.load()
            codes = [c["code"] for c in categories]
            self._papers = await self._arxiv.fetch_categories(
                codes, max_per_category=self._max_per_category
            )
            self._reindex()
            self._last_updated = datetime.now(timezone.utc)
            elapsed = time.monotonic() - t0
            logger.info(
                "Cache refreshed: %d papers (was %d) in %.1fs",
                len(self._papers),
                old_total,
                elapsed,
            )
            return {
                "status": "ok",
                "total": len(self._papers),
                "previous_total": old_total,
                "elapsed_seconds": round(elapsed, 1),
                "last_updated": self.last_updated,
            }
        except Exception as e:
            logger.error("Cache refresh failed: %s", e)
            return {"status": "error", "reason": str(e)}
        finally:
            self._fetching = False

    def _build_response(
        self,
        filtered: List[Paper],
        page: int,
        page_size: int,
        query: Optional[str],
        *,
        live_added: int = 0,
        exhausted: bool = False,
    ) -> dict:
        result = paginate(filtered, page=page, page_size=page_size)
        if exhausted:
            has_more = False
        elif result["has_more"]:
            has_more = True
        elif not query and filtered is not None:
            # More may arrive via live arXiv fetch on the next page request
            has_more = True
        else:
            has_more = False

        return {
            "papers": [p.to_dict() for p in result["items"]],
            "total": result["total"],
            "page": result["page"],
            "page_size": result["page_size"],
            "has_more": has_more,
            "cache_total": self.total,
            "last_updated": self.last_updated,
            "query": query or "",
            "live_fetching": self._live_fetching,
            "live_added": live_added,
        }

    async def get_papers(
        self,
        categories: Optional[List[str]] = None,
        page: int = 1,
        page_size: int = 20,
        query: Optional[str] = None,
    ) -> dict:
        filtered = filter_papers(self._papers, query=query, categories=categories)
        result = paginate(filtered, page=page, page_size=page_size)
        live_added = 0
        exhausted = False

        # Cache page empty → fetch older papers from arXiv (endless scroll)
        if not query and categories and page > 1 and not result["items"]:
            live_added = await self.fetch_more_live(categories)
            if live_added == 0:
                exhausted = True
            else:
                filtered = filter_papers(self._papers, query=query, categories=categories)

        return self._build_response(
            filtered,
            page,
            page_size,
            query,
            live_added=live_added,
            exhausted=exhausted,
        )

    def find_by_short_id(self, short_id: str) -> Optional[Paper]:
        return next((p for p in self._papers if p.short_id == short_id), None)
