from fastapi import FastAPI

app = FastAPI(title="Clarity Journal API")


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok"}
