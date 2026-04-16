from typing import TypedDict
from core.metadata.fastapi_metadata import _SERVER_DESCRIPTIONS, _VISIBLE_SERVERS
from core.setting.common_settings import AppEnvironment, load_commonbasesettings
from core.setting.fastapi_settings import FastAPIBaseSettings

class ServerEntry(TypedDict):
  url: str
  description: str

def get_servers(fastapi_settings: FastAPIBaseSettings) -> list[ServerEntry]:
  """List of servers to be visible in current environment.
  In PRD, no other server is visible.

  - url    : Injected from Environment Variable (Settings)
  - description : Assembled from Metadata (Metadata)
  """
  
  current_env = load_commonbasesettings().app_environment
  visible_envs = _VISIBLE_SERVERS.get(current_env, [current_env])
  servers: list[ServerEntry] = []
  for env in visible_envs:
    url = ""
    match env:
      case AppEnvironment.DEV:
        url = fastapi_settings.server_url_dev
      case AppEnvironment.STG:
        url = fastapi_settings.server_url_stg
      case AppEnvironment.PRD:
        url = fastapi_settings.server_url_prd
    if url is None:
      continue
    description = _SERVER_DESCRIPTIONS[env]
    if env == current_env:
      description += " (now)"
    servers.append({"url": url, "description": description})
  return servers


