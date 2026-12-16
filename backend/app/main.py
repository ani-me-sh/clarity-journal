import asyncio
import logging
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app import db
from app.auth.routes import router as auth_router
from app.habits.routes import router as habits_router
from app.jobs.worker import run_worker
from app.journals.routes import router as entries_router

logging.basicConfig(level=logging.INFO, format="%(levelname)s:     %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup (before the first request) and once at shutdown.
    await db.connect()
    await db.ensure_indexes()
    worker = asyncio.create_task(run_worker())  # runs alongside request handling, same event loop
    yield
    worker.cancel()  # an interrupted job stays 'running' and is re-queued on the next start
    with suppress(asyncio.CancelledError):
        await worker
    await db.close()


app = FastAPI(title="Clarity Journal API", lifespan=lifespan)
app.include_router(auth_router)
app.include_router(habits_router)
app.include_router(entries_router)


@app.get("/api/health")
async def health():
    if await db.ping():
        return {"status": "ok", "db": "ok"}
    return JSONResponse(status_code=503, content={"status": "degraded", "db": "error"})
