from typing import TypedDict


class LoggingConfigDict(TypedDict, total=False):
  sensitive_keys : set[str]
  noisy_loggers : set[str]
  
LOGGING_CONFIG : LoggingConfigDict = {
  "sensitive_keys" : {"password", "token", "api_key", "secret", "authorization"},
  "noisy_loggers" : {"uvicorn.access","httpcore","httpx"}
}
