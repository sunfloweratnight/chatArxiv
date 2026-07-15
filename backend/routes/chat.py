"""Paper Q&A chat API."""

from typing import TYPE_CHECKING

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from services.chat import ask_about_paper

if TYPE_CHECKING:
    from backend.fetcher import PaperCache

router = APIRouter(prefix="/api")


class ChatRequest(BaseModel):
    short_id: str = Field(..., description="arXiv short ID, e.g. 2505.01234")
    question: str = Field(..., min_length=1, max_length=500)


class ChatResponse(BaseModel):
    answer: str
    source: str


def create_chat_router(cache: "PaperCache") -> APIRouter:
    @router.post("/chat", response_model=ChatResponse)
    async def chat_about_paper(body: ChatRequest):
        paper = cache.find_by_short_id(body.short_id)
        if paper is None:
            raise HTTPException(status_code=404, detail="Paper not found in cache")

        return await ask_about_paper(paper, body.question.strip())

    return router
