import os

from fastapi import APIRouter
from pydantic import BaseModel

from services.llm import generate_answer
from services.query_service import retrieve_chunks
from services.web_search import search_web
from services.query_extract_metadata import extract_query_metadata
from services.rerank import rerank_chunks

router = APIRouter()

WEB_SEARCH_ENABLED = os.getenv("WEB_SEARCH_ENABLED", "false").lower() == "true"

MIN_RELEVANCE_SCORE = 0.34


class ChatRequest(BaseModel):
    question: str


@router.post("/chat")
def chat(request: ChatRequest):

    # Extract metadata from the user's question.
    metadata = extract_query_metadata(request.question)

    # Retrieve chunks using the extracted metadata.
    chunks = retrieve_chunks(request.question, metadata=metadata)

    # Keep chunks that meet the relevance threshold.
    relevant_chunks = [
        chunk for chunk in chunks
        if chunk["score"] >= MIN_RELEVANCE_SCORE
    ]

    if relevant_chunks:
        # Use Jina to select the 5 most relevant chunks.
        ranked_chunks = rerank_chunks(
            request.question,
            relevant_chunks,
            top_n=5,
        )

        answer = generate_answer(request.question, ranked_chunks)
        source_items = ranked_chunks

    elif WEB_SEARCH_ENABLED:
        # Search the web only when enabled and no relevant chunks are found.
        web_results = search_web(request.question)

        # Format web results for answer generation.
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