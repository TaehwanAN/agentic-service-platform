from typing import Annotated

from pydantic import Field, HttpUrl, PostgresDsn, computed_field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from core.setting.common_settings import _COMMON_CONFIG

class DatabaseBaseSettings(BaseSettings):
  model_config = SettingsConfigDict(
    **_COMMON_CONFIG,
    env_prefix="FASTAPI_DB_",
  )
  #
  host : Annotated[str, Field(description="Database Host")]
  #
  port : Annotated[int, Field(description="Database Port")]
  #
  name : Annotated[str, Field(description="Database DB name")]
  #
  username : Annotated[str, Field(description="Database Username")]
  #
  password : Annotated[str, Field(description="Database Password")]
  #
  echo_sql : Annotated[bool, Field(default=False,description="SQL Logging")] = False
  echo_pool : Annotated[bool, Field(default=False,description="Database Pool Logging")] = False
  pool_size: Annotated[int, Field(default=20, description="DEV: 2~5 / STG: 5~10 / PRD: 10~20")] = 20
  max_overflow: Annotated[int, Field(default=40, description="Double pool_size" )] = 40
  pool_timeout: Annotated[int, Field(default=60, description="seconds. Adjust by operation" )] = 60
  pool_recycle: Annotated[int, Field(default=3600, description="Less than wait_timeout(8h)")] = 3600
  #
  @computed_field
  @property
  def POSTGRES_URL_ASYNC(self) -> PostgresDsn:
    """Return asyncpg Postgres URL

    Returns:
        PostgresDsn: _description_
    """
    return PostgresDsn.build(
      scheme="postgresql+asyncpg",
      username=self.username,password=self.password,host=self.host,port=self.port,path=self.name
    )
  @computed_field
  @property
  def POSTGRES_URL_SYNC(self) -> PostgresDsn:
    """Return psycopg2 Postgres URL

    Returns:
        PostgresDsn: _description_
    """
    return PostgresDsn.build(
      scheme="postgresql+psycopg2",
      username=self.username,password=self.password,host=self.host,port=self.port,path=self.name
    )
    