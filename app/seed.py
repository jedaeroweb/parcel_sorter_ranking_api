"""
개발용 seed 데이터.

    python -m app.seed              # 기존 데이터 모두 지우고 새로 넣기 (기본)
    python -m app.seed --count 200  # 점수 200건
    python -m app.seed --clear      # 데이터만 지우기
    python -m app.seed --reset      # 테이블 DROP 후 재생성 + seed (모델 컬럼이 바뀌었을 때)

production 환경(APP_ENV=production)에서는 실행되지 않는다.
"""

import argparse
import random
import sys
from datetime import timedelta

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import Base, SessionLocal, engine, init_db
from app.core.games import GAME_RULES
from app.core.security import hash_token, uuid7
from app.core.time import today_range_utc, utc_now
from app.models import GameScore, GameSession

GAME_ID = "parcel-sorter"
PLATFORMS = ["web", "web", "web", "android", "ios"]
VERSIONS = ["1.0.0", "1.0.1", "1.1.0"]
NICKNAMES = [
    "택배왕", "분류의신", "상하차마스터", "빠른손", "박스장인", "물류요정",
    "새벽배송", "로켓분류", "허브지기", "송장수집가", "택배기사김씨", "분류알바",
    "SorterPro", "BoxHunter", "ParcelNinja", "QuickHands", "LogiKing", "dev_tester",
]

# 점수 제출 테스트용으로 남겨두는 미사용 세션 토큰 (개발 전용, 고정값)
DEV_TOKENS = [f"dev-token-{i}" for i in range(1, 4)]
DEV_TOKEN_TTL = timedelta(days=7)


# 스테이지(라인)별 제한 시간(초). 게임의 stages 설정과 맞출 것
STAGE_SECONDS = [120, 140, 160, 180, 200, 220]


def _random_play(rng: random.Random) -> dict:
    """GAME_RULES 검증을 통과하는 그럴듯한 플레이 결과를 만든다.

    도달한 라인이 높을수록 플레이 시간이 길고 처리한 택배/점수도 많아지도록 생성한다.
    """
    rule = GAME_RULES[GAME_ID]
    stage = rng.randint(1, rule.max_stage)

    # 해당 라인에 도달해 그 라인 안에서 끝난 플레이 시간
    start_sec = sum(STAGE_SECONDS[: stage - 1])
    end_sec = start_sec + STAGE_SECONDS[stage - 1]
    duration_ms = rng.randint(max(start_sec, 30) * 1000, end_sec * 1000)

    max_total = int(duration_ms / 1000 * rule.max_packages_per_second)
    pace = rng.uniform(0.25, 0.6)  # 초당 처리 택배 수
    total = max(10, min(max_total, int(duration_ms / 1000 * pace)))
    wrong = rng.randint(0, max(1, total // 8))
    correct = total - wrong
    score = max(0, correct * rng.randint(80, 200) - wrong * 50)
    return {
        "score": score,
        "duration_ms": duration_ms,
        "stage": stage,
        "stats": {"total_packages": total, "correct_packages": correct, "wrong_packages": wrong},
    }


def clear(db: Session) -> None:
    db.execute(delete(GameScore))
    db.execute(delete(GameSession))
    db.commit()


def seed(db: Session, count: int, rng: random.Random) -> None:
    now = utc_now()
    today_start, _ = today_range_utc()
    today_minutes = max(1, int((now - today_start).total_seconds() // 60))

    for i in range(count):
        # 약 1/3 은 오늘, 나머지는 지난 14일 사이 → 전체/오늘 랭킹이 다르게 보이도록
        if i % 3 == 0:
            submitted_at = now - timedelta(minutes=rng.randint(0, today_minutes - 1))
        else:
            submitted_at = today_start - timedelta(minutes=rng.randint(1, 14 * 24 * 60))

        play = _random_play(rng)
        created_at = submitted_at - timedelta(milliseconds=play["duration_ms"] + rng.randint(1_000, 20_000))

        session = GameSession(
            session_id=uuid7(),
            token_hash=hash_token(f"seed-{uuid7()}"),  # 원문은 버림 (이미 사용된 세션)
            game_id=GAME_ID,
            platform=rng.choice(PLATFORMS),
            version=rng.choice(VERSIONS),
            created_at=created_at,
            expires_at=created_at + timedelta(seconds=settings.SESSION_TTL_SECONDS),
            used_at=submitted_at,
        )
        session.score = GameScore(
            game_id=GAME_ID,
            nickname=rng.choice(NICKNAMES),
            created_at=submitted_at,
            **play,
        )
        db.add(session)

    # 점수 제출을 바로 테스트할 수 있는 미사용 세션
    # created_at 을 과거로 둬서 "플레이 시간 > 세션 경과 시간" 검사에 걸리지 않게 함
    for token in DEV_TOKENS:
        db.add(
            GameSession(
                session_id=uuid7(),
                token_hash=hash_token(token),
                game_id=GAME_ID,
                platform="web",
                version="1.0.0",
                created_at=now - timedelta(hours=1),
                expires_at=now + DEV_TOKEN_TTL,
            )
        )

    db.commit()


def main() -> int:
    parser = argparse.ArgumentParser(description="개발용 seed 데이터")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--clear", action="store_true", help="데이터만 삭제")
    group.add_argument("--reset", action="store_true", help="테이블 DROP/CREATE 후 seed")
    parser.add_argument("--count", type=int, default=100, help="생성할 점수 수 (기본 100)")
    parser.add_argument("--random-seed", type=int, default=42, help="같은 값이면 같은 데이터 생성")
    args = parser.parse_args()

    if settings.is_production:
        print("APP_ENV=production 에서는 seed 를 실행할 수 없습니다.", file=sys.stderr)
        return 1

    print(f"DB: {engine.url.render_as_string(hide_password=True)}")

    if args.reset:
        import app.models  # noqa: F401

        Base.metadata.drop_all(bind=engine)
    init_db()

    with SessionLocal() as db:
        clear(db)
        if args.clear:
            print("모든 데이터를 삭제했습니다.")
            return 0

        seed(db, args.count, random.Random(args.random_seed))
        scores = db.scalar(select(func.count()).select_from(GameScore))
        sessions = db.scalar(select(func.count()).select_from(GameSession))

    print(f"seed 완료: 세션 {sessions}건, 점수 {scores}건")
    print(f"점수 제출 테스트용 토큰 (1회용, {DEV_TOKEN_TTL.days}일 유효):")
    for token in DEV_TOKENS:
        print(f"  Authorization: Bearer {token}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
