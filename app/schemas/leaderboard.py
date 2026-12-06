from pydantic import BaseModel


class LeaderboardItem(BaseModel):
    rank: int
    nickname: str
    score: int
    duration_ms: int
    # 도달한 스테이지(라인). 기록이 없으면 null
    stage: int | None = None
    # 정확도(%) = correct_packages / total_packages * 100, 소수 첫째 자리. 기록이 없으면 null
    accuracy: float | None = None


class LeaderboardResponse(BaseModel):
    game_id: str
    total: int
    items: list[LeaderboardItem]
