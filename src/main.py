from functools import lru_cache

from fastapi import FastAPI
from importlib.metadata import version


from core.config.fastapi_configs import FASTAPI_CONFIG
from core.factory.fastapi_factory import get_servers
from core.lifespan import fastapi_lifespan
from core.logging import setup_logging
from core.metadata.fastapi_metadata import FASTAPI_METADATA
from core.setting import fastapi_settings

app = FastAPI(
  **fastapi_settings.model_dump(),
  servers=get_servers(fastapi_settings),
  **FASTAPI_METADATA,
  **FASTAPI_CONFIG,
  lifespan=fastapi_lifespan
)


@app.get("/")
async def root():
  return {"message":"hello world"}