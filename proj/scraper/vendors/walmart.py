from __future__ import annotations

import re
from typing import Dict, List

try:
    from playwright.sync_api import sync_playwright
except Exception:  # pragma: no cover
    sync_playwright = None  # type: ignore


BASE = "https://careers.walmart.com"


def _extract_job_description_text(page) -> str:
    # Copy the full job description text as-is from known containers
    selectors = [
        "div.job-description",
        "section.job-description",
        "[data-automation-id='jobPostingDescription']",
        "[data-automation-id='jobDescription']",
        "section[data-automation-id*='escription']",
        "div[data-automation-id*='escription']",
    ]
    for sel in selectors:
        try:
            loc = page.locator(sel)
            if loc.count() > 0:
                txt = loc.first.inner_text(timeout=3000)
                txt = re.sub(r"\s+", " ", txt).strip()
                if txt:
                    return txt
        except Exception:
            pass
    # Fallback: join visible list items under main content
    try:
        items = page.locator("main li").all_text_contents()
        parts = [re.sub(r"\s+", " ", t).strip() for t in items if t and t.strip()]
        if parts:
            return "\n".join(parts[:100])
    except Exception:
        pass
    return ""


def _clean_bullets(texts: List[str]) -> str:
    cleaned: List[str] = []
    stop_phrases = [
        "equal opportunity",
        "eeo",
        "accommodation",
        "disability",
        "veteran",
        "privacy",
        "cookie",
        "terms",
        "e-verify",
        "pay transparency",
        "legal notice",
    ]
    for t in texts:
        t = re.sub(r"\s+", " ", t or "").strip()
        if not t:
            continue
        tl = t.lower()
        if any(p in tl for p in stop_phrases):
            continue
        if len(t) < 8 or len(t) > 400:
            continue
        if sum(1 for c in t if c.isalpha()) < 8:
            continue
        cleaned.append(t)
    return "\n".join(cleaned[:12])


def _extract_list_items_text(page) -> str:
    texts: List[str] = []
    # 1) Targeted container selectors (most reliable)
    candidates = [
        "section.job-description",
        "div.job-description",
        "[data-automation-id='jobPostingDescription']",
        "[data-automation-id='jobDescription']",
        "section[data-automation-id*='escription']",
        "div[data-automation-id*='escription']",
        # Avoid broad generic class*='description' to prevent location/culture promos
    ]
    for sel in candidates:
        try:
            items = page.locator(f"{sel} li").all_text_contents()
            for t in items:
                t = re.sub(r"\s+", " ", t).strip()
                if t:
                    texts.append(t)
            if texts:
                break
        except Exception:
            pass
    if texts:
        return _clean_bullets(texts)
    # 2) Headings-based fallback
    heading_snippets = [
        "minimum qualifications",
        "basic qualifications",
        "what you'll do",
        "responsibilities",
        "requirements",
    ]
    for snippet in heading_snippets:
        expr = (
            "xpath=//*[self::h2 or self::h3 or self::h4]"
            "[contains(translate(normalize-space(.), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '"
            + snippet
            + "')]"
        )
        h = page.locator(expr)
        if h.count() > 0:
            ul = h.nth(0).locator("xpath=following::*[self::ul][1]")
            if ul.count() > 0:
                for t in ul.locator("li").all_text_contents():
                    t = re.sub(r"\s+", " ", t).strip()
                    if t:
                        texts.append(t)
            if texts:
                break
    return _clean_bullets(texts)


def search_jobs(query: str, *, limit: int = 15) -> List[Dict[str, str]]:
    if sync_playwright is None:
        raise RuntimeError("playwright not installed. Run: pip install playwright && playwright install")

    url = f"{BASE}/results?q={query.replace(' ', '+')}"
    results: List[Dict[str, str]] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            )
        )
        # Block images/fonts/media to speed up
        def _route_block(route):
            if any(route.request.resource_type == t for t in ("image", "media", "font")):
                return route.abort()
            return route.continue_()
        context.route("**/*", _route_block)
        page = context.new_page()
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_timeout(1500)

        # Collect likely job links
        anchors = page.locator('a[href*="/us/jobs"]').element_handles()
        seen = set()
        links: List[str] = []
        for a in anchors:
            href = a.get_attribute("href") or ""
            if not href:
                continue
            if href.startswith("/"):
                href = BASE + href
            if "/us/jobs" not in href:
                continue
            if "apply" in href:
                continue
            if href in seen:
                continue
            seen.add(href)
            links.append(href)
            if len(links) >= max(5, limit):
                break

        for href in links[:limit]:
            try:
                page.goto(href, wait_until="domcontentloaded")
                page.wait_for_timeout(800)
                title = page.locator("h1").first.inner_text(timeout=3000).strip()
            except Exception:
                title = href
            location = ""
            job_type = ""
            try:
                # Employment type
                meta_text = page.locator("xpath=//*[self::dl or self::div][contains(., 'Employment') or contains(., 'Job Type') or contains(., 'Schedule')]").first.inner_text()
                if meta_text:
                    m = re.search(r"(Full[- ]?time|Part[- ]?time|Contract|Temporary|Internship|Seasonal)", meta_text, re.I)
                    if m:
                        job_type = m.group(1)
                # Location: find label node then its following sibling with value
                loc_label = page.locator("xpath=//*[contains(@class,'job-data__key')][normalize-space()='Location' or normalize-space()='Locations']")
                if loc_label.count() == 0:
                    # fallback: find any element containing 'Location' text as label
                    loc_label = page.locator("xpath=//*[self::dt or self::div][normalize-space()='Location' or normalize-space()='Locations']")
                if loc_label.count() > 0:
                    val = loc_label.nth(0).locator("xpath=following-sibling::*[1][contains(@class,'job-data__value') or self::dd]")
                    if val.count() > 0:
                        location = re.sub(r"\s+", " ", val.inner_text()).strip()
                # LD+JSON fallback for jobLocation
                if not location:
                    import json as _json
                    for i in range(page.locator("script[type='application/ld+json']").count()):
                        try:
                            raw = page.locator("script[type='application/ld+json']").nth(i).inner_text()
                            data = _json.loads(raw)
                            if isinstance(data, dict) and 'jobLocation' in data:
                                jl = data['jobLocation']
                                if isinstance(jl, list) and jl:
                                    jl = jl[0]
                                if isinstance(jl, dict):
                                    addr = jl.get('address') or {}
                                    locality = addr.get('addressLocality') or ''
                                    region = addr.get('addressRegion') or ''
                                    country = addr.get('addressCountry') or ''
                                    location = ", ".join([x for x in [locality, region, country] if x])
                                    if location:
                                        break
                        except Exception:
                            pass
            except Exception:
                pass
            # Copy the full description text as-is ("typewrite and paste it")
            requirements = ""
            try:
                requirements = _extract_job_description_text(page)
            except Exception:
                pass

            results.append(
                {
                    "company": "Walmart",
                    "title": title,
                    "url": href,
                    "location": location,
                    "job_type": job_type,
                    "requirements": requirements,
                }
            )

        try:
            page.close()
        except Exception:
            pass
        context.close()
        browser.close()

    # Keep organic: no extra filtering beyond the site query
    return results[:limit]
