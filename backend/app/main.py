from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="PrintFlow API",
    description="India-first, global-ready document printing SaaS platform.",
    version="0.1.0",
    openapi_url="/api/v1/openapi.json",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "Idempotency-Key", "X-Request-ID"],
)


@app.get("/api/v1/health/live", tags=["Health"], summary="Check API process liveness")
async def liveness() -> dict[str, object]:
    return {
        "success": True,
        "data": {"status": "ALIVE"},
        "request_id": None,
    }
