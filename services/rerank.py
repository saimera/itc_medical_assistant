import os

import httpx
from dotenv import load_dotenv
from services.api_usage import record_api_usage

load_dotenv()

JINA_API_KEY = os.getenv("JINA_API_KEY")
JINA_RERANK_URL = "https://api.jina.ai/v1/rerank"
MODEL = "jina-reranker-v3.5"

def rerank_chunks(
    query: str,
    chunks: list[dict],
    top_n: int = 5,
    request_id: int | None = None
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

    data = response.json()

    # Record Jina's input token usage.
    if request_id is not None:
        usage = data.get("usage") or {}

        record_api_usage(
            request_id=request_id,
            provider="jina",
            operation="reranking",
            input_tokens=usage.get("total_tokens"),
            output_tokens=None,
        )
        
    results = response.json()["results"]

    # Match Jina's ranked results to the original chunks.
    return [
        {
            **chunks[result["index"]],
            "rerank_score": result["relevance_score"],
        }
        for result in results
    ]


