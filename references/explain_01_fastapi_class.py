from fastapi import FastAPI
from fastapi.datastructures import Default
from fastapi.responses import JSONResponse
from fastapi.utils import generate_unique_id
from importlib.metadata import version, PackageNotFoundError

from references.core.servers import get_servers

app = FastAPI(
  debug=False,
  # routes: Is used when the list of routes should be defined at the time of the app creation.
  routes=None,
  title="[title]\tTeoFastAPI-APP",
  summary="[summary]\tTeo Company's Agentic Service Platform",
  # desctiprion: A description of the API. Supports Markdown. It will be added to the generated OpenAPI
  description="""[Description]\nChimichangApp API helps you do awesome stuff. 🚀\n ## Items\nYou can **read items**.\n## Users\nYou will be able to:\n* **Create users** (_not implemented_).\n* **Read users** (_not implemented_).""",
  # version: This is the version of your application, not the version of the OpenAPI specification nor the version of FastAPI being used.
  # Bring the version from pyproject.toml with the name of project
  version=version("fastapi-standard-platform"),
  # openapi_url: To control version, "/api/v1/openapi.json"
  openapi_url="/openapi.json",
  openapi_tags=None,
  servers=get_servers(),
  root_path="/api/v1",
  root_path_in_servers=False,
  # dependencies: A list of global dependencies, they will be applied to each path operation, including in sub-routers.
  dependencies=None,
  default_response_class=Default(JSONResponse),
  redirect_slashes=True,
  docs_url="/docs",
  redoc_url="/redoc",
  swagger_ui_oauth2_redirect_url="/docs/oauth2-redirect",
  swagger_ui_init_oauth=None,
  middleware=None,
  exception_handlers=None,
  on_startup=None,
  on_shutdown=None,
  lifespan=None,
  terms_of_service=None,
  contact=None,
  license_info=None,
  openapi_prefix="",
  responses=None,
  callbacks=None,
  webhooks=None,
  deprecated=None,
  include_in_schema=True,
  swagger_ui_parameters=None,
  generate_unique_id_function=Default(generate_unique_id),
  separate_input_output_schemas=True,
  openapi_external_docs=None,
  strict_content_type=True,
)