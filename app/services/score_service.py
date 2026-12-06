from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.games import GameRule, get_game_rule
from app.core.security import hash_token
from app.core.time import utc_now
from app.models import GameScore, GameSession
from app.schemas.score import ScoreCreate, ScoreResponse
from app.services.errors import (
    InvalidTokenError,
    ScoreValidationError,
    SessionAlreadyUsedError,
    UnknownGameError,
)
from app.services.leaderboard_service import get_rank


def _validate_score(data: ScoreCreate, rule: GameRule, elapsed_ms: int) -> None:
    stats = data.stats

    # 4. 점수 허용 범위
    if data.score > rule.max_score:
        raise ScoreValidationError("Score out of range")

    # 5. 플레이 시간
    if not (rule.min_duration_ms <= data.duration_ms <= rule.max_duration_ms):
        raise ScoreValidationError("Invalid play duration")
    # 세션 발급 이후 실제로 흐른 시간보다 길게 플레이할 수는 없음 (네트워크 지연 여유 5초)
    if data.duration_ms > elapsed_ms + 5_000:
        raise ScoreValidationError("Play duration exceeds session lifetime")

    # 스테이지(라인) 범위
    if data.stage is not None and data.stage > rule.max_stage:
        raise ScoreValidationError("Stage out of range")

    # 6. 통계 ↔ 점수 정합성 (total = correct + wrong 은 스키마에서 검사)
    if data.score > stats.correct_packages * rule.max_points_per_package:
        raise ScoreValidationError("Score is inconsistent with stats")
    if stats.total_packages > data.duration_ms / 1000 * rule.max_packages_per_second:
        raise ScoreValidationError("Too many packages for play duration")


def submit_score(db: Session, token: str, data: ScoreCreate) -> ScoreResponse:
    now = utc_now()

    # 1. 토큰 존재 여부
    session = db.scalar(select(GameSession).where(GameSession.token_hash == hash_token(token)))
    if session is None:
        raise InvalidTokenError("Invalid token")

    # 2. 유효기간
    if session.expires_at <= now:
        raise InvalidTokenError("Token expired")

    # 3. 이미 제출한 세션인지
    if session.used_at is not None:
        raise SessionAlreadyUsedError("Score already submitted for this session")

    rule = get_game_rule(session.game_id)
    if rule is None:
        raise UnknownGameError(f"Unknown game_id: {session.game_id}")

    elapsed_ms = int((now - session.created_at).total_seconds() * 1000)
    _validate_score(data, rule, elapsed_ms)

    # 동시 요청 대비: used_at IS NULL 인 경우에만 사용 처리 (조건부 UPDATE 로 원자적 선점)
    claimed = db.execute(
        update(GameSession)
        .where(GameSession.id == session.id, GameSession.used_at.is_(None))
        .values(used_at=now)
    ).rowcount
    if claimed != 1:
        db.rollback()
        raise SessionAlreadyUsedError("Score already submitted for this session")

    score = GameScore(
        session_id=session.id,
        game_id=session.game_id,
        nickname=data.nickname,
        score=data.score,
        duration_ms=data.duration_ms,
        stage=data.stage,
        stats=data.stats.model_dump(),
        created_at=now,
    )
    db.add(score)
    try:
        db.commit()
    except IntegrityError:
        # game_scores.session_id UNIQUE 제약이 최종 방어선
        db.rollback()
        raise SessionAlreadyUsedError("Score already submitted for this session")

    return ScoreResponse(rank=get_rank(db, score), score=score.score)
