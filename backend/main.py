"""FastAPI backend for the chatArxiv React frontend."""

import asyncio
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.categories import CategoryRepository
from fetcher import PaperCache
from routes.papers import create_papers_router
from routes.pdf import create_pdf_router
from routes.chat import create_chat_router
from routes.eli5 import create_eli5_router
from services.pdf_cache import PdfCacheService
from services.eli5 import Eli5Cache

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("chatArxiv")

REFRESH_INTERVAL = 3 * 60 * 60  # 3 hours
CACHE_MAX = int(os.getenv("CACHE_MAX_PER_CATEGORY", "100"))

categories = CategoryRepository()
cache = PaperCache(categories=categories, max_per_category=CACHE_MAX)
pdf_service = PdfCacheService(max_size=100)
eli5_cache = Eli5Cache()


async def background_refresh() -> None:
    while True:
        await asyncio.sleep(REFRESH_INTERVAL)
        logger.info("Background cache refresh triggered")
        result = await cache.refresh()
        logger.info("Background refresh result: %s", result.get("status"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting pre-fetch on startup...")
    await cache.pre_fetch()

    bg_task = asyncio.create_task(background_refresh())
    yield

    bg_task.cancel()
    try:
        await bg_task
    except asyncio.CancelledError:
        pass


app = FastAPI(title="chatArxiv API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(create_papers_router(cache, categories))
app.include_router(create_pdf_router(pdf_service))
app.include_router(create_chat_router(cache))
app.include_router(create_eli5_router(cache, eli5_cache))
