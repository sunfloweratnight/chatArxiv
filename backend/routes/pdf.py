"""PDF proxy API route."""

from typing import TYPE_CHECKING

from fastapi import APIRouter

if TYPE_CHECKING:
    from backend.services.pdf_cache import PdfCacheService

router = APIRouter(prefix="/api")


def create_pdf_router(pdf_service: "PdfCacheService") -> APIRouter:
    @router.get("/pdf/{arxiv_id}")
    async def serve_pdf(arxiv_id: str):
        return await pdf_service.serve(arxiv_id)

    return router
