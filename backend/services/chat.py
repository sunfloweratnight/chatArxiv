"""Paper Q&A — OpenAI when configured, extractive demo otherwise."""

import logging
import os
import re

import httpx

from core.models import Paper

logger = logging.getLogger("chatArxiv.chat")

OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
DEFAULT_MODEL = "gpt-4o-mini"

SYSTEM_PROMPT = (
    "You are a helpful research assistant. Answer questions about the given arXiv "
    "paper based on its title, authors, and abstract. Be concise (2-4 sentences). "
    "If the abstract doesn't contain enough information, say so honestly."
)


def _demo_answer(paper: Paper, question: str) -> str:
    """Extractive fallback when no API key is configured."""
    q = question.lower()
    sentences = re.split(r"(?<=[.!?])\s+", paper.summary.strip())
    keywords = [w for w in re.findall(r"[a-z]{4,}", q) if w not in {
        "what", "does", "this", "paper", "about", "explain", "describe", "tell",
        "they", "their", "with", "from", "that", "have", "been", "were", "which",
    }]

    scored: list[tuple[int, str]] = []
    for sent in sentences:
        lower = sent.lower()
        score = sum(1 for kw in keywords if kw in lower)
        if score > 0:
            scored.append((score, sent))

    if scored:
        scored.sort(key=lambda x: x[0], reverse=True)
        top = " ".join(s for _, s in scored[:2])
        return (
            f"Based on the abstract of \"{paper.title}\":\n\n{top}\n\n"
            "_Demo mode — set OPENAI_API_KEY for full AI answers._"
        )

    preview = paper.summary[:400] + ("..." if len(paper.summary) > 400 else "")
    return (
        f"Here's what the abstract says about \"{paper.title}\":\n\n{preview}\n\n"
        "_Demo mode — set OPENAI_API_KEY for full AI answers._"
    )


async def ask_about_paper(paper: Paper, question: str) -> dict:
    """Answer a question about a paper. Returns answer and source label."""
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return {"answer": _demo_answer(paper, question), "source": "demo"}

    user_content = (
        f"Title: {paper.title}\n"
        f"Authors: {', '.join(paper.authors)}\n"
        f"Categories: {', '.join(paper.categories)}\n"
        f"Abstract: {paper.summary}\n\n"
        f"Question: {question}"
    )

    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                OPENAI_API_URL,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": os.getenv("OPENAI_MODEL", DEFAULT_MODEL),
                    "messages": [
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": user_content},
                    ],
                    "max_tokens": 400,
                    "temperature": 0.3,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            answer = data["choices"][0]["message"]["content"].strip()
            return {"answer": answer, "source": "openai"}
    except Exception as e:
        logger.error("OpenAI chat failed: %s", e)
        return {
            "answer": _demo_answer(paper, question),
            "source": "demo",
        }
