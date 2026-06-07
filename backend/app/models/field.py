from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from pgvector.sqlalchemy import Vector
from app.database import Base

class AIField(Base):
    __tablename__ = "ai_fields"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)        # NLP, 컴퓨터비전 등
    description: Mapped[str] = mapped_column(Text)                     # fit_profile 텍스트
    embedding: Mapped[list | None] = mapped_column(Vector(768), nullable=True)  # nomic-embed-text 768차원
