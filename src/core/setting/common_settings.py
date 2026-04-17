"""Extracts Environment Level Values from .env or system environment that will be different by environments.
DevOps team's responsibility."""

from enum import StrEnum
from functools import lru_cache
from typing import Annotated
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


_COMMON_CONFIG = dict(
  # In PaaS, without .env file, it reads os.environ. In local, .env file is fallback
  env_file=".env",
  env_file_encoding="utf-8",
  env_ignore_empty=True,
  extra="ignore",
)

class AppEnvironment(StrEnum):
  DEV = "DEV"
  STG = "STG"
  PRD = "PRD"
  
class CommonBaseSettings(BaseSettings):
  """Common class to all other Base Setting Classes
  - model_config: set to be available to be deployed in PaaS
  Args:
    BaseSettings (_type_): _description_
  """
  
  model_config = SettingsConfigDict(
    **_COMMON_CONFIG
  )
  
  app_environment : Annotated[AppEnvironment, Field(default="PRD", description="Application's environment set. DEV | STG | PRD")] = "PRD"
  app_name : Annotated[str, Field(description="[Required] Application's name")]
  
@lru_cache(maxsize=1)
def load_commonbasesettings() -> CommonBaseSettings:
  """Load only the first instance, and then cache. Later calls will return the same instance.

  Returns:
      CommonBaseSettings: Common Settings without any prefix
  """
  return CommonBaseSettings()