"""Paper and category API routes."""

from typing import TYPE_CHECKING

from fastapi import APIRouter, Query

if TYPE_CHECKING:
    from backend.fetcher import PaperCache
    from core.categories import CategoryRepository

router = APIRouter(prefix="/api")


def create_papers_router(
    cache: "PaperCache",
    categories: "CategoryRepository",
) -> APIRouter:
    @router.get("/categories")
    def get_categories():
        cats = categories.load()
        counts = cache.get_category_counts() if cache.is_ready else {}
        enriched = [{**cat, "count": counts.get(cat["code"], 0)} for cat in cats]
        return {"categories": enriched}

    @router.get("/papers")
    async def get_papers(
        cats: str = Query(default="", description="Comma-separated category codes"),
        q: str = Query(default="", description="Search query (title, authors, abstract)"),
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=20, ge=1, le=100),
    ):
        cat_list = [c.strip() for c in cats.split(",") if c.strip()] or None
        search = q.strip() or None
        return await cache.get_papers(
            categories=cat_list,
            page=page,
            page_size=page_size,
            query=search,
        )

    @router.post("/refresh")
    async def refresh_cache():
        return await cache.refresh()

    @router.get("/status")
    def cache_status():
        return {
            "total": cache.total,
            "last_updated": cache.last_updated,
            "ready": cache.is_ready,
            "live_fetching": cache.live_fetching,
            "category_counts": cache.get_category_counts(),
        }

    return router
