# Parcel Sorter Ranking API

FastAPI backend for the Parcel Sorter ranking system.

## Requirements

- Python 3.12
- Poetry

## Installation

```bash
poetry install
```

## Database

`APP_ENV` 값에 따라 DB 가 선택됩니다. (`.env.example` 을 `.env` 로 복사해서 사용)

| APP_ENV | DB | 설정 |
|---|---|---|
| `development` (기본) | SQLite | `SQLITE_PATH` (기본 `./dev.db`) |
| `production` | MySQL (pymysql) | `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE` |

`DATABASE_URL` 을 지정하면 위 설정보다 우선합니다. 테이블은 앱 시작 시 자동 생성됩니다.

```bash
uvicorn app.main:app --reload
```

## Rate limit

`APP_ENV=production` 일 때만 IP 기반 요청 제한이 켜집니다. (`RATE_LIMIT_ENABLED` 로 강제 on/off 가능)

| 대상 | 제한 |
|---|---|
| `POST /v1/game-sessions` | IP당 분당 10회 |
| `POST /v1/scores` | IP당 분당 5회 |

초과 시 `429` + `Retry-After` 헤더를 반환합니다. 제한은 워커 프로세스 메모리 기준이므로, nginx 등 프록시 뒤에서는 실제 클라이언트 IP 를 받도록 실행해야 합니다.

```bash
gunicorn app.main:app -k uvicorn.workers.UvicornWorker --forwarded-allow-ips="127.0.0.1"
```

## Seed (개발용)

```bash
poetry run python -m app.seed              # 데이터 모두 지우고 새로 넣기
poetry run python -m app.seed --count 300  # 점수 개수 지정 (기본 100)
poetry run python -m app.seed --clear      # 데이터만 삭제
poetry run python -m app.seed --reset      # 테이블 DROP/CREATE 후 seed (모델 변경 시)
```

- 점수의 약 1/3 은 오늘, 나머지는 지난 14일에 분포 (전체/오늘 랭킹 비교용)
- 점수 제출 테스트용 미사용 토큰 `dev-token-1` ~ `dev-token-3` 생성 (각 1회용, 7일 유효)
- `APP_ENV=production` 에서는 실행되지 않음
