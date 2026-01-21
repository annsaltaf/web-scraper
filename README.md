# Web Scraper (Starter)

A minimal Python web scraper starter with a small CLI that fetches a page, extracts the title, first few H1s, and (optionally) the first N links.

## Quick Start (Windows / PowerShell)

- Create a virtual environment:
  
  ```powershell
  python -m venv .venv
  ```

- Install dependencies:
  
  ```powershell
  .\.venv\Scripts\python -m pip install -r requirements.txt
  ```

- Run the scraper (prints JSON to stdout):
  
  ```powershell
  .\.venv\Scripts\python -m scraper https://example.com --links --pretty
  ```

- Save output to a file:
  
  ```powershell
  .\.venv\Scripts\python -m scraper example.com --links --pretty --out data\example.json
  ```

## Web App (Jobs UI)

This project also includes a simple web UI to search jobs at Amazon, Meta, and Walmart and download results to CSV.

- Install extra deps:

  ```powershell
  .\.venv\Scripts\python -m pip install -r requirements.txt
  ```

- Install Playwright browsers (required for Meta/Walmart pages):

  ```powershell
  .\.venv\Scripts\python -m playwright install
  ```

- Run the web app:

  ```powershell
  .\.venv\Scripts\python app.py
  ```

- Open in your browser: http://127.0.0.1:8000

Enter a job title (e.g., "data engineer"), view combined results, and click "Download CSV" to save with columns: job title, link, requirements, job type, and location.

## CLI Usage

```text
usage: scraper [-h] [--timeout TIMEOUT] [--links] [--max-links MAX_LINKS]
               [--out OUT] [--pretty] [--debug]
               url

Fetch a web page and extract basic info.

positional arguments:
  url                   URL to scrape (e.g. https://example.com)

options:
  -h, --help            show this help message and exit
  --timeout TIMEOUT     Request timeout in seconds (default: 15)
  --links               Include first N links in output
  --max-links MAX_LINKS Max number of links to include (default: 25)
  --out OUT             Path to write JSON output (defaults to stdout)
  --pretty              Pretty-print JSON output
  --debug               Enable debug logging
```

## Notes

- Uses `requests` + `beautifulsoup4` (with `lxml` if available) for HTML parsing.
- Adds a sensible desktop browser User-Agent to reduce 403s.
- Keeps things simple and synchronous; good as a base to build from.

## Next Steps (ideas)

- Add robots.txt handling and polite crawling (delays, max depth).
- Add CSV output or a persistence layer (SQLite).
- Add retries with backoff for transient network errors.
- Support multiple input URLs (file of URLs, etc.).

## Quick Demo Tips

- Re-run the web app anytime with one command:

  ```powershell
  .\run.ps1
  ```

- Or double-click `run.bat` in Explorer.
- The `run.ps1` script will:
  - Create `.venv` if missing
  - Install dependencies (idempotent)
  - Install Playwright Chromium on first run
  - Stop any process on port `8000`
  - Launch the app and open your browser at `http://127.0.0.1:8000`
