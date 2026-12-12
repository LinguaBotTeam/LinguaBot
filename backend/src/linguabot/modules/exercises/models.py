from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column

from linguabot.db.base import Base


class Attempt(Base):
    __tablename__ = "practice_attempts"
    __table_args__ = (Index("ix_practice_owner", "user_id", "language", "id"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    language: Mapped[str] = mapped_column(String(2))
    exercise_id: Mapped[int]
    correct: Mapped[bool]
    seconds: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
