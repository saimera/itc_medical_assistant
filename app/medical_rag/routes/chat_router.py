import os
from time import perf_counter

from fastapi import APIRouter
from pydantic import BaseModel

from app.medical_rag.core.rrf import merge_with_rrf
from services.keywords_search import retrieve_bm25_chunks
from services.llm import generate_answer
from services.query_extract_metadata import extract_query_metadata
from services.query_service import retrieve_chunks
from services.rag_traces import trace_stage
from services.rag_tracking import (
    complete_rag_request,
    fail_rag_request,
    start_rag_request,
)
from services.rerank import rerank_chunks
from services.web_search import search_web

router = APIRouter()

WEB_SEARCH_ENABLED = os.getenv("WEB_SEARCH_ENABLED", "false").lower() == "true"

MIN_JINA_SCORE = 0.40


class ChatRequest(BaseModel):
    question: str


@router.post("/chat")
def chat(request: ChatRequest):
    # Start tracking the request and its response time.
    start_time = perf_counter()
    request_id = start_rag_request(query=request.question)
    stage = "metadata_extraction"

    try:
        # Record metadata extraction time and status.
        with trace_stage(request_id, stage):
            metadata = extract_query_metadata(request.question,  request_id=request_id)

        # Record semantic search time and status.
        stage = "semantic_search"
        with trace_stage(request_id, stage):
            semantic = retrieve_chunks(
                request.question,
                top_k=10,
                metadata=metadata,
            )

        # Record BM25 search time and status.
        stage = "bm25_search"
        with trace_stage(request_id, stage):
            keywords = retrieve_bm25_chunks(
                request.question,
                top_k=10,
            )

        # Record RRF fusion time and status.
        stage = "rrf_fusion"
        with trace_stage(request_id, stage):
            combined = merge_with_rrf(
                semantic,
                keywords,
                top_k=10,
            )

        # Record reranking when chunks are available.
        stage = "reranking"
        ranked = []

        if combined:
            with trace_stage(request_id, stage):
                ranked = rerank_chunks(
                    request.question,
                    combined,
                    top_n=5,
                     request_id=request_id,
                )

        relevant = [
            chunk for chunk in ranked
            if chunk["rerank_score"] >= MIN_JINA_SCORE
        ]

        if relevant:
            stage = "answer_generation"

            with trace_stage(request_id, stage):
                # Pass request ID to record Groq token usage.
                answer = generate_answer(
                    request.question,
                    relevant,
                    request_id=request_id,
                )

            source_items = relevant
            answer_source = "rag"

        elif WEB_SEARCH_ENABLED:
            # Record web search when fallback is needed.
            stage = "web_search"

            with trace_stage(request_id, stage):
                web_results = search_web(request.question, request_id=request_id)

            source_items = [
                {
                    "content": result["content"],
                    "source_url": result["url"],
                    "source_title": result["title"],
                }
                for result in web_results
            ]

            if source_items:
                stage = "answer_generation"

                with trace_stage(request_id, stage):
                    # Record Groq usage for web-based answers too.
                    answer = generate_answer(
                        request.question,
                        source_items,
                        request_id=request_id,
                    )

                answer_source = "web_search"

            else:
                answer = "I don't know. I didn't find any relevant information."
                answer_source = "no_answer"

        else:
            answer = "I don't know. I didn't find any relevant information."
            source_items = []
            answer_source = "no_answer"

        # Collect one source entry per URL.
        stage = "source_formatting"
        sources_by_url = {}

        for item in source_items:
            url = item["source_url"]
            sources_by_url[url] = {
                "title": item["source_title"],
                "url": url,
            }

    except Exception as exc:
        elapsed_ms = int((perf_counter() - start_time) * 1000)
        
        # Save the failure stage and error type.
        error_message = f"{stage} failed ({type(exc).__name__})."
        
        fail_rag_request(request_id,stage,elapsed_ms,error_message=error_message,)
        raise

    # Save successful request details.
    elapsed_ms = int((perf_counter() - start_time) * 1000)
    complete_rag_request(request_id, answer_source, elapsed_ms, answer=answer)

    return {
        "answer": answer,
        "sources": list(sources_by_url.values()),
    }