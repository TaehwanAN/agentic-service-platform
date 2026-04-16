## `root_path` & `root_path_in_servers` 상세 설명

### 핵심 개념: Proxy 환경 이해

```
외부 클라이언트 요청 흐름:

Client
  │
  │  GET https://api.teo.com/api/v1/agents/run
  │                          ↑
  ▼                     외부에서 보이는 경로
Nginx (Proxy)
  │
  │  GET http://localhost:8000/agents/run
  │                            ↑
  ▼                     FastAPI가 실제로 받는 경로
FastAPI App
```

**문제**: FastAPI는 `/api/v1` prefix를 모르기 때문에
Swagger UI에서 생성되는 URL이 `/agents/run` 으로만 표시됨 → **"Try it out" 동작 안 함**

---

### `root_path` 설명

```python
app = FastAPI(root_path="/api/v1")
```

FastAPI에게 **"네가 모르는 prefix가 앞에 붙어있다"** 고 알려주는 설정입니다.

#### 설정 방법 3가지

```python
# 방법 1: FastAPI 직접 설정 (개발/테스트용)
app = FastAPI(root_path="/api/v1")
```

```bash
# 방법 2: ASGI 서버에서 주입 (운영 권장 ✅)
uvicorn app.main:app --root-path /api/v1
```

```python
# 방법 3: 환경변수로 관리 (베스트 프랙티스 ✅✅)
# .env
ROOT_PATH=/api/v1
```
```python
# app/core/config.py
class AppSettings(BaseSettings):
    ROOT_PATH: str = ""

settings = AppSettings()

# app/main.py
app = FastAPI(root_path=settings.ROOT_PATH)
```

---

### `root_path_in_servers` 설명

`root_path` 설정 시 FastAPI가 **자동으로 servers 목록에 root_path를 추가**합니다.
`root_path_in_servers`는 이 자동 추가 동작을 제어합니다.

```python
# root_path_in_servers=True (기본값)
# → servers에 root_path 자동 추가
app = FastAPI(
    root_path="/api/v1",
    root_path_in_servers=True,   # 기본값
)
# 자동 생성되는 OpenAPI servers:
# [{"url": "/api/v1"}]  ← 자동 추가됨
```

```python
# root_path_in_servers=False
# → 자동 추가 비활성화 (servers를 직접 관리하고 싶을 때)
app = FastAPI(
    root_path="/api/v1",
    root_path_in_servers=False,
    servers=[                     # 직접 명시
        {"url": "https://api.teo.com/api/v1", "description": "Production"},
        {"url": "http://localhost:8000",       "description": "Local"},
    ]
)
```

---

### 두 옵션의 상호작용 전체 케이스

```python
# Case 1: root_path 없음 (기본)
app = FastAPI()
# → servers: 생략됨

# Case 2: root_path 있음 + root_path_in_servers=True (기본)
app = FastAPI(root_path="/api/v1")
# → servers: [{"url": "/api/v1"}] 자동 생성

# Case 3: root_path 있음 + root_path_in_servers=False
app = FastAPI(root_path="/api/v1", root_path_in_servers=False)
# → servers: 생략됨 (직접 관리)

# Case 4: root_path + servers 직접 설정 + root_path_in_servers=False ✅ 권장
app = FastAPI(
    root_path="/api/v1",
    root_path_in_servers=False,
    servers=[
        {"url": "https://api.teo.com/api/v1", "description": "Production"},
    ]
)
# → servers: 직접 설정한 값만 사용
```

---

### Nginx Proxy 실전 구성 예시

```nginx
# nginx.conf
server {
    listen 80;
    server_name api.teo.com;

    location /api/v1/ {
        proxy_pass         http://localhost:8000/;  # trailing slash 중요!
        proxy_set_header   X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
        # ASGI root_path 전달
        proxy_set_header   X-Forwarded-Prefix /api/v1;
    }
}
```

```python
# app/main.py - Agentic Platform 최종 구성
from app.core.config import settings

app = FastAPI(
    title="TeoFastAPI-APP",
    version=get_version(),

    # Proxy 설정
    root_path=settings.ROOT_PATH,          # 환경변수에서 주입 "/api/v1"
    root_path_in_servers=False,            # 자동생성 비활성화 → 직접 관리

    # servers 직접 명시
    servers=get_servers(),                 # 환경별 동적 구성 함수
)
```

```python
# app/core/config.py
class AppSettings(BaseSettings):
    ENV: str = "development"
    ROOT_PATH: str = ""

    model_config = SettingsConfigDict(env_file=".env")
```

```bash
# .env.production
ENV=production
ROOT_PATH=/api/v1
```

---

### 정리

| 항목 | 역할 | 기본값 |
|------|------|--------|
| `root_path` | Proxy prefix를 FastAPI에 인식시킴 | `""` |
| `root_path_in_servers` | `root_path`를 servers에 자동 추가 여부 | `True` |

**결론**: 운영 환경에서 Nginx/API Gateway를 사용한다면 반드시 `root_path` 설정이 필요하며, `servers`를 직접 관리하려면 `root_path_in_servers=False`로 설정하고 `servers` 파라미터로 명시적으로 관리하는 것이 가장 명확합니다.