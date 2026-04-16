# app/core/servers.py
from references.core.configs import settings

def get_servers() -> list[dict]:
    """환경에 따라 servers 목록 동적 구성"""

    base_servers = [
        {
            "url": "http://localhost:8000",
            "description": "🖥️ Local 개발 서버",
        },
        {
            "url": "https://dev.teo-agents.com",
            "description": "🧪 Development 환경",
        },
        {
            "url": "https://stag.teo-agents.com",
            "description": "🔬 Staging 환경",
        },
        {
            "url": "https://api.teo-agents.com",
            "description": "🚀 Production 환경",
        },
    ]

    # 운영 환경에서는 prod만 노출 (보안)
    if settings.ENV == "production":
        return [base_servers[3]]

    # 스테이징에서는 stag + prod
    if settings.ENV == "staging":
        return [base_servers[2], base_servers[3]]

    # 개발 환경에서는 전체 노출
    return base_servers