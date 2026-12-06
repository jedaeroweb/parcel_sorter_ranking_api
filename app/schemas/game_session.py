from typing import Literal

from pydantic import BaseModel, Field


class GameSessionCreate(BaseModel):
    game_id: str = Field(min_length=1, max_length=50)
    platform: Literal["web", "android", "ios"]
    version: str = Field(min_length=1, max_length=20, pattern=r"^[0-9A-Za-z.\-+]+$")


class GameSessionResponse(BaseModel):
    session_id: str
    access_token: str
    expires_in: int
