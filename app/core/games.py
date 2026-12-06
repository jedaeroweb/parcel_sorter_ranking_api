from dataclasses import dataclass


@dataclass(frozen=True)
class GameRule:
    """게임별 점수 검증 규칙. 실제 게임 밸런스에 맞게 조정할 것."""

    max_score: int
    min_duration_ms: int
    max_duration_ms: int
    # 정답 택배 1개당 얻을 수 있는 최대 점수 (콤보/보너스 포함 상한)
    max_points_per_package: int
    # 초당 처리 가능한 최대 택배 수
    max_packages_per_second: float
    # 최대 스테이지(라인) 수
    max_stage: int


GAME_RULES: dict[str, GameRule] = {
    "parcel-sorter": GameRule(
        max_score=1_000_000,
        min_duration_ms=10_000,          # 10초
        max_duration_ms=60 * 60 * 1000,  # 1시간
        max_points_per_package=500,
        max_packages_per_second=3.0,
        max_stage=6,
    ),
}


def get_game_rule(game_id: str) -> GameRule | None:
    return GAME_RULES.get(game_id)
