from pathlib import Path
from typing import Any

TITLE: str | None = "Teo Agentic Service Platform"
SUMMARY: str | None = "[SUMMARY] Purpose of this APIs"
_DESCRIPTION_PATH = Path(__file__).parent / "fastapi_metadata_description.md"
DESCRIPTION: str | None = _DESCRIPTION_PATH.read_text(encoding="utf-8") if _DESCRIPTION_PATH.exists() else "[DESCRIPTION NOT FOUND]"

# VERSION: The version of pyproject.toml
VERSION : str = "0.0.1"

# OPENAPI_TAGS: A list of tags used by OpenAPI, these are the same tags you can set in the path operations, like: @app.get("/users/", tags=["users"]) @app.get("/items/", tags=["items"]). The order of the tags can be used to specify the order shown in tools like Swagger UI, used in the automatic path /docs.
OPENAPI_TAGS : list[dict]=[
  {
    "name": "users",
    "description": "Operations with users. The **login** logic is also here.",
  },
  {
    "name": "items",
    "description": "Manage items. So _fancy_ they have their own docs.",
    "externalDocs": {
      "description": "Items external docs",
      "url": "https://fastapi.tiangolo.com/",
    },
  },
]

# This field allows you to provide additional external documentation links.
OPENAPI_EXTERNAL_DOCS : dict[str, Any] | None = {
  "description": "Product Catalog",
  "url" : "https://example.com/product-catalog"
}

# _SERVER_DESCRIPTIONS: An optional string describing the host designated by the URL. CommonMark syntax MAY be used for rich text representation.
_SERVER_DESCRIPTIONS: dict[str, str] = {
  "DEV": "Local Development Server",
  "STG": "Staging Environment",
  "PRD": "Production Environment",
}

# _VISIBLE_SERVERS
_VISIBLE_SERVERS: dict[str, list[str]] = {
  "DEV": ["DEV", "STG", "PRD"],
  "STG": ["STG", "PRD"],
  "PRD": ["PRD"],
}

# A dictionary with the contact information for the exposed API.
CONTACT : dict[str, str | Any] | None = {
  "name": "Teo An",
  "email" : "teo.an@example.com",
  "phone" : "+52 12345678"
}

FASTAPI_METADATA: dict = {
    "title":                 TITLE,
    "summary":               SUMMARY,
    "description":           DESCRIPTION,
    "version":               VERSION,
    "contact":               CONTACT,
    "openapi_tags":          OPENAPI_TAGS,
    "openapi_external_docs": OPENAPI_EXTERNAL_DOCS,
}