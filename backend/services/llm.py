"""Unified LLM client — Groq, Gemini, OpenAI, Ollama, or demo fallback."""

import logging
import os
from typing import Optional

import httpx

logger = logging.getLogger("chatArxiv.llm")

ELI5_SYSTEM = (
    "You explain research papers in very simple language, like talking to a curious "
    "5-year-old. Use short sentences, no jargon. Maximum 2 sentences."
)

CHAT_SYSTEM = (
    "You are a helpful research assistant. Answer questions about the given arXiv "
    "paper based on its title, authors, and abstract. Be concise (2-4 sentences). "
    "If the abstract doesn't contain enough information, say so honestly."
)


async def complete(
    user_prompt: str,
    system_prompt: str = CHAT_SYSTEM,
    max_tokens: int = 300,
) -> tuple[str, str]:
    """Return (text, source) using configured provider."""
    provider = os.getenv("LLM_PROVIDER", "demo").strip().lower()

    if provider == "groq":
        text = await _groq_complete(user_prompt, system_prompt, max_tokens)
        if text:
            return text, "groq"
    elif provider == "gemini":
        text = await _gemini_complete(user_prompt, system_prompt, max_tokens)
        if text:
            return text, "gemini"
    elif provider == "openai":
        text = await _openai_complete(user_prompt, system_prompt, max_tokens)
        if text:
            return text, "openai"
    elif provider == "ollama":
        text = await _ollama_complete(user_prompt, system_prompt, max_tokens)
        if text:
            return text, "ollama"

    return _demo_complete(user_prompt), "demo"


def _demo_complete(user_prompt: str) -> str:
    """Free fallback — first readable chunk of the prompt."""
    for line in user_prompt.splitlines():
        if line.startswith("Abstract:"):
            abstract = line.removeprefix("Abstract:").strip()
            if len(abstract) > 220:
                abstract = abstract[:217] + "..."
            return f"(Demo mode) In simple terms: {abstract}"
    return "(Demo mode) Set LLM_PROVIDER and an API key for AI summaries."


async def _groq_complete(user: str, system: str, max_tokens: int) -> Optional[str]:
    key = os.getenv("GROQ_API_KEY", "").strip()
    if not key:
        return None
    model = os.getenv("LLM_MODEL", "llama-3.1-8b-instant")
    return await _openai_compatible(
        "https://api.groq.com/openai/v1/chat/completions",
        key,
        model,
        system,
        user,
        max_tokens,
    )


async def _openai_complete(user: str, system: str, max_tokens: int) -> Optional[str]:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key:
        return None
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    return await _openai_compatible(
        "https://api.openai.com/v1/chat/completions",
        key,
        model,
        system,
        user,
        max_tokens,
    )


async def _openai_compatible(
    url: str,
    api_key: str,
    model: str,
    system: str,
    user: str,
    max_tokens: int,
) -> Optional[str]:
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                url,
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "max_tokens": max_tokens,
                    "temperature": 0.4,
                },
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as e:
        logger.error("LLM request failed (%s): %s", url, e)
        return None


async def _gemini_complete(user: str, system: str, max_tokens: int) -> Optional[str]:
    key = os.getenv("GEMINI_API_KEY", "").strip()
    if not key:
        return None
    model = os.getenv("LLM_MODEL", "gemini-2.0-flash")
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={key}"
    )
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            resp = await client.post(
                url,
                json={
                    "systemInstruction": {"parts": [{"text": system}]},
                    "contents": [{"parts": [{"text": user}]}],
                    "generationConfig": {"maxOutputTokens": max_tokens, "temperature": 0.4},
                },
            )
            resp.raise_for_status()
            data = resp.json()
            parts = data["candidates"][0]["content"]["parts"]
            return parts[0]["text"].strip()
    except Exception as e:
        logger.error("Gemini request failed: %s", e)
        return None


async def _ollama_complete(user: str, system: str, max_tokens: int) -> Optional[str]:
    base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
    model = os.getenv("LLM_MODEL", "llama3.2")
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{base}/api/chat",
                json={
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    "stream": False,
                    "options": {"num_predict": max_tokens},
                },
            )
            resp.raise_for_status()
            return resp.json()["message"]["content"].strip()
    except Exception as e:
        logger.error("Ollama request failed: %s", e)
        return None
