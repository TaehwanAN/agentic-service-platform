from pathlib import Path
from typing import Annotated, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from core.setting.common_settings import _COMMON_CONFIG

LogLevel = Literal["DEBUG","INFO", "ERROR"]

class LoggingBaseSettings(BaseSettings):
  """Sets Log Env.
  Default: Production Environment Variables.
  
  Args:
    BaseSettings (_type): Pydantic Settings BaseSetting
  """
  model_config = SettingsConfigDict(
    **_COMMON_CONFIG,
    env_prefix="FASTAPI_LOG_",
  )
  
  # 
  format : Annotated[str | None, Field(default="json", description="Log File's format derived from env")] = "json"
  #
  level: Annotated[LogLevel | None, Field(default="INFO", description="Log Level derived from enb")] = "INFO"
  @field_validator("level", mode="before")
  @classmethod
  def normalize_level(cls, v: str | None) -> str | None:
    if v is None:
      return "INFO"
    return v.upper()
  #
  save_dir : Annotated[Path, Field(default=Path("logs"),description="Log Save directory")] = Path("logs")
  @field_validator("save_dir", mode="after")
  @classmethod
  def ensure_save_dir_exists(cls, v: Path) -> Path:
      v.mkdir(parents=True, exist_ok=True)
      return v