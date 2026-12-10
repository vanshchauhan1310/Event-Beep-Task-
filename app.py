"""HTTP API for the job feed.  Run: python -m uvicorn app:app --reload

GET /jobs?city=Pune&q=analyst  ->  JSON list of fresher posts, newest first.
GET /                          ->  mobile page (web/index.html) that uses /jobs.
"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from jobfeed.feed import load, search

JOBS = load()  # read the file once at startup, not on every request
PAGE = Path(__file__).resolve().parent / "web" / "index.html"

app = FastAPI(title="Fresher job feed")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])  # callable from any web page


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(PAGE)


@app.get("/jobs")
def jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    """city: any spelling ("pune", "Bangalore"). q: text in the job title. Newest first."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
