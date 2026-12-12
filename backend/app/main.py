import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app import db

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup (before the first request) and once at shutdown.
    await db.connect()
    yield
    await db.close()


app = FastAPI(title="Clarity Journal API", lifespan=lifespan)


@app.get("/api/health")
async def health():
    if await db.ping():
        return {"status": "ok", "db": "ok"}
    return JSONResponse(status_code=503, content={"status": "degraded", "db": "error"})
