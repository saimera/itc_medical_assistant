from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.medical_rag.db.base import Base


class RagRequest(Base):
    __tablename__ = "rag_requests"

    id: Mapped[int] = mapped_column(Integer,primary_key=True,autoincrement=True,)
    query: Mapped[str | None] = mapped_column(Text, nullable=True)
    answer: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(20),default="processing",nullable=False,)
    answer_source: Mapped[str | None] = mapped_column(String(30),nullable=True,)
    response_time_ms: Mapped[int | None] = mapped_column(Integer,nullable=True,)
    failed_stage: Mapped[str | None] = mapped_column(String(50),nullable=True,)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )