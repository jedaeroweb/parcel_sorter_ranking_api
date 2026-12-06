from pydantic import BaseModel


class LeaderboardItem(BaseModel):
    rank: int
    nickname: str
    score: int
    duration_ms: int


class LeaderboardResponse(BaseModel):
    game_id: str
    total: int
    items: list[LeaderboardItem]
