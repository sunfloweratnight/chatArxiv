"""LRU in-memory PDF cache and arXiv download service."""

import logging
import re
from collections import OrderedDict

import httpx
from fastapi import HTTPException
from fastapi.responses import Response

logger = logging.getLogger("chatArxiv.pdf")

_ARXIV_ID_RE = re.compile(r"^[\d]{4}\.[\d]{4,5}(v\d+)?$")
ARXIV_PDF_URL = "https://arxiv.org/pdf/{arxiv_id}"


class PdfCacheService:
    """Downloads PDFs from arXiv and serves them with bounded LRU caching."""

    def __init__(self, max_size: int = 100):
        self._max_size = max_size
        self._cache: OrderedDict[str, bytes] = OrderedDict()

    def _pdf_response(self, arxiv_id: str, pdf_bytes: bytes) -> Response:
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'inline; filename="{arxiv_id}.pdf"',
                "Cache-Control": "public, max-age=86400",
            },
        )

    async def serve(self, arxiv_id: str) -> Response:
        if not _ARXIV_ID_RE.match(arxiv_id):
            raise HTTPException(status_code=400, detail="Invalid arXiv ID")

        if arxiv_id in self._cache:
            self._cache.move_to_end(arxiv_id)
            return self._pdf_response(arxiv_id, self._cache[arxiv_id])

        url = ARXIV_PDF_URL.format(arxiv_id=arxiv_id)
        logger.info("Downloading PDF: %s", url)

        try:
            async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
                resp = await client.get(url)
                if resp.status_code == 404:
                    raise HTTPException(status_code=404, detail="PDF not found on arXiv")
                resp.raise_for_status()
                pdf_bytes = resp.content
        except httpx.HTTPStatusError as e:
            logger.error("arXiv PDF download failed (%s): %s", e.response.status_code, url)
            raise HTTPException(status_code=502, detail="Failed to fetch PDF from arXiv")
        except httpx.RequestError as e:
            logger.error("arXiv PDF request error: %s", e)
            raise HTTPException(status_code=502, detail="Cannot reach arXiv")

        if len(self._cache) >= self._max_size:
            self._cache.popitem(last=False)

        self._cache[arxiv_id] = pdf_bytes
        logger.info(
            "PDF cached: %s (%.0f KB, total: %d)",
            arxiv_id,
            len(pdf_bytes) / 1024,
            len(self._cache),
        )
        return self._pdf_response(arxiv_id, pdf_bytes)
