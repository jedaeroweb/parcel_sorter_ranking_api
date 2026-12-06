from sqlalchemy import BigInteger, Integer

# SQLite 는 INTEGER PRIMARY KEY 만 autoincrement(rowid) 로 동작하므로
# SQLite 에서는 INTEGER, MySQL 에서는 BIGINT 로 생성
BigIntPK = BigInteger().with_variant(Integer(), "sqlite")
