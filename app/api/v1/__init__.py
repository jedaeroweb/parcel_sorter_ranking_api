from fastapi import APIRouter

from app.api.v1 import game_sessions, leaderboards, scores

api_router = APIRouter(prefix="/v1")
api_router.include_router(game_sessions.router)
api_router.include_router(scores.router)
api_router.include_router(leaderboards.router)
