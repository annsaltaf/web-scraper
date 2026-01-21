import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Optional

from urllib.parse import urlparse

from .core import scrape_url


def _normalize_url(url: str) -> str:
    parsed = urlparse(url)
    if not parsed.scheme:
        return f"https://{url}"
    return url


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="scraper",
        description="Fetch a web page and extract basic info.",
    )
    p.add_argument("url", help="URL to scrape (e.g. https://example.com)")
    p.add_argument("--timeout", type=int, default=15, help="Request timeout in seconds (default: 15)")
    p.add_argument("--links", action="store_true", help="Include first N links in output")
    p.add_argument("--max-links", type=int, default=25, help="Max number of links to include (default: 25)")
    p.add_argument("--out", type=Path, help="Path to write JSON output (defaults to stdout)")
    p.add_argument("--pretty", action="store_true", help="Pretty-print JSON output")
    p.add_argument("--debug", action="store_true", help="Enable debug logging")
    return p


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    logging.basicConfig(
        level=logging.DEBUG if args.debug else logging.INFO,
        format="%(levelname)s: %(message)s",
    )

    url = _normalize_url(args.url)

    result = scrape_url(
        url,
        include_links=args.links,
        timeout=args.timeout,
        max_links=args.max_links,
    )

    indent = 2 if args.pretty else None
    out_text = json.dumps(result, indent=indent, ensure_ascii=False)

    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(out_text, encoding="utf-8")
        print(f"Wrote output to: {args.out}")
    else:
        sys.stdout.write(out_text + "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

