
"""Defines how the FastAPI system behaves.
These are technical decisions fixed by the architect.
Not environment-dependent — never injected via .env."""

from typing import Any
from fastapi.responses import JSONResponse
from fastapi.routing import generate_unique_id


# ── 1. Define Types ──────────────────────────────────────────
from typing import TypedDict, Callable

class FastAPIConfigDict(TypedDict, total=False):
  openapi_url:                    str | None
  docs_url:                       str | None
  redoc_url:                      str | None
  swagger_ui_oauth2_redirect_url: str
  swagger_ui_init_oauth:          dict[str, Any] | None
  swagger_ui_parameters:          dict[str, Any] | None
  default_response_class:         type
  redirect_slashes:               bool
  include_in_schema:              bool
  separate_input_output_schemas:  bool
  strict_content_type:            bool
  generate_unique_id_function:    Callable
  responses:                      dict | None
  callbacks:                      list | None
  webhooks:                       Any


# ── 2. Actual Configuration Values ──────────────────────────────
FASTAPI_CONFIG: FastAPIConfigDict = {
    # OpenAPI Documents' Paths
    "openapi_url":                    "/api/v1/openapi.json",
    "docs_url":                       "/docs",
    "redoc_url":                      "/redoc",
    "swagger_ui_oauth2_redirect_url": "/docs/oauth2-redirect",

    # Swagger UI
    "swagger_ui_init_oauth":   None,
    "swagger_ui_parameters": {
        "deepLinking":            True,
        "displayRequestDuration": True,
        "docExpansion":           "none",
        "operationsSorter":       "alpha",
        "syntaxHighlight.theme":  "monokai",
    },

    # Response
    "default_response_class":        JSONResponse,
    "redirect_slashes":              True,
    "include_in_schema":             True,
    "separate_input_output_schemas": True,
    "strict_content_type":           True,

    # ID Generation
    "generate_unique_id_function":   generate_unique_id,

    # Global Response
    "responses": {
        401: {"description": "Unauthorized"},
        403: {"description": "Forbidden"},
        422: {"description": "Validation Error"},
        500: {"description": "Internal Server Error"},
    },

    "callbacks": None,
    "webhooks":  None,
}