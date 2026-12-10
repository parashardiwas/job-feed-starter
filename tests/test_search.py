import asyncio
import json

import pytest

from jobfeed.feed import dedupe, fresher_feed, load, min_years, search


SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme Labs",
        "city": "Pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1",
    },
    {
        "id": "2",
        "title": "DATA ANALYST",
        "company": "Acme Labs",
        "city": "pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1?utm_source=feed",
    },
    {
        "id": "3",
        "title": "Senior Data Analyst",
        "company": "Beta Corp",
        "city": "bangalore",
        "experience": "3-5 years",
        "posted_on": "2026-11-25",
        "url": "https://x/3",
    },
    {
        "id": "4",
        "title": "Junior Business Analyst",
        "company": "Gamma Tech",
        "city": "Bengaluru",
        "experience": "1-3 years",
        "posted_on": "2026-11-20",
        "url": "https://x/4",
    },
    {
        "id": "5",
        "title": "Backend Intern",
        "company": "Delta AI",
        "city": "PUNE",
        "experience": "Internship",
        "posted_on": "2026-11-22",
        "url": "https://x/5",
    },
]


def _asgi_get(app, path, query_string=""):
    async def run():
        messages = []

        async def receive():
            return {"type": "http.request", "body": b"", "more_body": False}

        async def send(message):
            messages.append(message)

        scope = {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "GET",
            "scheme": "http",
            "path": path,
            "raw_path": path.encode(),
            "query_string": query_string.encode(),
            "headers": [],
            "client": ("127.0.0.1", 0),
            "server": ("testserver", 80),
        }
        await app(scope, receive, send)
        start = next(m for m in messages if m["type"] == "http.response.start")
        body = b"".join(m.get("body", b"") for m in messages if m["type"] == "http.response.body")
        return start["status"], json.loads(body)

    return asyncio.run(run())


def test_search_sorts_newest_first_and_defaults_to_fresher_only():
    res = search(SAMPLE_JOBS)
    assert [j["id"] for j in res] == ["5", "4", "1"]
    assert all(j["city"] in {"Pune", "Bengaluru"} for j in res)


def test_search_filters_by_city_alias_and_role_case_insensitively():
    res = search(SAMPLE_JOBS, city="bangalore", role_contains="analyst")
    assert [j["id"] for j in res] == ["4"]
    assert res[0]["city"] == "Bengaluru"

    all_exp = search(SAMPLE_JOBS, city="Bengaluru", role_contains="ANALYST", fresher_only=False)
    assert [j["id"] for j in all_exp] == ["3", "4"]


def test_search_edge_cases():
    assert search([]) == []
    assert search(SAMPLE_JOBS, city="Chennai") == []
    assert search(SAMPLE_JOBS, city="  ", role_contains="") == search(SAMPLE_JOBS)
    assert [j["id"] for j in search(iter(SAMPLE_JOBS), city="Pune")] == ["5", "1"]
    assert min_years(0) == 0
    assert min_years(None) is None
    assert len(dedupe([
        {"company": "Acme", "title": "Analyst", "city": "Bangalore"},
        {"company": "Acme", "title": "Analyst", "city": "Bengaluru"},
    ])) == 1


def test_fresher_feed_and_search_agree_on_dataset():
    jobs = load()
    feed = fresher_feed(jobs)
    searched = search(jobs)
    assert len(searched) == len(feed)
    dates = [j["posted_on"] for j in searched]
    assert dates == sorted(dates, reverse=True)


def test_http_jobs_endpoint():
    pytest.importorskip("fastapi")
    from app import app

    status, data = _asgi_get(app, "/jobs", "city=Pune&q=analyst")
    assert status == 200
    assert len(data) >= 1
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)
    dates = [j["posted_on"] for j in data]
    assert dates == sorted(dates, reverse=True)

    status_health, health = _asgi_get(app, "/health")
    assert status_health == 200
    assert health == {"status": "ok"}
