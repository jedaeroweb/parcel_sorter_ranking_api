from datetime import datetime

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.models import GameScore
from app.schemas.leaderboard import LeaderboardItem, LeaderboardResponse

# 정렬 기준: 점수 높은 순 → 플레이 시간 짧은 순 → 먼저 등록한 순
RANK_ORDER = (GameScore.score.desc(), GameScore.duration_ms.asc(), GameScore.id.asc())


def _period_filters(start: datetime | None, end: datetime | None) -> list:
    filters = []
    if start is not None:
        filters.append(GameScore.created_at >= start)
    if end is not None:
        filters.append(GameScore.created_at < end)
    return filters


def get_rank(
    db: Session,
    score: GameScore,
    start: datetime | None = None,
    end: datetime | None = None,
) -> int:
    """리더보드 정렬 기준(RANK_ORDER)과 동일한 규칙으로 순위를 계산한다."""
    ahead = or_(
        GameScore.score > score.score,
        and_(GameScore.score == score.score, GameScore.duration_ms < score.duration_ms),
        and_(
            GameScore.score == score.score,
            GameScore.duration_ms == score.duration_ms,
            GameScore.id < score.id,
        ),
    )
    stmt = (
        select(func.count())
        .select_from(GameScore)
        .where(GameScore.game_id == score.game_id, ahead, *_period_filters(start, end))
    )
    return db.scalar(stmt) + 1


def get_leaderboard(
    db: Session,
    game_id: str,
    limit: int,
    start: datetime | None = None,
    end: datetime | None = None,
) -> LeaderboardResponse:
    stmt = (
        select(GameScore.nickname, GameScore.score, GameScore.duration_ms)
        .where(GameScore.game_id == game_id, *_period_filters(start, end))
        .order_by(*RANK_ORDER)
        .limit(limit)
    )
    rows = db.execute(stmt).all()
    items = [
        LeaderboardItem(rank=i, nickname=r.nickname, score=r.score, duration_ms=r.duration_ms)
        for i, r in enumerate(rows, start=1)
    ]
    return LeaderboardResponse(game_id=game_id, total=len(items), items=items)
