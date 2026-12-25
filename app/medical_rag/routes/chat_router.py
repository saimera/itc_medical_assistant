import os

from fastapi import APIRouter
from pydantic import BaseModel

from app.medical_rag.core.rrf import merge_with_rrf
from services.keywords_search import retrieve_bm25_chunks
from services.llm import generate_answer
from services.query_extract_metadata import extract_query_metadata
from services.query_service import retrieve_chunks
from services.rerank import rerank_chunks
from services.web_search import search_web

router = APIRouter()

WEB_SEARCH_ENABLED = os.getenv("WEB_SEARCH_ENABLED", "false").lower() == "true"

# Temporary threshold for testing Jina relevance scores.
MIN_JINA_SCORE = 0.40


class ChatRequest(BaseModel):
    question: str


@router.post("/chat")
def chat(request: ChatRequest):

    # Extract metadata from the user's question.
    metadata = extract_query_metadata(request.question)

    # Retrieve semantic matches from Pinecone.
    semantic_chunks = retrieve_chunks(
        request.question,
        top_k=10,
        metadata=metadata,
    )

    # Retrieve keyword matches using BM25.
    keyword_chunks = retrieve_bm25_chunks(
        request.question,
        top_k=10,
        metadata=metadata,
    )

    # Combine both rankings using RRF.
    combined_chunks = merge_with_rrf(
        semantic_chunks,
        keyword_chunks,
        top_k=10,
    )

    # Rerank the combined chunks using Jina.
    ranked_chunks = (
        rerank_chunks(request.question, combined_chunks, top_n=5)
        if combined_chunks
        else []
    )

    # Get the highest Jina score.
    best_score = ranked_chunks[0]["rerank_score"] if ranked_chunks else None

    if best_score is not None and best_score >= MIN_JINA_SCORE:
        # Use retrieved chunks when the score meets the threshold.
        answer = generate_answer(request.question, ranked_chunks)
        source_items = ranked_chunks

    elif WEB_SEARCH_ENABLED:
        # Search the web when the Jina score is too low or no chunks exist.
        web_results = search_web(request.question)

        web_chunks = [
            {
                "content": result["content"],
                "source_url": result["url"],
                "source_title": result["title"],
            }
            for result in web_results
        ]

        answer = generate_answer(request.question, web_chunks)
        source_items = web_chunks

    else:
        answer = "I don't know. I didn't find any relevant information."
        source_items = []

    # Collect one source entry per URL.
    sources_by_url = {}

    for item in source_items:
        url = item["source_url"]
        sources_by_url[url] = {
            "title": item["source_title"],
            "url": url,
        }

    return {
        "answer": answer,
        "sources": list(sources_by_url.values()),
    }