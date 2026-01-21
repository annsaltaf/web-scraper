# Sharing the Job Scraper with Colleagues

This guide shows two easy ways to share and run the app.

## Option A: Docker (recommended, no local Python needed)

Prereqs:
- Docker Desktop (Windows/macOS) or Docker Engine (Linux)

Build and run:

```
./scripts/docker_build.ps1             # builds image job-scraper:latest
./scripts/docker_run.ps1 -Port 8000   # runs and maps http://127.0.0.1:8000
```

Manual docker commands:

```
docker build -t job-scraper:latest .
docker run --rm -p 8000:8000 job-scraper:latest
```

Then open: http://127.0.0.1:8000

Notes:
- The image is based on the official Playwright Python image (includes browsers), so no extra setup.
- First container start may take a moment while Python deps install.

## Option B: Native (Windows/macOS/Linux)

Prereqs:
- Python 3.10+
- Internet access (to install dependencies and the Playwright browser on first run)

Windows quick start:

- Doubleclick `run.bat` (or run `./run.ps1` in PowerShell)
  - Creates `.venv/`, installs `requirements.txt`, installs Playwright Chromium, starts the app on port 8000.

macOS/Linux quick start:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
python app.py
```

Open: http://127.0.0.1:8000

## What to Share

Include:
- `app.py`, `scraper/`, `templates/`
- `requirements.txt`, `run.ps1`, `run.bat`, `Dockerfile`, `.dockerignore`
- `scripts/` (docker_build.ps1, docker_run.ps1)
- `docs/Job_Scraper_Implementation_Report.docx`

Exclude:
- `.venv/`, `__pycache__/`, `*.pyc`, temp files

## Troubleshooting
- Corporate proxy: set `HTTP_PROXY`/`HTTPS_PROXY` env vars before installs.
- Playwright errors: rerun `python -m playwright install chromium` inside the venv (native mode).
- Port in use: pass a different `-Port` to `scripts/docker_run.ps1` or set `PORT` env for native run.

