from typing import TypedDict, Literal
from sqlalchemy.pool import AsyncAdaptedQueuePool, NullPool


class DatabaseConfigDict(TypedDict, total=False):

    # ── 1. Connection Pool 전략 ──────────────────
    poolclass:          type        # Pool 구현체 선택
    pool_pre_ping:      bool        # 끊긴 연결 자동 감지
    pool_use_lifo:      bool        # LIFO vs FIFO 전략

    # ── 2. SQL 동작 방식 ─────────────────────────
    echo:               bool        # SQL 쿼리 로깅
    echo_pool:          bool        # Pool 이벤트 로깅
    future:             bool        # SQLAlchemy 2.0 스타일 강제

    # ── 3. 연결 동작 방식 ────────────────────────
    connect_args:       dict        # DB 드라이버 레벨 옵션
    execution_options:  dict        # 쿼리 실행 옵션

    # ── 4. 네이밍 컨벤션 ─────────────────────────
    naming_convention:  dict        # PK/FK/INDEX 이름 규칙


DATABASE_CONFIG: DatabaseConfigDict = {

    # ── 1. Connection Pool 전략 ──────────────────
    # AsyncAdaptedQueuePool: 비동기 환경 표준
    # NullPool: 테스트 환경 (연결 재사용 안 함)
    "poolclass":     AsyncAdaptedQueuePool,
    "pool_pre_ping": True,      # 끊긴 연결 자동 감지 (항상 True)
    "pool_use_lifo": True,      # 최근 연결 재사용 → 유휴 연결 빠른 반환

    # ── 2. SQL 동작 방식 ─────────────────────────
    "echo":      False,         # setup_logging()에서 환경별 제어
    "echo_pool": False,
    "future":    True,          # SQLAlchemy 2.0 API 강제 (하위호환 차단)

    # ── 3. 연결 동작 방식 ────────────────────────
    "connect_args": {
        "statement_timeout":        "30000",   # 쿼리 30초 초과 시 강제 종료
        "idle_in_transaction_session_timeout": "60000",  # 유휴 트랜잭션 60초
        "application_name":         "agent-platform",   # DB 모니터링에서 식별
        "server_settings": {
            "jit": "off",           # JIT 비활성화 (짧은 쿼리엔 오히려 느림)
        },
    },
    "execution_options": {
        "isolation_level": "READ COMMITTED",  # 트랜잭션 격리 수준
    },

    # ── 4. 네이밍 컨벤션 ─────────────────────────
    # Alembic 마이그레이션 자동 감지에 필수
    "naming_convention": {
        "ix":  "ix_%(column_0_label)s",
        "uq":  "uq_%(table_name)s_%(column_0_name)s",
        "ck":  "ck_%(table_name)s_%(constraint_name)s",
        "fk":  "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk":  "pk_%(table_name)s",
    },
}

TEST_DATABASE_CONFIG: DatabaseConfigDict = {
    **DATABASE_CONFIG,
    "poolclass":  NullPool,    # 테스트: 연결 재사용 안 함 (격리)
    "echo":       True,        # 테스트: SQL 확인
    "connect_args": {
        **DATABASE_CONFIG["connect_args"],
        "application_name": "agent-platform-test",
    },
}