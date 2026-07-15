"""Backend paper cache — pre-fetch and serve papers from memory."""

import asyncio
import logging
import time
from datetime import datetime, timezone
from typing import List, Optional

from core.categories import CategoryRepository
from core.fetcher import ArxivFetcher
from core.models import Paper
from core.pagination import paginate
from core.search import filter_papers

logger = logging.getLogger("chatArxiv.fetcher")


class PaperCache:
    """Pre-fetched paper cache with background refresh support."""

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

    async def wait_until_ready(self, timeout: float = 60.0) -> None:
        await asyncio.wait_for(self._ready.wait(), timeout=timeout)

    def get_category_counts(self) -> dict[str, int]:
        """Count papers per arXiv category code (Information Expert)."""
        counts: dict[str, int] = {}
        for paper in self._papers:
            for cat in paper.categories:
                counts[cat] = counts.get(cat, 0) + 1
        return counts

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

    def get_papers(
        self,
        categories: Optional[List[str]] = None,
        page: int = 1,
        page_size: int = 20,
        query: Optional[str] = None,
    ) -> dict:
        filtered = filter_papers(self._papers, query=query, categories=categories)
        result = paginate(filtered, page=page, page_size=page_size)
        return {
            "papers": [p.to_dict() for p in result["items"]],
            "total": result["total"],
            "page": result["page"],
            "page_size": result["page_size"],
            "has_more": result["has_more"],
            "cache_total": self.total,
            "last_updated": self.last_updated,
            "query": query or "",
        }

    def find_by_short_id(self, short_id: str) -> Optional[Paper]:
        return next((p for p in self._papers if p.short_id == short_id), None)
