from fastapi import FastAPI
from importlib.metadata import version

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
)

@app.get("/")
async def root():
  return {"message": "Hello World"}