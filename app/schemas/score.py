import unicodedata

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

NICKNAME_MIN_LENGTH = 2
NICKNAME_MAX_LENGTH = 16


class ScoreStats(BaseModel):
    model_config = ConfigDict(extra="forbid")

    total_packages: int = Field(ge=0, le=1_000_000)
    correct_packages: int = Field(ge=0, le=1_000_000)
    wrong_packages: int = Field(ge=0, le=1_000_000)

    @model_validator(mode="after")
    def check_counts(self) -> "ScoreStats":
        if self.correct_packages + self.wrong_packages != self.total_packages:
            raise ValueError("correct_packages + wrong_packages must equal total_packages")
        return self


class ScoreCreate(BaseModel):
    nickname: str = Field(max_length=64)  # 실제 길이(2~16자)는 정규화 후 아래에서 검사
    # strict: "15800" 같은 문자열이나 15800.5 같은 실수는 거부
    score: int = Field(ge=0, strict=True)
    duration_ms: int = Field(gt=0, strict=True)
    # 도달한 스테이지(라인). 구버전 클라이언트 호환을 위해 선택 항목
    stage: int | None = Field(default=None, ge=1, strict=True)
    stats: ScoreStats

    @field_validator("nickname")
    @classmethod
    def clean_nickname(cls, v: str) -> str:
        v = unicodedata.normalize("NFC", v).strip()
        if not (NICKNAME_MIN_LENGTH <= len(v) <= NICKNAME_MAX_LENGTH):
            raise ValueError(
                f"nickname must be {NICKNAME_MIN_LENGTH}-{NICKNAME_MAX_LENGTH} characters"
            )
        # 제어문자/보이지 않는 포맷 문자 금지
        if any(unicodedata.category(ch) in ("Cc", "Cf") for ch in v):
            raise ValueError("nickname contains invalid characters")
        return v


class ScoreResponse(BaseModel):
    success: bool = True
    rank: int
    score: int
    message: str = "Score submitted"
