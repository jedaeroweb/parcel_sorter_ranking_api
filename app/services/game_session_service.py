from datetime import timedelta

from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.games import get_game_rule
from app.core.security import generate_token, hash_token, uuid7
from app.core.time import utc_now
from app.models import GameSession
from app.schemas.game_session import GameSessionCreate, GameSessionResponse
from app.services.errors import UnknownGameError


def create_game_session(db: Session, data: GameSessionCreate) -> GameSessionResponse:
    if get_game_rule(data.game_id) is None:
        raise UnknownGameError(f"Unknown game_id: {data.game_id}")

    token = generate_token()
    ttl = settings.SESSION_TTL_SECONDS

    session = GameSession(
        session_id=uuid7(),
        token_hash=hash_token(token),  # 토큰 원문은 저장하지 않음
        game_id=data.game_id,
        platform=data.platform,
        version=data.version,
        expires_at=utc_now() + timedelta(seconds=ttl),
    )
    db.add(session)
    db.commit()

    # 토큰 원문은 이 응답에서 단 한 번만 전달됨
    return GameSessionResponse(session_id=session.session_id, access_token=token, expires_in=ttl)
