from typing import TypedDict


class LoggingConfigDict(TypedDict, total=False):
  sensitive_keys : set[str]
  
LOGGING_CONFIG : LoggingConfigDict = {
  "sensitive_keys" : {"password", "token", "api_key", "secret", "authorization"}
}