from functools import lru_cache

from fastapi import FastAPI
from importlib.metadata import version

from core.factory.fastapi_factory import get_servers
from core.metadata.fastapi_metadata import OPENAPI_TAGS, OPENAPI_URL, VERSION
from core.setting import fastapi_settings

app = FastAPI(
  **fastapi_settings.model_dump(),
  version=VERSION,
  openapi_url=OPENAPI_URL,
  openapi_tags=OPENAPI_TAGS,
  servers=get_servers(fastapi_settings)
)

@app.get("/")
async def root():
  return {"message": "Hello World"}