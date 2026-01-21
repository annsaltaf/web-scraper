from __future__ import annotations

import html
from typing import Dict, List
import re

import requests


AMAZON_SEARCH_URL = "https://www.amazon.jobs/en/search.json"
AMAZON_BASE = "https://www.amazon.jobs"


def _clean_html_breaks(text: str | None) -> str:
    if not text:
        return ""
    # Convert <br/> to newlines, then strip HTML entities
    t = text.replace("<br/>", "\n").replace("<br>", "\n").replace("<br />", "\n")
    return html.unescape(t)


def search_jobs(query: str, *, limit: int = 25) -> List[Dict[str, str]]:
    # Amazon exposes a JSON search endpoint that doesn't require auth
    params = {
        "query": query,
        "result_limit": max(1, min(limit, 50)),
        "offset": 0,
    }
    r = requests.get(AMAZON_SEARCH_URL, params=params, timeout=20)
    r.raise_for_status()
    data = r.json()
    jobs = data.get("jobs", [])

    results: List[Dict[str, str]] = []
    # Token-based contains match; if no matches, fall back to top results
    tokens = [t for t in re.split(r"\W+", query.lower()) if t]
    matched: List[Dict[str, str]] = []
    fallback: List[Dict[str, str]] = []
    for j in jobs:
        title = j.get("title", "").strip()
        job_path = j.get("job_path") or ""
        url = AMAZON_BASE + job_path if job_path else (j.get("url_next_step") or "")
        location = j.get("normalized_location") or j.get("location") or ""
        job_type = j.get("job_schedule_type") or ""
        req = _clean_html_breaks(j.get("basic_qualifications"))
        pref = _clean_html_breaks(j.get("preferred_qualifications"))
        requirements = req
        if pref:
            if requirements:
                requirements += "\nPreferred: " + pref
            else:
                requirements = "Preferred: " + pref

        row = {
            "company": "Amazon",
            "title": title,
            "url": url,
            "location": location,
            "job_type": job_type,
            "requirements": (requirements or "").strip(),
        }

        fallback.append(row)
        title_l = title.lower()
        if not tokens or any(t in title_l for t in tokens):
            matched.append(row)

        if len(fallback) >= limit:
            # stop early if API returns more than we need
            pass

    picked = matched or fallback
    return picked[:limit]
