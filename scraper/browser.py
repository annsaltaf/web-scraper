from __future__ import annotations

import atexit
from typing import Optional

try:
    from playwright.sync_api import sync_playwright, BrowserContext
except Exception:  # pragma: no cover
    sync_playwright = None  # type: ignore
    BrowserContext = object  # type: ignore

_pw = None
_browser = None
_context: Optional[BrowserContext] = None


def _ensure_blocking(context: BrowserContext) -> None:
    def _route_block(route):
        rt = route.request.resource_type
        if rt in ("image", "media", "font", "stylesheet"):
            return route.abort()
        return route.continue_()

    context.route("**/*", _route_block)


def get_context() -> BrowserContext:
    global _pw, _browser, _context
    if _context is not None:
        return _context
    if sync_playwright is None:
        raise RuntimeError("playwright not installed. Run: pip install playwright && playwright install")
    _pw = sync_playwright().start()
    _browser = _pw.chromium.launch(headless=True)
    _context = _browser.new_context(
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0 Safari/537.36"
        )
    )
    _ensure_blocking(_context)
    return _context


def _shutdown():  # pragma: no cover
    global _pw, _browser, _context
    try:
        if _context is not None:
            _context.close()
    except Exception:
        pass
    try:
        if _browser is not None:
            _browser.close()
    except Exception:
        pass
    try:
        if _pw is not None:
            _pw.stop()
    except Exception:
        pass
    _context = None
    _browser = None
    _pw = None


atexit.register(_shutdown)

