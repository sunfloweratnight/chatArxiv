"""ELI5 summary API."""

from typing import TYPE_CHECKING

from fastapi import APIRouter, HTTPException

if TYPE_CHECKING:
    from backend.fetcher import PaperCache
    from backend.services.eli5 import Eli5Cache

router = APIRouter(prefix="/api")


def create_eli5_router(cache: "PaperCache", eli5: "Eli5Cache") -> APIRouter:
    @router.get("/eli5/{short_id}")
    async def get_eli5(short_id: str):
        paper = cache.find_by_short_id(short_id)
        if paper is None:
            raise HTTPException(status_code=404, detail="Paper not found in cache")
        return await eli5.get_or_generate(paper)

    return router
