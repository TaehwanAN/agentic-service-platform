# app/core/config.py
from pydantic_settings import BaseSettings

class AppSettings(BaseSettings):
    ENV: str = "development"  # .env에서 주입

settings = AppSettings()