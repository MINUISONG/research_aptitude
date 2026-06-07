from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Question(Base):
    __tablename__ = "questions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    axis: Mapped[str] = mapped_column(String(20))        # depth/solo/theory/explore
    phase: Mapped[str] = mapped_column(String(10))       # gateway/detail
    seq: Mapped[int] = mapped_column(Integer)            # 표시 순서
    text: Mapped[str] = mapped_column(Text)
    option_a: Mapped[str] = mapped_column(Text)
    tag_a: Mapped[str] = mapped_column(String(50))
    option_b: Mapped[str] = mapped_column(Text)
    tag_b: Mapped[str] = mapped_column(String(50))
    option_c: Mapped[str | None] = mapped_column(Text, nullable=True)    # gateway 전용
    tag_c: Mapped[str | None] = mapped_column(String(50), nullable=True) # gateway 전용
