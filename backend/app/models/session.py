import uuid
from datetime import datetime
from sqlalchemy import String, Text, JSON, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class SurveySession(Base):
    __tablename__ = "survey_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    session_token: Mapped[str] = mapped_column(String(36), unique=True, index=True, default=lambda: str(uuid.uuid4()))

    # 설문 결과
    character_id: Mapped[str] = mapped_column(String(10))           # c1~c8
    answers: Mapped[dict] = mapped_column(JSON)                     # {q1:3, q2:5, ...}
    scores: Mapped[dict] = mapped_column(JSON)                      # {depth:8.2, solo:7.6, theory:8.9, explore:3.1}

    # AI 생성 콘텐츠 (CLOVA)
    clova_empathy: Mapped[str | None] = mapped_column(Text, nullable=True)
    clova_growth: Mapped[str | None] = mapped_column(Text, nullable=True)
    clova_report: Mapped[str | None] = mapped_column(Text, nullable=True)

    # pgvector RAG 결과
    top3_fields: Mapped[list | None] = mapped_column(JSON, nullable=True)  # [{name, match, why}]

    # 상태
    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending | done | error

    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
