from app.medical_rag.db.models.api_usage import ApiUsage
from app.medical_rag.db.session import SessionLocal


def record_api_usage(
    request_id: int,
    provider: str,
    operation: str,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
) -> None:
    # Save API usage for the related RAG request.
    with SessionLocal.begin() as session:
        usage = ApiUsage(
            request_id=request_id,
            provider=provider,
            operation=operation,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
        )

        session.add(usage)