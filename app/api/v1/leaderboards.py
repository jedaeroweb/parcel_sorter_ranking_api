from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.time import today_range_utc
from app.schemas.leaderboard import LeaderboardResponse
from app.services.leaderboard_service import get_leaderboard

router = APIRouter(prefix="/leaderboards", tags=["leaderboards"])


@router.get("/{game_id}", response_model=LeaderboardResponse)
def leaderboard(
    game_id: str,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return get_leaderboard(db, game_id, limit)


@router.get("/{game_id}/daily", response_model=LeaderboardResponse)
def daily_leaderboard(
    game_id: str,
    limit: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    start, end = today_range_utc()
    return get_leaderboard(db, game_id, limit, start=start, end=end)
