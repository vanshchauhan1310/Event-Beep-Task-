"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

def load(path=DATA_FILE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())  # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

TRACKING_PARAMS = ("utm_", "fbclid", "gclid")

def clean_url(url):
    """Same link with tracking params (utm_*, fbclid, gclid) and #fragment removed."""
    p = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(p.query) if not k.lower().startswith(TRACKING_PARAMS)]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(query), ""))

def _norm(text):
    return " ".join(text.split()).lower()

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city (ignoring case,
    spacing and city aliases), or the same url once tracking params are stripped.
    Keeps the first copy."""
    seen, out = set(), []
    for j in jobs:
        keys = {("post", _norm(j["company"]), _norm(j["title"]), normalize_city(j["city"]))}
        if j.get("url"):
            keys.add(("url", clean_url(j["url"])))
        if seen.isdisjoint(keys):
            out.append(j)
        seen |= keys
    return out

def fresher_feed(jobs):
    """Fresher posts with clean cities, duplicates removed. Filter BEFORE dedupe,
    otherwise an earlier non-fresher repost can hide the fresher one."""
    return dedupe([dict(j, city=normalize_city(j["city"])) for j in jobs if is_fresher(j)])

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean, de-duplicated posts filtered by city (any case/alias) and by text in the
    title (case-insensitive), newest first. Empty filters are ignored."""
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = dedupe([dict(j, city=normalize_city(j["city"])) for j in jobs])
    if city and city.strip():
        wanted = normalize_city(city)
        results = [j for j in results if j["city"] == wanted]
    if role_contains and role_contains.strip():
        needle = _norm(role_contains)
        results = [j for j in results if needle in _norm(j["title"])]
    return sorted(results, key=lambda j: j.get("posted_on") or "", reverse=True)
