import time

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app.api.auth import router as auth_router
from app.api.exception_handlers import register_exception_handlers
from app.db.session import engine

app = FastAPI()

register_exception_handlers(app)
app.include_router(auth_router)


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
