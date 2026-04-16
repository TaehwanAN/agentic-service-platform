"""Sets metadata of FastAPI class"""


from importlib.metadata import version

# VERSION: The version of pyproject.toml
VERSION : str = version("standard-fastapi-platform")

# OPENAPI_URL: The URL where the OpenAPI schema will be served from. If you set it to None, no OpenAPI schema will be served publicly, and the default automatic endpoints /docs and /redoc will also be disabled.
OPENAPI_URL : str ="/api/v1/openapi.json"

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