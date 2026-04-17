from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from core.logging import setup_logging, get_logger
from core.setting import common_settings

# Logger ONLY used in lifespan
logger = get_logger(__name__)

# ════════════════════════════════════════════════
# Resource Initializers
# ════════════════════════════════════════════════
async def _init_database(app: FastAPI) -> None:
  pass
  # from infrastructure.database import Database
  # db = Database()
  # await db.connect()
  # app.state.db = db
  # logger.info("database connected", pool_size=db.pool_size)


async def _init_redis(app: FastAPI) -> None:
  pass
  # from infrastructure.redis_client import RedisClient
  # redis = RedisClient()
  # await redis.connect()
  # app.state.redis = redis
  # logger.info("redis connected", host=redis.host)


async def _init_agent_pool(app: FastAPI) -> None:
  pass
  # from agents.pool import AgentPool
  # pool = AgentPool(
  #     db=app.state.db,
  #     redis=app.state.redis,
  # )
  # await pool.warm_up()
  # app.state.agent_pool = pool
  # logger.info("agent pool ready", size=pool.size)
  
# ════════════════════════════════════════════════
# Resource Cleanup (Reversed Order)
# ════════════════════════════════════════════════
async def _shutdown_agent_pool(app: FastAPI) -> None:
  if pool := getattr(app.state, "agent_pool", None):
    await pool.shutdown()
    logger.info("agent pool shutdown")


async def _shutdown_redis(app: FastAPI) -> None:
  if redis := getattr(app.state, "redis", None):
    await redis.disconnect()
    logger.info("redis disconnected")


async def _shutdown_database(app: FastAPI) -> None:
  if db := getattr(app.state, "db", None):
    await db.disconnect()
    logger.info("database disconnected")

# ════════════════════════════════════════════════
# lifespan
# ════════════════════════════════════════════════

@asynccontextmanager
async def fastapi_lifespan(app: FastAPI) -> AsyncIterator[None]:
  """
  FastAPI application lifecycle manager.

  Startup  Order: logging → db → redis → agent_pool
  Shutdown Order: agent_pool → redis → db 
  """

  # ── STARTUP ──────────────────────────────────
  # 1. set up logging - all the subsequential process will depend on it
  setup_logging()
  logger.info(
      "platform starting up",
      app=common_settings.app_name,
      env=common_settings.app_environment,
  )

  # 2. Initialize reources
  startup_steps = [
      _init_database,
      _init_redis,
      _init_agent_pool,
  ]
  initialized = []

  try:
    for step in startup_steps:
      await step(app)
      initialized.append(step)

  except Exception as e:
    logger.error("startup failed", step=step.__name__, error=str(e))

    shutdown_map = {
      _init_database:   _shutdown_database,
      _init_redis:      _shutdown_redis,
      _init_agent_pool: _shutdown_agent_pool,
    }
    for done in reversed(initialized):
      try:
        await shutdown_map[done](app)
      except Exception as cleanup_err:
        logger.warning(
            "cleanup failed during startup rollback",
            step=done.__name__,
            error=str(cleanup_err),
        )
    raise  # Stop Server Startup

  logger.info("platform ready")

  # ── YIELD (Server Running) ──────────────────────
  yield

  # ── SHUTDOWN ─────────────────────────────────
  logger.info("platform shutting down")

  shutdown_steps = [
      _shutdown_agent_pool,
      _shutdown_redis,
      _shutdown_database,
  ]
  errors: list[str] = []

  for step in shutdown_steps:
    try:
      await step(app)
    except Exception as e:
      errors.append(f"{step.__name__}: {e}")
      logger.error("shutdown step failed", step=step.__name__, error=str(e))

  if errors:
    logger.warning("shutdown completed with errors", count=len(errors))
  else:
    logger.info("platform shutdown complete")