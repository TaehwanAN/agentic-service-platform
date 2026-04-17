"""Setting:
Extracts Environment Level Values from .env or system environment that will be different by environments.
DevOps team's responsibility.
Use Pydantic Settings."""

from core.setting.common_settings import CommonBaseSettings
from core.setting.database_settings import DatabaseBaseSettings
from core.setting.fastapi_settings import FastAPIBaseSettings
from core.setting.logging_settings import LoggingBaseSettings

common_settings = CommonBaseSettings()
fastapi_settings = FastAPIBaseSettings()
logging_settings = LoggingBaseSettings()
database_settings = DatabaseBaseSettings()

# core/settings/__init__.py — export만
from core.setting import (
    common_settings,
    fastapi_settings,
    logging_settings,
    database_settings,
    # security_settings,
)

__all__ = [
    "common_settings",
    "fastapi_settings",
    "logging_settings",
    "database_settings",
    # "security_settings",
]