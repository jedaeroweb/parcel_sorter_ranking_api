from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import limit_score_submit
from app.services.errors import InvalidTokenError
from app.schemas.score import ScoreCreate, ScoreResponse
from app.services.score_service import submit_score

router = APIRouter(prefix="/scores", tags=["scores"])

bearer = HTTPBearer(auto_error=False)


def get_session_token(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> str:
    if credentials is None or not credentials.credentials:
        raise InvalidTokenError("Missing bearer token")
    return credentials.credentials


@router.post(
    "",
    response_model=ScoreResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(limit_score_submit)],
)
def create_score(
    data: ScoreCreate,
    token: str = Depends(get_session_token),
    db: Session = Depends(get_db),
):
    return submit_score(db, token, data)
