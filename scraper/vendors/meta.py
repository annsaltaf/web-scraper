from __future__ import annotations

import re
from typing import Dict, List

try:
    from playwright.sync_api import sync_playwright
except Exception:  # pragma: no cover
    sync_playwright = None  # type: ignore


BASE = "https://www.metacareers.com"


def _compact_line(s: str, max_len: int = 120) -> str:
    s = re.sub(r"\s+", " ", (s or "")).strip()
    if len(s) > max_len:
        s = s[: max_len - 1].rstrip() + "…"
    return s


def _json_ld_location(page) -> str:
    try:
        import json as _json
        for i in range(page.locator("script[type='application/ld+json']").count()):
            try:
                raw = page.locator("script[type='application/ld+json']").nth(i).inner_text()
                data = _json.loads(raw)
                if isinstance(data, dict):
                    jl = data.get("jobLocation")
                    if jl:
                        if isinstance(jl, list) and jl:
                            jl = jl[0]
                        if isinstance(jl, dict):
                            addr = jl.get("address") or {}
                            locality = addr.get("addressLocality") or ""
                            region = addr.get("addressRegion") or ""
                            country = addr.get("addressCountry") or ""
                            loc = ", ".join([x for x in (locality, region, country) if x])
                            if loc:
                                return _compact_line(loc)
            except Exception:
                continue
    except Exception:
        pass
    return ""


def _extract_location(page) -> str:
    # Prefer JSON-LD address
    loc = _json_ld_location(page)
    if loc:
        return loc
    # Label + value pattern
    try:
        label = page.locator(
            "xpath=//*[contains(@class,'job-data__key')][normalize-space()='Location' or normalize-space()='Locations']"
        )
        if label.count() > 0:
            val = label.nth(0).locator(
                "xpath=following-sibling::*[1][contains(@class,'job-data__value') or self::dd]"
            )
            if val.count() > 0:
                return _compact_line(val.inner_text())
    except Exception:
        pass
    return ""


def _extract_job_description_text(page) -> str:
    # Try JSON-LD description first (often cleanest)
    try:
        import json as _json
        def _find_desc(obj):
            if isinstance(obj, dict):
                if isinstance(obj.get('description'), str) and len(obj['description']) > 60:
                    return obj['description']
                for v in obj.values():
                    r = _find_desc(v)
                    if r:
                        return r
            elif isinstance(obj, list):
                for it in obj:
                    r = _find_desc(it)
                    if r:
                        return r
            return None
        count = page.locator("script[type='application/ld+json']").count()
        for i in range(count):
            try:
                raw = page.locator("script[type='application/ld+json']").nth(i).inner_text()
                data = _json.loads(raw)
                desc = _find_desc(data)
                if isinstance(desc, str) and len(desc) > 60:
                    # Normalize HTML-ish breaks
                    parts = re.split(r"</?li[^>]*>|<br\s*/?>|\n|\r", desc, flags=re.I)
                    parts = [re.sub(r"<[^>]+>", " ", p) for p in parts]
                    parts = [re.sub(r"\s+", " ", p).strip() for p in parts if p and p.strip()]
                    if parts:
                        return "\n".join(parts[:200])
            except Exception:
                continue
    except Exception:
        pass
    # Copy full job description where possible; favor lists after the title, then paragraphs
    try:
        h1 = page.locator("h1")
        if h1.count() > 0:
            # First UL after the title
            ul = h1.nth(0).locator("xpath=following::*[self::ul][1]")
            if ul.count() > 0:
                items = [re.sub(r"\\s+", " ", t).strip() for t in ul.locator("li").all_text_contents()]
                items = [t for t in items if t]
                if items:
                    return "\\n".join(items[:120])
            # A handful of paragraphs after title
            paras = h1.nth(0).locator("xpath=following::*[self::p][position()<=80]")
            if paras.count() > 0:
                items = [re.sub(r"\\s+", " ", t).strip() for t in paras.all_text_contents()]
                items = [t for t in items if t]
                if items:
                    return "\\n".join(items[:80])
    except Exception:
        pass
    containers = [
        "main",
        "[role='main']",
        "article",
        "section[aria-label*='Job']",
        "section[aria-label*='Description']",
        "body",
    ]
    for sel in containers:
        try:
            loc = page.locator(sel)
            if loc.count() == 0:
                continue
            root = loc.first
            # Prefer list items
            li = root.locator("li")
            if li.count() > 0:
                items = [re.sub(r"\s+", " ", t).strip() for t in li.all_text_contents()]
                items = [t for t in items if t]
                if items:
                    return "\n".join(items[:120])
            # Then paragraphs
            p = root.locator("p")
            if p.count() > 0:
                items = [re.sub(r"\s+", " ", t).strip() for t in p.all_text_contents()]
                items = [t for t in items if t]
                if items:
                    return "\n".join(items[:80])
            # Fallback to inner text
            text = root.inner_text(timeout=3000)
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                return text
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
    # Prefer bullets near headings commonly used for requirements
    texts: List[str] = []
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
                items = ul.locator("li").all_text_contents()
                for t in items:
                    t = re.sub(r"\s+", " ", t).strip()
                    if t:
                        texts.append(t)
            if texts:
                break
    if not texts:
        # Fallback to list items within main content area only, to avoid menus/footers
        try:
            items = page.locator("xpath=//*[self::main or @role='main']//li").all_text_contents()[:20]
            texts = [re.sub(r"\s+", " ", t).strip() for t in items if t and t.strip()]
        except Exception:
            pass
    if not texts:
        # JSON-LD description fallback (strip tags, split)
        try:
            import json as _json
            count = page.locator("script[type='application/ld+json']").count()
            for i in range(count):
                raw = page.locator("script[type='application/ld+json']").nth(i).inner_text()
                data = _json.loads(raw)
                if isinstance(data, dict) and 'description' in data:
                    desc = data['description'] or ''
                    # split on list items or line breaks
                    parts = re.split(r"</?li[^>]*>|<br\s*/?>|\n|\r", desc, flags=re.I)
                    for p in parts:
                        p = re.sub(r"<[^>]+>", " ", p)
                        p = re.sub(r"\s+", " ", p).strip()
                        if p:
                            texts.append(p)
                    if texts:
                        break
        except Exception:
            pass
    return _clean_bullets(texts)


def search_jobs(query: str, *, limit: int = 15) -> List[Dict[str, str]]:
    if sync_playwright is None:
        raise RuntimeError("playwright not installed. Run: pip install playwright && playwright install")

    url = f"{BASE}/jobs/?q={query.replace(' ', '+')}"
    results: List[Dict[str, str]] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-blink-features=AutomationControlled"])
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0 Safari/537.36"
            )
        )
        # Block images/fonts/media to speed up and reduce noise (not CSS)
        def _route_block(route):
            if any(route.request.resource_type == t for t in ("image", "media", "font")):
                return route.abort()
            return route.continue_()
        context.route("**/*", _route_block)
        page = context.new_page()
        try:
            context.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        except Exception:
            pass
        page.goto(url, wait_until="domcontentloaded")
        # Allow dynamic content to load
        try:
            page.wait_for_selector('a[href*="/jobs/"]', timeout=6000)
        except Exception:
            page.wait_for_timeout(1500)
        # Gentle scroll to trigger lazy loading
        try:
            for _ in range(3):
                page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
                page.wait_for_timeout(600)
        except Exception:
            pass

        # Collect potential job links from listing page — keep organic
        anchors = page.locator('a[href*="/jobs/"]').element_handles()
        seen = set()
        job_links: List[str] = []
        for a in anchors:
            href = a.get_attribute("href") or ""
            if not href or "apply" in href:
                continue
            if href.startswith("/"):
                href = BASE + href
            if "/jobs/" not in href:
                continue
            if href in seen:
                continue
            seen.add(href)
            job_links.append(href)
            if len(job_links) >= max(5, limit):
                break
        # Broad fallback: scan all anchors if nothing found yet
        if not job_links:
            try:
                for a in page.locator('a').element_handles():
                    href = a.get_attribute("href") or ""
                    if not href:
                        continue
                    if href.startswith("/"):
                        href = BASE + href
                    if "/jobs/" not in href or "apply" in href:
                        continue
                    if href in seen:
                        continue
                    seen.add(href)
                    job_links.append(href)
                    if len(job_links) >= max(5, limit):
                        break
            except Exception:
                pass

        # Visit each job page to extract details
        for href in job_links[:limit]:
            try:
                page.goto(href, wait_until="domcontentloaded")
                # Let dynamic content render
                try:
                    page.wait_for_selector("text=/Minimum Qualifications|Basic Qualifications|Responsibilities/i", timeout=4000)
                except Exception:
                    page.wait_for_timeout(1200)
                try:
                    for _ in range(2):
                        page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
                        page.wait_for_timeout(500)
                except Exception:
                    pass
                try:
                    title = page.locator("h1").first.inner_text(timeout=3000).strip()
                except Exception:
                    title = page.title().split("|")[0].strip() or href
            except Exception:
                title = href
            # Location text (conservative)
            location = ""
            try:
                location = _extract_location(page)
            except Exception:
                pass

            # Job type heuristic
            job_type = ""
            for kw in ("Hybrid", "Remote", "Onsite", "Full-time", "Part-time", "Contract"):
                try:
                    if page.get_by_text(kw, exact=False).count() > 0:
                        job_type = kw
                        break
                except Exception:
                    pass
            job_type = _compact_line(job_type, max_len=40)

            requirements = ""
            try:
                requirements = _extract_job_description_text(page) or _extract_list_items_text(page)
            except Exception:
                pass

            results.append(
                {
                    "company": "Meta",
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
