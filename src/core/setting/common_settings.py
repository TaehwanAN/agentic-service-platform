from pydantic_settings import BaseSettings, SettingsConfigDict


_COMMON_CONFIG = dict(
  # In PaaS, without .env file, it reads os.environ. In local, .env file is fallback
  env_file=".env",
  env_file_encoding="utf-8",
  env_ignore_empty=True,
)

class CommonBaseSettings(BaseSettings):
  """Common class to all other Base Setting Classes
  - model_config: set to be available to be deployed in PaaS
  Args:
    BaseSettings (_type_): _description_
  """
  
  model_config = SettingsConfigDict(
    **_COMMON_CONFIG
  )