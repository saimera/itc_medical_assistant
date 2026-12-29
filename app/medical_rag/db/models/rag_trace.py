from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.medical_rag.db.base import Base


class RagTrace(Base):
    __tablename__ = "rag_traces"

    id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True,)
    request_id: Mapped[int] = mapped_column(ForeignKey("rag_requests.id", ondelete="CASCADE"),nullable=False,index=True,)
    stage: Mapped[str] = mapped_column(String(50),nullable=False,)
    status: Mapped[str] = mapped_column(String(20),nullable=False,)
    duration_ms: Mapped[int] = mapped_column(Integer,nullable=False,)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )