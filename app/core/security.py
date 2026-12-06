import hashlib
import os
import secrets
import time
import uuid

TOKEN_BYTES = 32


def generate_token() -> str:
    """32바이트 암호학적 난수 기반 토큰 (URL-safe base64, 43자)."""
    return secrets.token_urlsafe(TOKEN_BYTES)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def uuid7() -> str:
    """시간 순 정렬되는 UUIDv7 (RFC 9562). 인덱스 지역성이 좋아 PK 대용 컬럼에 적합."""
    unix_ts_ms = time.time_ns() // 1_000_000
    rand = int.from_bytes(os.urandom(10), "big")
    value = (unix_ts_ms & ((1 << 48) - 1)) << 80
    value |= 0x7 << 76                      # version 7
    value |= ((rand >> 62) & 0xFFF) << 64   # rand_a (12 bits)
    value |= 0b10 << 62                     # variant
    value |= rand & ((1 << 62) - 1)         # rand_b (62 bits)
    return str(uuid.UUID(int=value))
