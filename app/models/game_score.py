from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, BigInteger, DateTime, ForeignKey, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.core.time import utc_now
from app.models.types import BigIntPK

if TYPE_CHECKING:
    from app.models.game_session import GameSession


class GameScore(Base):
    __tablename__ = "game_scores"
    __table_args__ = (
        # 게임별 랭킹 조회용
        Index("ix_game_scores_game_id_score", "game_id", "score"),
        {"mysql_engine": "InnoDB", "mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    id: Mapped[int] = mapped_column(BigIntPK, primary_key=True, autoincrement=True)
    session_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("game_sessions.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,  # 세션당 점수 1회만 제출 가능
        comment="세션 FK",
    )
    game_id: Mapped[str] = mapped_column(String(50), nullable=False, comment="게임 ID")
    nickname: Mapped[str] = mapped_column(String(30), nullable=False, comment="닉네임")
    score: Mapped[int] = mapped_column(Integer, nullable=False, comment="점수")
    duration_ms: Mapped[int] = mapped_column(Integer, nullable=False, comment="플레이 시간")
    stage: Mapped[int | None] = mapped_column(Integer, nullable=True, comment="도달한 스테이지(라인)")
    stats: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True, comment="게임 통계")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=utc_now, server_default=func.now(), comment="등록 시간"
    )

    session: Mapped[GameSession] = relationship(back_populates="score")
