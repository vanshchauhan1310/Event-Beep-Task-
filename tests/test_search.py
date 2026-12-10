from jobfeed.feed import search

JOBS = [
    {"id": "1", "company": "Acme", "title": "Data Analyst", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "https://x/1"},
    {"id": "2", "company": "Acme", "title": "DATA ANALYST", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "https://x/1?utm_source=feed"},
    {"id": "3", "company": "Kite", "title": "Business Analyst", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-20", "url": "https://x/3"},
    {"id": "4", "company": "Orbit", "title": "Data Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-25", "url": "https://x/4"},
    {"id": "5", "company": "Lotus", "title": "Backend Engineer", "city": "bangalore", "experience": "Internship", "posted_on": "2026-11-15", "url": "https://x/5"},
]

def ids(results):
    return [j["id"] for j in results]

def test_city_and_role_filter_newest_first():
    assert ids(search(JOBS, city="Pune", role_contains="analyst")) == ["3", "1"]

def test_city_matches_any_case_or_alias():
    assert ids(search(JOBS, city="BENGALURU")) == ids(search(JOBS, city="Bangalore")) == ["5"]

def test_fresher_only_false_includes_experienced_posts():
    assert ids(search(JOBS, city="pune", role_contains="data", fresher_only=False)) == ["4", "1"]

def test_empty_filters_are_ignored():
    assert ids(search(JOBS, city="", role_contains=" ")) == ["3", "5", "1"]
