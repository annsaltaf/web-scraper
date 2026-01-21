from __future__ import annotations

from typing import Dict, List

from .vendors.amazon import search_jobs as search_amazon
from .vendors.meta import search_jobs as search_meta
from .vendors.walmart import search_jobs as search_walmart


def search_all_companies(query: str, limit_per_company: int = 15) -> List[Dict[str, str]]:
    query = (query or "").strip()
    if not query:
        return []

    results: List[Dict[str, str]] = []

    for company, fn in (
        ("Amazon", search_amazon),
        ("Meta", search_meta),
        ("Walmart", search_walmart),
    ):
        try:
            rows = fn(query, limit=limit_per_company)
            for r in rows:
                r.setdefault("company", company)
            results.extend(rows)
        except Exception as e:
            results.append(
                {
                    "company": company,
                    "title": f"Error fetching {company}: {e}",
                    "url": "",
                    "location": "",
                    "job_type": "",
                    "requirements": "",
                }
            )

    # Simple de-duplication by (company, title, url)
    seen = set()
    deduped: List[Dict[str, str]] = []
    for r in results:
        key = (r.get("company", ""), r.get("title", ""), r.get("url", ""))
        if key in seen:
            continue
        seen.add(key)
        deduped.append(r)
    return deduped
