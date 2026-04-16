## `openapi_tags` 상세 설명

### 역할

Swagger UI(`/docs`)에서 **API 엔드포인트를 그룹핑**하고 **순서/설명을 부여**하는 메타데이터입니다.

---

### 구조 분석

```python
tags_metadata = [
    {
        # ✅ 필수
        "name": "users",                    # @app.get(tags=["users"]) 와 매핑되는 키
        
        # 🔵 선택
        "description": "Operations with users. The **login** logic is also here.",
        #               ↑ Markdown 지원
        
        # 🔵 선택 (외부 문서 연결)
        "externalDocs": {
            "description": "Items external docs",
            "url": "https://fastapi.tiangolo.com/",  # 반드시 URL 형식
        },
    },
]
```

---

### 핵심 동작 원리

```python
# openapi_tags의 "name"과 라우터의 tags가 문자열로 매핑됨
tags_metadata = [
    {"name": "users", "description": "유저 관련 API"},
    {"name": "items", "description": "아이템 관련 API"},
    #  ↑ 이 순서가 Swagger UI 표시 순서
]

app = FastAPI(openapi_tags=tags_metadata)

@app.get("/users/", tags=["users"])   # ← "users" 로 매핑
async def get_users(): ...

@app.get("/items/", tags=["items"])   # ← "items" 로 매핑
async def get_items(): ...
```

```
Swagger UI /docs 결과:

▼ users        ← tags_metadata 순서대로 표시
    GET /users/

▼ items
    GET /items/
```

---

### Agentic Platform 실전 적용 예시

```python
# app/core/openapi.py

tags_metadata = [
    {
        "name": "health",
        "description": "서비스 헬스체크 및 상태 모니터링",
    },
    {
        "name": "agents",
        "description": """
LangChain 기반 **Agent** 실행 엔드포인트.
- 단일 태스크 처리
- 도구(Tool) 호출 포함
        """,
        "externalDocs": {
            "description": "LangChain Agent 공식 문서",
            "url": "https://python.langchain.com/docs/modules/agents/",
        },
    },
    {
        "name": "workflows",
        "description": """
LangGraph 기반 **Agentic Workflow** 실행 엔드포인트.
- 멀티 스텝 워크플로우
- 상태 기반(Stateful) 처리
        """,
        "externalDocs": {
            "description": "LangGraph 공식 문서",
            "url": "https://langchain-ai.github.io/langgraph/",
        },
    },
    {
        "name": "sessions",
        "description": "대화 세션 및 메모리 관리 (Agent 상태 유지)",
    },
    {
        "name": "tools",
        "description": "Agent에서 사용 가능한 Tool 목록 조회 및 관리",
    },
]
```

```python
# app/main.py
from app.core.openapi import tags_metadata

app = FastAPI(
    title="TeoFastAPI-APP",
    openapi_tags=tags_metadata,
    ...
)
```

```python
# app/api/v1/agents.py
@router.post("/run", tags=["agents"])
async def run_agent(): ...

# app/api/v1/workflows.py
@router.post("/run", tags=["workflows"])
async def run_workflow(): ...
```

---

### 주의사항 정리

| 규칙 | 설명 |
|------|------|
| `name` 유일성 | 리스트 내 `name` 중복 불가 |
| 순서 = UI 순서 | 리스트 순서가 Swagger UI 그룹 순서 결정 |
| 미선언 태그 허용 | `tags_metadata`에 없는 태그도 사용 가능, 단 **순서/설명 없이** 표시 |
| Markdown 지원 | `description` 필드에서 `**bold**`, `_italic_` 등 사용 가능 |
| `externalDocs.url` | 반드시 유효한 URL 형식이어야 함 |

---

### 결론

Agentic Platform에서는 `agents`, `workflows`, `sessions`, `tools`, `health` 등으로 **도메인 단위 그룹핑**을 미리 설계해두면, Swagger UI가 자연스럽게 **API 문서 역할**을 하게 됩니다. 팀원이나 클라이언트 개발자가 `/docs` 만 봐도 플랫폼 구조를 파악할 수 있게 됩니다.