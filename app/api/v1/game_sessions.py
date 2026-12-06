from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import limit_session_issue
from app.schemas.game_session import GameSessionCreate, GameSessionResponse
from app.services.game_session_service import create_game_session

router = APIRouter(prefix="/game-sessions", tags=["game-sessions"])


@router.post(
    "",
    response_model=GameSessionResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_session_issue)],
)
def issue_game_session(data: GameSessionCreate, db: Session = Depends(get_db)):
    return create_game_session(db, data)
