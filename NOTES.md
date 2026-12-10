# Notes
- **Broke:** `normalize_city` looked up aliases without lowercasing ("Bangalore" stayed). `min_years` took the *last* number, so "0-2 yrs" counted as 2 and real fresher posts vanished (`/jobs?city=Pune&q=analyst` would return nothing). `dedupe` compared raw strings, so case, alias and `?utm_source` copies survived.
- **Also broke (no test for it):** `fresher_feed` deduped *before* filtering, so an older non-fresher post with the same company+title+city hid 12 fresher posts (e.g. J110). Now it filters first, then dedupes.
- **Changed:** lowercase alias lookup; `min()` of the numbers; dedupe on lowercased company+title+normalised city, or on the URL with `utm_*`/`fbclid`/`gclid` stripped; `load()` reads UTF-8 from a path relative to the package.
- **Added (backend track):** `search()` in `feed.py` (city in any spelling/alias, case-insensitive title match, newest first, empty filters ignored) and FastAPI `GET /jobs?city=&q=` in `app.py`. New tests in `tests/test_search.py` and `tests/test_api.py`; the original tests are untouched.
- **Extra:** `web/index.html`, a small mobile page served at `/`. It only calls `/jobs`, so no cleaning logic is duplicated in JavaScript.
- **Threw away:** 48 duplicate fresher posts (18 were `?utm_source` copies), keeping the first copy of each. Also 101 posts needing 2+ years.
- **Kept on purpose:** 17 "Senior …" titles marked Fresher/Internship. The data looks wrong, but freshers are defined by `experience`, so I flagged them here instead of guessing from titles.
- **Run:** `pip install -r requirements.txt pytest httpx`, then `python -m pytest -q` (11 pass) and `python -m uvicorn app:app --reload`.
- **Live (Render free tier, first load after idle can take ~1 min):** page https://event-beep-task.onrender.com/ · API https://event-beep-task.onrender.com/jobs?city=Pune&q=analyst · docs `/docs`.
