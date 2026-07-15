"""FastAPI backend for the chatArxiv React frontend.

On startup, pre-fetches 200 papers per configured category from arXiv
and caches them in memory. All /api/papers reads are instant from cache.
A background task refreshes the cache every 3 hours.

Includes a PDF proxy that downloads PDFs from arXiv and serves them
locally, bypassing browser cross-origin restrictions on iframes.
Downloaded PDFs are cached in memory for the lifetime of the process.
"""

import asyncio
import logging
import re
from collections import OrderedDict
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from fetcher import PaperFetcher, PaperCache

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("chatArxiv")

# ── Cache setup ──────────────────────────────────────────────────────────

fetcher = PaperFetcher()
cache = PaperCache(fetcher, max_per_category=200)

# Background refresh interval (seconds)
REFRESH_INTERVAL = 3 * 60 * 60  # 3 hours


async def background_refresh():
    """Periodically refresh the paper cache."""
    while True:
        await asyncio.sleep(REFRESH_INTERVAL)
        logger.info("Background cache refresh triggered")
        result = await cache.refresh()
        logger.info(f"Background refresh result: {result.get('status')}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup: pre-fetch cache. Shutdown: nothing to clean up."""
    logger.info("Starting pre-fetch on startup...")
    await cache.pre_fetch()

    # Start background refresh task
    bg_task = asyncio.create_task(background_refresh())

    yield

    bg_task.cancel()
    try:
        await bg_task
    except asyncio.CancelledError:
        pass


# ── FastAPI app ──────────────────────────────────────────────────────────

app = FastAPI(title="chatArxiv API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/categories")
def get_categories():
    """Return the list of configured arXiv categories."""
    return {"categories": fetcher.load_categories()}


@app.get("/api/papers")
async def get_papers(
    cats: str = Query(default="", description="Comma-separated category codes"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
):
    """Return a paginated, deduplicated, date-sorted feed of papers from cache.

    The cache is pre-populated on startup with 200 papers per configured
    category, and refreshed every 3 hours in the background.
    """
    cat_list = [c.strip() for c in cats.split(",") if c.strip()] or None

    return cache.get_papers(
        categories=cat_list,
        page=page,
        page_size=page_size,
    )


@app.post("/api/refresh")
async def refresh_cache():
    """Manually trigger a cache refresh from arXiv.

    Returns status info including total papers and elapsed time.
    """
    result = await cache.refresh()
    return result


@app.get("/api/status")
def cache_status():
    """Return cache metadata: total papers, last updated timestamp."""
    return {
        "total": cache.total,
        "last_updated": cache.last_updated,
        "ready": cache.is_ready,
    }


# ── PDF proxy ────────────────────────────────────────────────────────────

_ARXIV_ID_RE = re.compile(r"^[\d]{4}\.[\d]{4,5}(v\d+)?$")
ARXIV_PDF_URL = "https://arxiv.org/pdf/{arxiv_id}"

# Bounded PDF cache using OrderedDict (max 100 PDFs in memory)
PDF_CACHE_MAX_SIZE = 100
_pdf_cache: OrderedDict[str, bytes] = OrderedDict()


@app.get("/api/pdf/{arxiv_id}")
async def serve_pdf(arxiv_id: str):
    """Proxy a PDF from arXiv, cached in memory (bounded LRU).

    Browsers block cross-origin iframes to arxiv.org. This endpoint downloads
    the PDF server-side and serves it same-origin so inline preview works.
    PDFs are cached with an LRU eviction policy (max 100 PDFs).
    """
    if not _ARXIV_ID_RE.match(arxiv_id):
        raise HTTPException(status_code=400, detail="Invalid arXiv ID")

    # Serve from memory cache (hit -> move to end = most recently used)
    if arxiv_id in _pdf_cache:
        _pdf_cache.move_to_end(arxiv_id)
        return Response(
            content=_pdf_cache[arxiv_id],
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'inline; filename="{arxiv_id}.pdf"',
                "Cache-Control": "public, max-age=86400",
            },
        )

    # Download from arXiv
    url = ARXIV_PDF_URL.format(arxiv_id=arxiv_id)
    logger.info(f"Downloading PDF: {url}")

    try:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            resp = await client.get(url)
            if resp.status_code == 404:
                raise HTTPException(status_code=404, detail="PDF not found on arXiv")
            resp.raise_for_status()
            pdf_bytes = resp.content
    except httpx.HTTPStatusError as e:
        logger.error(f"arXiv PDF download failed ({e.response.status_code}): {url}")
        raise HTTPException(status_code=502, detail="Failed to fetch PDF from arXiv")
    except httpx.RequestError as e:
        logger.error(f"arXiv PDF request error: {e}")
        raise HTTPException(status_code=502, detail="Cannot reach arXiv")

    # Evict oldest entries if at capacity
    if len(_pdf_cache) >= PDF_CACHE_MAX_SIZE:
        _pdf_cache.popitem(last=False)

    # Store in memory (new entry -> end = most recently used)
    _pdf_cache[arxiv_id] = pdf_bytes
    logger.info(
        f"PDF cached in memory: {arxiv_id} "
        f"({len(pdf_bytes) / 1024:.0f} KB, "
        f"total cached: {len(_pdf_cache)})"
    )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{arxiv_id}.pdf"',
            "Cache-Control": "public, max-age=86400",
        },
    )
