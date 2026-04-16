# FastAPI Dependency 레이어 설계 및 Standard Practice

## 전체 아키텍처 개요

```
┌─────────────────────────────────────────────────────┐
│                   FastAPI App                        │
│  ┌─────────────────────────────────────────────┐    │
│  │         Global Dependencies                  │    │
│  │  (인증, 로깅, Rate Limiting, CORS 등)        │    │
│  │  ┌───────────────────────────────────────┐   │    │
│  │  │       Router Dependencies             │   │    │
│  │  │  (권한, 리소스 접근 제어 등)           │   │    │
│  │  │  ┌─────────────────────────────────┐  │   │    │
│  │  │  │    Endpoint Dependencies        │  │   │    │
│  │  │  │  (입력 검증, 비즈니스 규칙 등)  │  │   │    │
│  │  │  │  ┌───────────────────────────┐  │  │   │    │
│  │  │  │  │   Function Parameters     │  │  │   │    │
│  │  │  │  │  (세부 로직, DB 세션 등)  │  │  │   │    │
│  │  │  │  └───────────────────────────┘  │  │   │    │
│  │  │  └─────────────────────────────────┘  │   │    │
│  │  └───────────────────────────────────────┘   │    │
│  └─────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────┘
```

---

## 레이어 1 — Global Dependencies (앱 전체)

**목적:** 모든 요청에 공통 적용되는 횡단 관심사(Cross-cutting Concerns)

```python
# app/dependencies/global_deps.py

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer
import time
import uuid

security = HTTPBearer()

# ✅ 1. 요청 추적 ID 주입 (모든 요청에 trace ID 부여)
async def inject_request_id(request: Request):
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    # LangChain/LangGraph 트레이싱과 연동 가능
    yield
    # 응답 후 처리도 가능 (cleanup)

# ✅ 2. 전역 로깅/모니터링
async def log_requests(request: Request):
    start_time = time.time()
    yield
    process_time = time.time() - start_time
    print(f"[{request.state.request_id}] {request.method} {request.url} - {process_time:.4f}s")

# ✅ 3. Rate Limiting (전역)
async def global_rate_limit(request: Request):
    # Redis 기반 rate limiting 등
    client_ip = request.client.host
    # rate limit 체크 로직
    yield
```

```python
# app/main.py

from fastapi import FastAPI, Depends
from app.dependencies.global_deps import (
    inject_request_id,
    log_requests,
    global_rate_limit
)

app = FastAPI(
    title="Agent Platform",
    dependencies=[
        Depends(inject_request_id),   # 1순위: ID 먼저 생성
        Depends(log_requests),         # 2순위: ID 생성 후 로깅
        Depends(global_rate_limit),    # 3순위: Rate limit 체크
    ]
)
```

> **⚠️ 핵심 원칙:** Global Dependency는 **순서가 중요**합니다. 위에서 아래로 실행되므로 의존 관계를 고려해 선언하세요.

---

## 레이어 2 — Router Dependencies (도메인별)

**목적:** 특정 도메인/리소스에 대한 접근 제어와 공통 전처리

```python
# app/dependencies/auth_deps.py

from fastapi import Depends, HTTPException, Header, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.services.auth_service import AuthService
from app.models.user import User

security = HTTPBearer()

# ✅ JWT 토큰 검증 → User 객체 반환
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service),  # 중첩 Depends
) -> User:
    token = credentials.credentials
    user = await auth_service.verify_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    return user

# ✅ 권한 검증 - 팩토리 패턴 (재사용성 극대화)
def require_role(*roles: str):
    """클로저를 이용한 동적 권한 체크 Dependency"""
    async def role_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required roles: {roles}"
            )
        return current_user
    return role_checker
```

```python
# app/routers/agents.py

from fastapi import APIRouter, Depends
from app.dependencies.auth_deps import get_current_user, require_role

# ✅ Router 레벨 - 이 라우터의 모든 엔드포인트에 적용
agents_router = APIRouter(
    prefix="/agents",
    tags=["agents"],
    dependencies=[
        Depends(get_current_user),  # 인증 필수
    ]
)

# ✅ 고권한 라우터 분리
admin_agents_router = APIRouter(
    prefix="/agents/admin",
    tags=["agents-admin"],
    dependencies=[
        Depends(require_role("admin", "super_admin")),  # 팩토리 패턴 활용
    ]
)
```

---

## 레이어 3 — Endpoint Dependencies (엔드포인트별)

**목적:** 특정 엔드포인트에만 필요한 비즈니스 규칙 검증

```python
# app/dependencies/agent_deps.py

from fastapi import Depends, HTTPException, Path, status
from app.repositories.agent_repo import AgentRepository
from app.models.agent import Agent
from app.models.user import User
from app.dependencies.auth_deps import get_current_user

# ✅ 리소스 소유권 확인
async def verify_agent_ownership(
    agent_id: str = Path(...),
    current_user: User = Depends(get_current_user),
    agent_repo: AgentRepository = Depends(get_agent_repo),
) -> Agent:
    agent = await agent_repo.get_by_id(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    if agent.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not your agent")
    return agent

# ✅ 입력 쿼리 전처리/검증
async def validate_agent_query(
    query: AgentQueryRequest,  # Pydantic 모델
) -> AgentQueryRequest:
    if len(query.message) > 10000:
        raise HTTPException(status_code=422, detail="Message too long")
    # 프롬프트 인젝션 방어 등
    query.message = sanitize_input(query.message)
    return query
```

```python
# app/routers/agents.py

@agents_router.post("/{agent_id}/run")
async def run_agent(
    # Endpoint 레벨 Dependency - 이 엔드포인트에만 적용
    agent: Agent = Depends(verify_agent_ownership),
    query: AgentQueryRequest = Depends(validate_agent_query),
    # Function Parameter Dependency (레이어 4)
    db: AsyncSession = Depends(get_db),
    agent_service: AgentService = Depends(get_agent_service),
):
    result = await agent_service.run(agent, query)
    return result
```

---

## 레이어 4 — Function Parameter Dependencies (함수 파라미터)

**목적:** 재사용 가능한 인프라 자원 주입 (DB 세션, 서비스 인스턴스 등)

```python
# app/dependencies/infrastructure.py

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import AsyncSessionFactory
from app.services.agent_service import AgentService
from app.services.langchain_service import LangChainService
from app.services.langgraph_service import LangGraphService
from functools import lru_cache

# ✅ DB 세션 - 요청마다 새 세션, 자동 커밋/롤백
async def get_db() -> AsyncSession:
    async with AsyncSessionFactory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

# ✅ 설정 - 싱글톤 (앱 전체에서 1번만 생성)
@lru_cache()
def get_settings() -> Settings:
    return Settings()

# ✅ LangChain 서비스 주입
async def get_langchain_service(
    settings: Settings = Depends(get_settings),
) -> LangChainService:
    return LangChainService(
        api_key=settings.openai_api_key,
        model=settings.default_model,
    )

# ✅ LangGraph 서비스 주입
async def get_langgraph_service(
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> LangGraphService:
    return LangGraphService(db=db, settings=settings)
```

---

## 전체 통합 예시 — Agent 실행 엔드포인트

```python
# app/routers/agents.py

@agents_router.post(
    "/{agent_id}/run",
    # ✅ Endpoint 레벨 Dependency 선언
    dependencies=[Depends(check_agent_quota)],  # 사용량 제한
)
async def run_agent(
    # ── Function Parameter Dependencies ──────────────────
    agent: Agent = Depends(verify_agent_ownership),   # 소유권 확인
    query: AgentQueryRequest = Depends(validate_agent_query),  # 입력 검증
    db: AsyncSession = Depends(get_db),               # DB 세션
    lc_service: LangChainService = Depends(get_langchain_service),  # LangChain
    lg_service: LangGraphService = Depends(get_langgraph_service),  # LangGraph
    current_user: User = Depends(get_current_user),   # 현재 사용자
    request: Request = None,                           # 요청 컨텍스트
):
    """
    실행 순서:
    1. [Global]   inject_request_id → log_requests → global_rate_limit
    2. [Router]   get_current_user (JWT 검증)
    3. [Endpoint] check_agent_quota (사용량 체크)
    4. [Param]    verify_agent_ownership → validate_agent_query
    5. [Param]    get_db, get_langchain_service, get_langgraph_service
    6. [Handler]  비즈니스 로직 실행
    """
    result = await lg_service.run_workflow(
        agent=agent,
        query=query,
        trace_id=request.state.request_id,  # Global에서 주입된 값 활용
    )
    return result
```

---

## Dependency 레이어 설계 원칙 요약

```
레이어          │ 선언 위치              │ 적용 범위        │ 주요 용도
────────────────┼────────────────────────┼──────────────────┼──────────────────────
Global          │ FastAPI(dependencies=) │ 전체 앱          │ 로깅, 추적, Rate Limit
Router          │ APIRouter(dependencies)│ 라우터 내 전체   │ 인증, 권한
Endpoint        │ @router.get(dependencies│특정 엔드포인트  │ 비즈니스 규칙, 쿼터
Function Param  │ 함수 인자 Depends()    │ 해당 함수        │ DB, 서비스, 리소스
```

| 원칙 | 설명 |
|------|------|
| **단일 책임** | 각 Dependency는 하나의 역할만 수행 |
| **중첩 Depends** | Dependency가 또 다른 Dependency를 가질 수 있음 (DI 트리) |
| **yield 패턴** | 리소스 정리가 필요한 경우 반드시 `yield` 사용 |
| **팩토리 패턴** | 동적 파라미터가 필요한 Dependency는 클로저로 생성 |
| **캐싱 활용** | 비용이 큰 객체는 `@lru_cache()`로 싱글톤 처리 |
| **반환값 타입 명시** | 타입 힌트로 IDE 자동완성 및 문서화 지원 |

이 구조를 기반으로 LangChain Agent와 LangGraph Workflow를 각 레이어에 맞게 주입하면 **테스트 가능하고 확장성 있는 AI 플랫폼**을 구축할 수 있습니다.