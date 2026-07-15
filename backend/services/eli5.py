"""ELI5 summaries with in-memory cache."""

import logging
from typing import Optional

from core.models import Paper
from services.llm import ELI5_SYSTEM, complete

logger = logging.getLogger("chatArxiv.eli5")


class Eli5Cache:
    """Generate and cache plain-language paper summaries."""

    def __init__(self) -> None:
        self._cache: dict[str, dict] = {}

    def get(self, short_id: str) -> Optional[dict]:
        return self._cache.get(short_id)

    async def get_or_generate(self, paper: Paper) -> dict:
        cached = self._cache.get(paper.short_id)
        if cached:
            return cached

        prompt = (
            f"Title: {paper.title}\n"
            f"Abstract: {paper.summary}\n\n"
            "Explain what this paper is about in simple words."
        )
        text, source = await complete(prompt, system_prompt=ELI5_SYSTEM, max_tokens=150)
        result = {"short_id": paper.short_id, "eli5": text, "source": source}
        self._cache[paper.short_id] = result
        logger.info("ELI5 generated for %s via %s", paper.short_id, source)
        return result
