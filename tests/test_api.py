import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")  # needed by TestClient; skip instead of failing if not installed

from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_jobs_filters_by_city_and_query():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    jobs = r.json()
    assert jobs and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in jobs)

def test_jobs_newest_first():
    dates = [j["posted_on"] for j in client.get("/jobs").json()]
    assert dates == sorted(dates, reverse=True)

def test_home_serves_the_page():
    r = client.get("/")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"]

def test_jobs_unknown_city_is_empty_list():
    r = client.get("/jobs", params={"city": "Atlantis"})
    assert r.status_code == 200 and r.json() == []
