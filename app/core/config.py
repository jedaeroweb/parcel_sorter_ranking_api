import os
from functools import lru_cache
from pathlib import Path
from urllib.parse import quote_plus

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent

load_dotenv(BASE_DIR / ".env")


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value.lower() in ("1", "true", "yes", "on")


class Settings:
    def __init__(self) -> None:
        # development | production
        self.APP_ENV: str = os.getenv("APP_ENV", "development").lower()

        # 명시적으로 DATABASE_URL 을 주면 그대로 사용
        self._database_url: str | None = os.getenv("DATABASE_URL")

        # development: SQLite
        self.SQLITE_PATH: str = os.getenv("SQLITE_PATH", str(BASE_DIR / "dev.db"))

        # production: MySQL
        self.MYSQL_HOST: str = os.getenv("MYSQL_HOST", "localhost")
        self.MYSQL_PORT: int = int(os.getenv("MYSQL_PORT", "3306"))
        self.MYSQL_USER: str = os.getenv("MYSQL_USER", "")
        self.MYSQL_PASSWORD: str = os.getenv("MYSQL_PASSWORD", "")
        self.MYSQL_DATABASE: str = os.getenv("MYSQL_DATABASE", "parcel_sorter")

        # 게임 세션 토큰 유효기간(초)
        self.SESSION_TTL_SECONDS: int = int(os.getenv("SESSION_TTL_SECONDS", "1800"))

        # "오늘의 랭킹" 기준 시간대
        self.TIMEZONE: str = os.getenv("TIMEZONE", "Asia/Seoul")

        # IP 기반 요청 제한 (기본값: production 에서만 활성화)
        self.RATE_LIMIT_ENABLED: bool = _env_bool("RATE_LIMIT_ENABLED", default=self.APP_ENV == "production")
        self.SESSION_RATE_LIMIT_PER_MINUTE: int = int(os.getenv("SESSION_RATE_LIMIT_PER_MINUTE", "10"))
        self.SCORE_RATE_LIMIT_PER_MINUTE: int = int(os.getenv("SCORE_RATE_LIMIT_PER_MINUTE", "5"))

        self.DB_ECHO: bool = _env_bool("DB_ECHO", default=False)

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == "production"

    @property
    def DATABASE_URL(self) -> str:
        if self._database_url:
            return self._database_url

        if self.is_production:
            return (
                f"mysql+pymysql://{quote_plus(self.MYSQL_USER)}:{quote_plus(self.MYSQL_PASSWORD)}"
                f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}?charset=utf8mb4"
            )

        return f"sqlite:///{self.SQLITE_PATH}"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
