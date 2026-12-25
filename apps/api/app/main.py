import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.core.exception_handlers import register_exception_handlers
from app.db.session import engine
from app.routers.auth import router as auth_router
from app.routers.voice_profile import router as voice_profile_router

ALLOWED_ORIGINS = ["http://localhost:3000", "http://127.0.0.1:3000", "app://-"]

app = FastAPI()

register_exception_handlers(app)

app.include_router(auth_router)
app.include_router(voice_profile_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def get_health():
    if engine is None:
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "database": {"status": "not_configured"}},
        )

    try:
        start = time.perf_counter()
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

            latency_ms = round((time.perf_counter() - start) * 1000, 2)

        return JSONResponse(
            content={
                "status": "ok",
                "database": {"status": "ok", "latency_ms": latency_ms},
            }
        )

    except Exception:
        return JSONResponse(
            status_code=503,
            content={"status": "degraded", "database": {"status": "error"}},
        )
