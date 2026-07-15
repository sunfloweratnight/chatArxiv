"""Paper Q&A using the shared LLM client."""

from core.models import Paper
from services.llm import complete


async def ask_about_paper(paper: Paper, question: str) -> dict:
    user_content = (
        f"Title: {paper.title}\n"
        f"Authors: {', '.join(paper.authors)}\n"
        f"Categories: {', '.join(paper.categories)}\n"
        f"Abstract: {paper.summary}\n\n"
        f"Question: {question}"
    )
    answer, source = await complete(user_content)
    return {"answer": answer, "source": source}
