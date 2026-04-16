from functools import lru_cache
from typing import Annotated, Any
from pydantic import Field
from pydantic_settings import SettingsConfigDict
from importlib.metadata import version

from core.setting.common_settings import _COMMON_CONFIG, CommonBaseSettings

class FastAPIBaseSettings(CommonBaseSettings):
  """Sets only the parameters of FastAPI class.
  Default: Production Environment Variables.
  
  Args:
    CommonBaseSettings (_type): Customized BaseSetting
  """
  model_config = SettingsConfigDict(
    **_COMMON_CONFIG,
    env_prefix="FASTAPI_",
  )
    
  debug: Annotated[bool, Field(default=False, description="Boolean indicating if debug tracebacks should be returned on server errors.")]
  routes: Annotated[list | None, Field(default=None, description="A list of routes to serve incoming HTTP and WebSocket requests.")]
  title: Annotated[str | None, Field(default='FastAPI', description="The title of the API. It will be added to the generated OpenAPI (e.g. visible at /docs).")]
  summary: Annotated[str | None, Field(default=None, description="A short summary of the API.\nIt will be added to the generated OpenAPI (e.g. visible at /docs).")]
  description: Annotated[str | None, Field(default=None, description="A description of the API. Supports Markdown (using CommonMark syntax).")]

  