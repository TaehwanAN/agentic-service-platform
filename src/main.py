from functools import lru_cache

from fastapi import FastAPI
from importlib.metadata import version

from core.config.fastapi_configs import FASTAPI_CONFIG
from core.factory.fastapi_factory import get_servers
from core.metadata.fastapi_metadata import FASTAPI_METADATA
from core.setting import fastapi_settings

app = FastAPI(
  **fastapi_settings.model_dump(),
  servers=get_servers(fastapi_settings),
  **FASTAPI_METADATA,
  **FASTAPI_CONFIG
)
