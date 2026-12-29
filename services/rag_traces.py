import logging
from contextlib import contextmanager
from time import perf_counter

from app.medical_rag.db.models.rag_trace import RagTrace
from app.medical_rag.db.session import SessionLocal

logger = logging.getLogger(__name__)


@contextmanager
def trace_stage(request_id: int, stage: str):
    start_time = perf_counter()
    status = "failed"

    try:
        yield
        status = "completed"

    finally:
        duration_ms = int((perf_counter() - start_time) * 1000)

        # Save the stage result without interrupting the RAG response.
        try:
            with SessionLocal.begin() as session:
                session.add(
                    RagTrace(
                        request_id=request_id,
                        stage=stage,
                        status=status,
                        duration_ms=duration_ms,
                    )
                )
        except Exception:
            logger.warning("Could not save RAG trace for request %s", request_id)