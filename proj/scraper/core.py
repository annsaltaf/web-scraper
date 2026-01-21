import logging
import time
from typing import Dict, List, Optional

from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


logger = logging.getLogger(__name__)


DEFAULT_HEADERS: Dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Connection": "keep-alive",
}


def _make_soup(html: str) -> BeautifulSoup:
    try:
        return BeautifulSoup(html, "lxml")
    except Exception:
        return BeautifulSoup(html, "html.parser")


def fetch_url(
    url: str,
    *,
    timeout: int = 15,
    headers: Optional[Dict[str, str]] = None,
):
    start = time.perf_counter()
    try:
        hdrs = dict(DEFAULT_HEADERS)
        if headers:
            hdrs.update(headers)
        resp = requests.get(
            url,
            headers=hdrs,
            timeout=timeout,
            allow_redirects=True,
        )
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        return resp, elapsed_ms, None
    except requests.RequestException as e:
        elapsed_ms = int((time.perf_counter() - start) * 1000)
        logger.debug("Request failed: %s", e)
        return None, elapsed_ms, e


def parse_basic(html: str):
    soup = _make_soup(html)
    title = None
    if soup.title and soup.title.string:
        title = soup.title.string.strip() or None
    h1s = [h.get_text(strip=True) for h in soup.find_all("h1")]
    return soup, title, h1s


def extract_links(soup: BeautifulSoup, base_url: str, max_links: int = 25) -> List[str]:
    links: List[str] = []
    seen = set()
    for a in soup.find_all("a", href=True):
        href = a.get("href", "").strip()
        if not href:
            continue
        absolute = urljoin(base_url, href)
        p = urlparse(absolute)
        if p.scheme not in ("http", "https"):
            continue
        absolute = absolute.split("#")[0]
        if absolute in seen:
            continue
        seen.add(absolute)
        links.append(absolute)
        if len(links) >= max_links:
            break
    return links


def scrape_url(
    url: str,
    *,
    include_links: bool = False,
    timeout: int = 15,
    max_links: int = 25,
):
    data: Dict[str, object] = {
        "url": url,
        "status_code": None,
        "final_url": None,
        "elapsed_ms": None,
        "title": None,
        "h1": [],
    }

    resp, elapsed_ms, error = fetch_url(url, timeout=timeout)
    data["elapsed_ms"] = elapsed_ms
    if error or resp is None:
        data["error"] = str(error)
        return data

    data["status_code"] = resp.status_code
    data["final_url"] = str(getattr(resp, "url", url))
    html = resp.text or ""

    soup, title, h1s = parse_basic(html)
    data["title"] = title
    if h1s:
        data["h1"] = h1s[:5]

    if include_links:
        data["links"] = extract_links(soup, str(data["final_url"]) or url, max_links=max_links)

    return data

