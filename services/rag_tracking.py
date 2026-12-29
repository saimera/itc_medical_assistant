from app.medical_rag.db.models.rag_request import RagRequest
from app.medical_rag.db.session import SessionLocal


def start_rag_request() -> int:
    # Create a record when a request starts.
    with SessionLocal.begin() as session:
        request = RagRequest(status="processing")
        session.add(request)
        session.flush()

        return request.id


def complete_rag_request(
    request_id: int,
    answer_source: str,
    response_time_ms: int,
) -> None:
    # Save the successful request details.
    with SessionLocal.begin() as session:
        request = session.get(RagRequest, request_id)

        if request is None:
            raise ValueError("RAG request not found")

        request.status = "completed"
        request.answer_source = answer_source
        request.response_time_ms = response_time_ms


def fail_rag_request(
    request_id: int,
    failed_stage: str,
    response_time_ms: int,
) -> None:
    # Save the stage where the request failed.
    with SessionLocal.begin() as session:
        request = session.get(RagRequest, request_id)

        if request is None:
            raise ValueError("RAG request not found")

        request.status = "failed"
        request.failed_stage = failed_stage
        request.response_time_ms = response_time_ms