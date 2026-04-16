from functools import lru_cache
from typing import Annotated
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

class FastAPIBaseSettings(BaseSettings):
  """FastAPI() Class' Parameter Settings.
  Default: Production Environment"""
  debug: Annotated[bool, Field(default=False, description="Boolean indicating if debug tracebacks should be returned on server errors.")]
  routes: Annotated[list | None, Field(default=None, description="A list of routes to serve incoming HTTP and WebSocket requests.")]
  title: Annotated[str | None, Field(default='FastAPI', description="The title of the API. It will be added to the generated OpenAPI (e.g. visible at /docs).")]
  summary: Annotated[str | None, Field(default=None, description="A short summary of the API.\nIt will be added to the generated OpenAPI (e.g. visible at /docs).")]