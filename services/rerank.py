import os

import httpx
from dotenv import load_dotenv

load_dotenv()

JINA_API_KEY = os.getenv("JINA_API_KEY")
JINA_RERANK_URL = "https://api.jina.ai/v1/rerank"
MODEL = "jina-reranker-v3.5"

def rerank_chunks(
    query: str,
    chunks: list[dict],
    top_n: int = 5,
) -> list[dict]:
    if not chunks:
        return []

    if not JINA_API_KEY:
        raise ValueError("JINA_API_KEY is missing")

    response = httpx.post(
        JINA_RERANK_URL,
        headers={
            "Authorization": f"Bearer {JINA_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "query": query,
            "documents": [chunk["content"] for chunk in chunks],
            "top_n": min(top_n, len(chunks)),
        },
        timeout=30.0,
    )

    response.raise_for_status()
    results = response.json()["results"]

    # Match Jina's ranked results to the original chunks.
    return [
        {
            **chunks[result["index"]],
            "rerank_score": result["relevance_score"],
        }
        for result in results
    ]


