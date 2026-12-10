"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def _norm_text(value):
    return " ".join(str(value or "").split()).lower()

def normalize_city(city):
    c = " ".join(str(city or "").split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if experience is None:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (_norm_text(j.get("company")), _norm_text(j.get("title")), normalize_city(j.get("city")).lower())
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _clean_jobs(jobs, fresher_only=True):
    return [
        dict(j, city=normalize_city(j.get("city")))
        for j in dedupe(jobs)
        if not fresher_only or is_fresher(j)
    ]

def fresher_feed(jobs):
    return _clean_jobs(jobs, fresher_only=True)

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter cleaned jobs by fresher status, city, and role substring, sorted newest first."""
    target_city = normalize_city(city) if city and city.strip() else None
    query = _norm_text(role_contains) if role_contains and role_contains.strip() else None

    results = [
        j
        for j in _clean_jobs(jobs, fresher_only=fresher_only)
        if (not target_city or j["city"] == target_city)
        and (not query or query in _norm_text(j.get("title")))
    ]
    results.sort(key=lambda j: str(j.get("posted_on") or ""), reverse=True)
    return results
