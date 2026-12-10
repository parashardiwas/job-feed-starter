"""FastAPI server exposing the fresher job feed search endpoint."""
import os
from pathlib import Path

from fastapi import FastAPI

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)

app = FastAPI(title="Job Feed API")


@app.get("/")
def root():
    return {"status": "ok", "endpoints": ["/jobs", "/health"]}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    """Return deduplicated jobs filtered by city and role substring, sorted newest first."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
