from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import settings
from app.database.session import engine

app = FastAPI(
    title=settings.app_name,
    description="India-first, global-ready document printing SaaS platform.",
    version="0.1.0",
    openapi_url=f"{settings.api_v1_prefix}/openapi.json",
    docs_url=f"{settings.api_v1_prefix}/docs",
    redoc_url=f"{settings.api_v1_prefix}/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
)


@app.get(f"{settings.api_v1_prefix}/health/live", tags=["Health"], summary="Check API process liveness")
async def liveness() -> dict[str, object]:
    return {"success": True, "data": {"status": "ALIVE"}, "request_id": None}


@app.get(f"{settings.api_v1_prefix}/health/ready", tags=["Health"], summary="Check service dependencies")
async def readiness() -> JSONResponse:
    database_ready = False
    redis_ready = False

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        database_ready = True
    except SQLAlchemyError:
        database_ready = False

    try:
        client = Redis.from_url(settings.redis_url, socket_connect_timeout=2, socket_timeout=2)
        redis_ready = bool(client.ping())
        client.close()
    except RedisError:
        redis_ready = False

    ready = database_ready and redis_ready
    return JSONResponse(
        status_code=200 if ready else 503,
        content={
            "success": ready,
            "data": {
                "status": "READY" if ready else "NOT_READY",
                "database": "CONNECTED" if database_ready else "UNAVAILABLE",
                "redis": "CONNECTED" if redis_ready else "UNAVAILABLE",
            },
            "request_id": None,
        },
    )
