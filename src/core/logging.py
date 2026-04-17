# src/core/logging.py

import logging
import logging.handlers
import sys
import os
from pathlib import Path
from typing import Any


import structlog
from structlog.types import EventDict, WrappedLogger

from core.config.logging_configs import LOGGING_CONFIG
from core.setting import common_settings, logging_settings
from core.setting.common_settings import AppEnvironment
from core.config.logging_configs import LoggingConfigDict

# ════════════════════════════════════════════════
# 상수 설정
# ════════════════════════════════════════════════

APP_NAME = common_settings.app_name
APP_ENVIRONMENT = common_settings.app_environment
LOG_LEVEL = logging_settings.level
LOG_FORMAT = logging_settings.format
LOG_SAVE_DIR = logging_settings.save_dir

# ════════════════════════════════════════════════
# Custom Processor — Sensitive Info Masking
# ════════════════════════════════════════════════

def mask_sensitive_fields(
    logger: WrappedLogger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """Mask Sensitive Information Automatically"""
    for key in list(event_dict.keys()):
        if key.lower() in LOGGING_CONFIG.get("sensitive_keys",{}):
            event_dict[key] = "***MASKED***"
    return event_dict


# ════════════════════════════════════════════════
# Custom Processor — Inject Service Metadata
# ════════════════════════════════════════════════

def add_service_context(
    logger: WrappedLogger,
    method_name: str,
    event_dict: EventDict,
) -> EventDict:
    """Add Service Context to All Logs"""
    event_dict.setdefault("service", APP_NAME)
    event_dict.setdefault("env", APP_ENVIRONMENT)
    return event_dict


# ════════════════════════════════════════════════
# structlog Shared Processor Chain
# ════════════════════════════════════════════════

SHARED_PROCESSORS: list[Any] = [
    # 1. Add Log Call Locaion Info(File Name, Line Number)
    structlog.stdlib.add_log_level,
    structlog.stdlib.add_logger_name,
    structlog.stdlib.ExtraAdder(),

    # 2. Timestamp (ISO 8601)
    structlog.processors.TimeStamper(fmt="iso", utc=True),

    # 3. Stack Trace Formatting
    structlog.processors.StackInfoRenderer(),
    structlog.dev.set_exc_info,

    # 4. Custom Processors
    add_service_context,
    mask_sensitive_fields,
]


# ════════════════════════════════════════════════
# Set Renderer by Environment
# ════════════════════════════════════════════════

def _get_renderer() -> Any:
    """Set Output Format by Environment"""
    match APP_ENVIRONMENT:
      case AppEnvironment.DEV:
        # DEV -> Colorful Readable Console
        return structlog.dev.ConsoleRenderer(
            colors=True,
            exception_formatter=structlog.dev.plain_traceback,
        )
      case _:
        # STG or PRD -> Json Structured Log
        return structlog.processors.JSONRenderer()


# ════════════════════════════════════════════════
# Set File Handler (Rotating)
# ════════════════════════════════════════════════

def _setup_file_handlers() -> list[logging.Handler]:
    """Configure Log File Handler"""
    handlers = []
    LOG_SAVE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. All Logs (10MB × 5)
    app_handler = logging.handlers.RotatingFileHandler(
        filename=LOG_SAVE_DIR / f"{APP_NAME}.log",
        maxBytes=10 * 1024 * 1024,   # 10MB
        backupCount=10,
        encoding="utf-8",
    )
    app_handler.setLevel(logging.DEBUG)
    handlers.append(app_handler)

    # 2. Separate Logs for ERROR
    error_handler = logging.handlers.RotatingFileHandler(
        filename=LOG_SAVE_DIR / f"{APP_NAME}.error.log",
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    handlers.append(error_handler)

    return handlers


# ════════════════════════════════════════════════
# Main Setup
# ════════════════════════════════════════════════

def setup_logging() -> None:
    """
    Initialize Application Logging
    Call in Lifecycle
    """
    # stdlib logging 
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, LOG_LEVEL, logging.INFO))

    # Initialize existing handler
    root_logger.handlers.clear()

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, LOG_LEVEL))
    root_logger.addHandler(console_handler)

    # File Handler ONLY in STG and PRD
    if APP_ENVIRONMENT != AppEnvironment.DEV:
        for handler in _setup_file_handlers():
            root_logger.addHandler(handler)

    # Limit External Library Logs
    for noisy_logger in LOGGING_CONFIG.get("noisy_loggers",{}):
      match APP_ENVIRONMENT:
        case AppEnvironment.DEV:
          continue
        case _:
          logging.getLogger(noisy_logger).setLevel(logging.WARNING)

    # ── structlog config ──────────────────────────
    structlog.configure(
        processors=[
            *SHARED_PROCESSORS,
            # Connect through stdlib (Go through Handler Chain)
            structlog.stdlib.ProcessorFormatter.wrap_for_formatter,
        ],
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )

    # Connect structlog Renderer to stdlib formatter
    formatter = structlog.stdlib.ProcessorFormatter(
        processors=[
            structlog.stdlib.ProcessorFormatter.remove_processors_meta,
            _get_renderer(),
        ],
        foreign_pre_chain=SHARED_PROCESSORS,
    )

    for handler in root_logger.handlers:
        handler.setFormatter(formatter)


# ════════════════════════════════════════════════
# public API — get_logger
# ════════════════════════════════════════════════

def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """
    Return Logger by Module

    Usage:
        from src.core.logging import get_logger
        logger = get_logger(__name__)
        logger.info("agent started", agent_id="abc", task="summarize")
    """
    return structlog.get_logger(name)


# ════════════════════════════════════════════════
# Utility for Context Binding
# ════════════════════════════════════════════════

def bind_request_context(
    trace_id: str,
    user_id: str | None = None,
    **kwargs: Any,
) -> structlog.stdlib.BoundLogger:
    """
    Return Logger Binding Request Context
    Include trace_id, user_id in all subsequent logs

    Usage:
        log = bind_request_context(trace_id=req_id, user_id=user.id)
        log.info("processing request")
    """
    return structlog.get_logger().bind(
        trace_id=trace_id,
        user_id=user_id,
        **kwargs,
    )