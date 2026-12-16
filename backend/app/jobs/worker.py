"""One worker loop inside the FastAPI process. It runs one job at a time: one GPU, one quota."""
import asyncio
import logging
import time

from pymongo.errors import PyMongoError

from app.jobs import queue
from app.journals import analysis
from app.llm.errors import InvalidOutput, describe_error

log = logging.getLogger("clarity")

POLL_SECONDS = 2

# kind → (function that does the work, function that mirrors the status onto the entry/insight)
HANDLERS = {
    "analyze_entry": (analysis.run, analysis.set_status),
}


async def process(job: dict) -> None:
    run, set_status = HANDLERS[job["kind"]]
    started = time.perf_counter()
    await set_status(job["ref_id"], "running", None)
    try:
        await run(job)
    except Exception as exc:  # any failure becomes a retry or a clear 'failed', never a crash
        error = describe_error(exc)
        status = await queue.retry_or_fail(job, error, retryable=not isinstance(exc, InvalidOutput))
        await set_status(job["ref_id"], status, error if status == "failed" else None)
        log.warning(
            "[worker] job %s %s attempt %d failed (%s) -> %s",
            job["_id"], job["kind"], job["attempts"], exc.__class__.__name__, status,
        )
        return
    await queue.finish(job)
    log.info("[worker] job %s %s done in %.1fs", job["_id"], job["kind"], time.perf_counter() - started)


async def run_worker() -> None:
    stuck = await queue.requeue_stuck()
    log.info("[worker] started; re-queued %d interrupted job(s)", stuck)
    while True:  # stopped by task.cancel() in the app's lifespan
        try:
            job = await queue.claim_next()
            if job is None:
                await asyncio.sleep(POLL_SECONDS)
                continue
            await process(job)
        except PyMongoError as exc:
            log.warning("[worker] MongoDB error (%s); retrying in 5 s", exc.__class__.__name__)
            await asyncio.sleep(5)
