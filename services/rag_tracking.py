from app.medical_rag.db.models.rag_request import RagRequest
from app.medical_rag.db.session import SessionLocal


def start_rag_request(query: str | None = None) -> int:
    # Save the original user question.
    with SessionLocal.begin() as session:
        request = RagRequest(
            query=query,
            status="processing",
        )
        session.add(request)
        session.flush()

        return request.id


def complete_rag_request(
    request_id: int,
    answer_source: str,
    response_time_ms: int,
    answer: str | None = None,
) -> None:
    # Save the generated answer and request details.
    with SessionLocal.begin() as session:
        request = session.get(RagRequest, request_id)

        if request is None:
            raise ValueError("RAG request not found")

        request.status = "completed"
        request.answer = answer
        request.answer_source = answer_source
        request.response_time_ms = response_time_ms


def fail_rag_request(
    request_id: int,
    failed_stage: str,
    response_time_ms: int,
    error_message: str | None = None,
) -> None:
    # Save the failure stage and a safe error description.
    with SessionLocal.begin() as session:
        request = session.get(RagRequest, request_id)

        if request is None:
            raise ValueError("RAG request not found")

        request.status = "failed"
        request.failed_stage = failed_stage
        request.error_message = error_message
        request.response_time_ms = response_time_ms