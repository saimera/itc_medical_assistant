import os
from time import perf_counter

from app.medical_rag.core.input_guardrails import (
    check_input,
    get_guardrail_response,
)
from fastapi import APIRouter
from pydantic import BaseModel

from app.medical_rag.core.output_guardrails import (
    check_output,
    get_output_guardrail_response,
)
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
    # Start request tracking.
    start_time = perf_counter()
    request_id = start_rag_request(query=request.question)
    stage = "input_guardrails"

    try:
        # Classify the user question before retrieval.
        with trace_stage(request_id, stage):
            result = check_input(
                request.question,
                request_id=request_id,
            )

        # Return a direct response for greetings or restricted questions.
        guardrail_response = get_guardrail_response(result)

        if guardrail_response is not None:
            elapsed_ms = int((perf_counter() - start_time) * 1000)

            complete_rag_request(
                request_id,
                "guardrail",
                elapsed_ms,
                answer=guardrail_response,
            )

            return {
                "answer": guardrail_response,
                "sources": [],
            }

        # Extract metadata for allowed questions.
        stage = "metadata_extraction"

        with trace_stage(request_id, stage):
            metadata = extract_query_metadata(
                request.question,
                request_id=request_id,
            )

        # Retrieve semantic results from Pinecone.
        stage = "semantic_search"

        with trace_stage(request_id, stage):
            semantic = retrieve_chunks(
                request.question,
                top_k=10,
                metadata=metadata,
            )

        # Retrieve keyword results using BM25.
        stage = "bm25_search"

        with trace_stage(request_id, stage):
            keywords = retrieve_bm25_chunks(
                request.question,
                top_k=10,
            )

        # Combine semantic and keyword results.
        stage = "rrf_fusion"

        with trace_stage(request_id, stage):
            combined = merge_with_rrf(
                semantic,
                keywords,
                top_k=10,
            )

        # Rerank the combined results using Jina.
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

        # Keep chunks above the relevance threshold.
        relevant = [
            chunk
            for chunk in ranked
            if chunk["rerank_score"] >= MIN_JINA_SCORE
        ]

        if relevant:
            # Generate an answer using retrieved documents.
            stage = "answer_generation"

            with trace_stage(request_id, stage):
                answer = generate_answer(
                    request.question,
                    relevant,
                    request_id=request_id,
                )

            source_items = relevant
            answer_source = "rag"

        elif WEB_SEARCH_ENABLED:
            # Search the web when retrieved content is insufficient.
            stage = "web_search"

            with trace_stage(request_id, stage):
                web_results = search_web(
                    request.question,
                    request_id=request_id,
                )

            # Format web results for answer generation.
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
                    answer = generate_answer(
                        request.question,
                        source_items,
                        request_id=request_id,
                    )

                answer_source = "web_search"

            else:
                answer = (
                    "I don't know. I didn't find any relevant information."
                )
                answer_source = "no_answer"

        else:
            answer = (
                "I don't know. I didn't find any relevant information."
            )
            source_items = []
            answer_source = "no_answer"

        # New: Validate generated answers against their source context.
        if answer_source in {"rag", "web_search"}:
            stage = "output_guardrails"

            contexts = [
                item["content"]
                for item in source_items
            ]

            with trace_stage(request_id, stage):
                output_result = check_output(
                    question=request.question,
                    answer=answer,
                    contexts=contexts,
                    request_id=request_id,
                )

            # New: Replace rejected answers with a safe fallback.
            fallback = get_output_guardrail_response(output_result)

            if fallback is not None:
                answer = fallback
                source_items = []
                answer_source = "guardrail"

        # Collect unique source links.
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

        fail_rag_request(
            request_id,
            stage,
            elapsed_ms,
            error_message=error_message,
        )

        raise

    # Save the completed request and final answer.
    elapsed_ms = int((perf_counter() - start_time) * 1000)

    complete_rag_request(
        request_id,
        answer_source,
        elapsed_ms,
        answer=answer,
    )

    return {
        "answer": answer,
        "sources": list(sources_by_url.values()),
    }