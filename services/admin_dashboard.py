from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from sqlalchemy import func, select

from app.medical_rag.db.models.api_usage import ApiUsage
from app.medical_rag.db.models.documents import Document
from app.medical_rag.db.models.rag_request import RagRequest
from app.medical_rag.db.models.rag_trace import RagTrace
from app.medical_rag.db.session import SessionLocal


def get_ingestion_status() -> list[dict]:
    # Retrieve document names and ingestion statuses.
    with SessionLocal() as session:
        documents = session.scalars(select(Document)).all()

        return [
            {
                "document_name": document.title,
                "status": (
                    "Fully Ingested"
                    if document.status == Document.Status.INGESTED
                    else "Processing"
                    if document.status
                    else "Unknown"
                ),
            }
            for document in documents
        ]


def get_daily_rag_stats() -> dict:
    # Calculate today's date range in Pakistan time.
    now = datetime.now(ZoneInfo("Asia/Karachi"))
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)

    with SessionLocal() as session:
        # Count today's requests and average completed response time.
        total, avg_time, failed = session.execute(
            select(
                func.count(RagRequest.id),
                func.avg(RagRequest.response_time_ms).filter(
                    RagRequest.status == "completed"
                ),
                func.count(RagRequest.id).filter(RagRequest.status == "failed"),
            ).where(
                RagRequest.created_at >= today_start,
                RagRequest.created_at < tomorrow_start,
            )
        ).one()

    return {
        "daily_queries": total,
        "daily_failed_requests": failed,
        "avg_response_time_ms": (
            round(float(avg_time), 2) if avg_time is not None else None
        ),
    }

def get_failed_requests(limit: int = 20) -> list[dict]:
    with SessionLocal() as session:
        requests = session.scalars(
            select(RagRequest)
            .where(RagRequest.status == "failed")
            .order_by(RagRequest.created_at.desc())
            .limit(limit)
        ).all()

        return [
            {
                "request_id": request.id,
                "query": request.query,
                "answer": request.answer,
                "status": request.status,
                "failed_stage": request.failed_stage,
                "error_message": request.error_message,
                "response_time_ms": request.response_time_ms,
                "created_at": request.created_at,
            }
            for request in requests
        ]

    
def get_request_trace(request_id: int) -> list[dict]:
    # Retrieve stages in the order they were recorded.
    with SessionLocal() as session:
        traces = session.scalars(
            select(RagTrace)
            .where(RagTrace.request_id == request_id)
            .order_by(RagTrace.id)
        ).all()

        return [
            {
                "stage": trace.stage,
                "status": trace.status,
                "duration_ms": trace.duration_ms,
            }
            for trace in traces
        ]


def get_daily_api_usage() -> list[dict]:
    # Calculate today's date range in Pakistan time.
    now = datetime.now(ZoneInfo("Asia/Karachi"))
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow_start = today_start + timedelta(days=1)

    with SessionLocal() as session:
        # Count calls and sum available tokens for each provider.
        rows = session.execute(
            select(
                ApiUsage.provider,
                func.count(ApiUsage.id),
                func.sum(ApiUsage.input_tokens),
                func.sum(ApiUsage.output_tokens),
            )
            .where(
                ApiUsage.created_at >= today_start,
                ApiUsage.created_at < tomorrow_start,
                ApiUsage.provider.in_(["groq", "jina", "tavily"]),
            )
            .group_by(ApiUsage.provider)
        ).all()

    return [
        {
            "provider": provider,
            "total_calls": total_calls,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
        }
        for provider, total_calls, input_tokens, output_tokens in rows
    ]


def get_request_history(limit: int = 20) -> list[dict]:
    # Retrieve the latest RAG requests.
    with SessionLocal() as session:
        requests = session.scalars(
            select(RagRequest)
            .order_by(RagRequest.id.desc())
            .limit(limit)
        ).all()

        return [
            {
                "request_id": request.id,
                "query": request.query,
                "answer": request.answer,
                "status": request.status,
                "failed_stage": request.failed_stage,
                "error_message": request.error_message,
                "response_time_ms": request.response_time_ms,
                "created_at": request.created_at,
            }
            for request in requests
        ]

    