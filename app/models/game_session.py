from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CHAR, DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.time import utc_now
from app.models.types import BigIntPK

if TYPE_CHECKING:
    from app.models.game_score import GameScore


class GameSession(Base):
    __tablename__ = "game_sessions"
    __table_args__ = {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"}

    id: Mapped[int] = mapped_column(BigIntPK, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(String(36), unique=True, nullable=False, comment="UUID")
    token_hash: Mapped[str] = mapped_column(CHAR(64), unique=True, nullable=False, comment="토큰 SHA256")
    game_id: Mapped[str] = mapped_column(String(50), nullable=False, comment="게임 ID")
    platform: Mapped[str] = mapped_column(String(20), nullable=False, comment="web/android/ios")
    version: Mapped[str] = mapped_column(String(20), nullable=False, comment="게임 버전")
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="만료 시간")
    used_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, comment="점수 제출 시간")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now, server_default=func.now(), comment="생성 시간"
    )

    score: Mapped[GameScore | None] = relationship(back_populates="session", uselist=False)
