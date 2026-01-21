from __future__ import annotations

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt


def add_title_page(doc: Document, title: str, subtitle: str | None = None) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(title)
    run.font.size = Pt(28)
    run.bold = True
    if subtitle:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r2 = p.add_run(subtitle)
        r2.font.size = Pt(14)


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    doc.add_heading(text, level=level)


def add_para(doc: Document, text: str) -> None:
    doc.add_paragraph(text)


def add_bullets(doc: Document, items: list[str]) -> None:
    for it in items:
        doc.add_paragraph(it, style="List Bullet")


def add_numbered(doc: Document, items: list[str]) -> None:
    for it in items:
        doc.add_paragraph(it, style="List Number")


def build_report() -> Document:
    doc = Document()

    # Title
    add_title_page(doc, "Job Scraper – Implementation Report", "Amazon • Meta • Walmart")

    # Executive Summary
    add_heading(doc, "Executive Summary", 1)
    add_para(
        doc,
        "This project implements a small web application to search and aggregate public job postings "
        "from Amazon, Meta, and Walmart. It provides a browser UI for querying, viewing structured "
        "results in a table, quick CSV export, and pragmatic scraping strategies per vendor.",
    )

    # Architecture Overview
    add_heading(doc, "Architecture", 1)
    add_bullets(
        doc,
        [
            "Flask web app (routes: /, /download.csv).",
            "Vendor scrapers: requests (Amazon) + Playwright (Meta, Walmart).",
            "Simple search aggregator (scraper/search.py) merges and de-duplicates results.",
            "Frontend: HTML template + CSS for a clean, tabular UI with See more/less toggles.",
            "One-click launcher scripts for Windows: run.bat -> run.ps1 (creates venv, installs deps).",
        ],
    )

    # Repository Layout
    add_heading(doc, "Repository Layout", 1)
    add_bullets(
        doc,
        [
            "app.py – Flask app entry; renders UI and serves CSV.",
            "templates/index.html – UI template, styled table, See more toggles.",
            "scraper/search.py – Aggregates vendor results and de-duplicates.",
            "scraper/vendors/amazon.py – Amazon JSON API search (requests).",
            "scraper/vendors/meta.py – Meta job detail extraction (Playwright).",
            "scraper/vendors/walmart.py – Walmart job detail extraction (Playwright).",
            "scraper/core.py – Generic fetch + parse helpers for HTML pages.",
            "run.ps1 / run.bat – Local launcher (venv, deps, Playwright browser, run app).",
            "requirements.txt – Python dependencies.",
        ],
    )

    # Data Model
    add_heading(doc, "Data Model", 1)
    add_para(
        doc,
        "Each result row is a dictionary with the following fields (serialized to CSV in /download.csv):",
    )
    add_bullets(
        doc,
        [
            "company – Source company (Amazon, Meta, Walmart).",
            "title – Job title from the posting.",
            "url – Direct link to the job detail page.",
            "location – Best-effort location string.",
            "job_type – Heuristic (e.g., Full‑time/Contract/Remote/Hybrid/Onsite).",
            "requirements – For Amazon: basic/preferred quals; Walmart/Meta: job description/requirements text.",
        ],
    )

    # Vendor Strategies
    add_heading(doc, "Vendor Strategies", 1)
    add_heading(doc, "Amazon", 2)
    add_bullets(
        doc,
        [
            "Uses public JSON endpoint (https://www.amazon.jobs/en/search.json).",
            "Extracts title, location, schedule (job_type), and basic/preferred qualifications.",
            "Fast and reliable; no headless browser required.",
        ],
    )
    add_heading(doc, "Walmart", 2)
    add_bullets(
        doc,
        [
            "Uses Playwright to load search and detail pages.",
            "“Requirements” copies the full job description from known containers (type‑it‑out copy).",
            "Location parsed from labeled fields or JSON‑LD when available.",
        ],
    )
    add_heading(doc, "Meta", 2)
    add_bullets(
        doc,
        [
            "Uses Playwright for job listings and details.",
            "Prefers JSON‑LD description when present; falls back to content near the page title.",
            "Location from JSON‑LD address or labeled Location fields.",
        ],
    )

    # UI/UX
    add_heading(doc, "User Interface", 1)
    add_bullets(
        doc,
        [
            "Single search bar with tabular results (sticky header, zebra rows).",
            "Columns: Title, Company, Location, Job Type, Requirements.",
            "Long requirements are truncated with a See more/See less toggle.",
            "CSV download preserves full, untruncated text.",
        ],
    )

    # Setup & Run
    add_heading(doc, "Setup and Run", 1)
    add_numbered(
        doc,
        [
            "Windows: double‑click run.bat or run from terminal.",
            "run.ps1 ensures venv, installs requirements, and installs Playwright Chromium if needed.",
            "The app launches on http://127.0.0.1:8000 (default).",
        ],
    )
    add_heading(doc, "Command Examples", 2)
    add_bullets(
        doc,
        [
            "Open PowerShell in project folder.",
            "Run default: .\\run.ps1",
            "Custom port: .\\run.ps1 -Port 9000",
            "Skip (re)install: .\\run.ps1 -NoInstall",
            "Don’t auto‑open browser: .\\run.ps1 -SkipBrowser",
        ],
    )

    # CSV Export
    add_heading(doc, "CSV Export", 1)
    add_para(
        doc,
        "Use the Download CSV button on the results page or visit /download.csv?q=your+query. The CSV contains all fields, with requirements as full text.",
    )

    # Error Handling & Troubleshooting
    add_heading(doc, "Error Handling & Troubleshooting", 1)
    add_bullets(
        doc,
        [
            "Playwright not installed: run.ps1 handles installing the Chromium browser.",
            "Sites may change HTML structure: Walmart/Meta selectors are resilient but may need updates over time.",
            "Empty requirements on Meta: when no JSON‑LD or clear content exists, field may be blank.",
            "Network/geo blocking: some results may vary by region or require longer waits.",
        ],
    )

    # Performance Notes
    add_heading(doc, "Performance Notes", 1)
    add_bullets(
        doc,
        [
            "Amazon (requests) is fast; Meta/Walmart (Playwright) are slower due to browser rendering.",
            "Current per‑company cap is 50 results in the web app to keep the UI responsive.",
            "Blocking of images/media/fonts in Playwright reduces page weight and speeds parsing.",
        ],
    )

    # Security & Compliance
    add_heading(doc, "Security & Compliance", 1)
    add_bullets(
        doc,
        [
            "Public information only; no authentication or user data captured.",
            "User-Agent set to modern Chromium for compatibility (no evasion beyond basic).",
        ],
    )

    # Future Enhancements
    add_heading(doc, "Future Enhancements", 1)
    add_bullets(
        doc,
        [
            "Reuse a single Playwright context across vendors to reduce startup overhead.",
            "Add more vendors (e.g., Google, Microsoft) with organic scraping.",
            "Add pagination for larger result sets and user‑configurable caps.",
            "Optional full‑text search filters over requirements and locations.",
        ],
    )

    # Appendix
    add_heading(doc, "Appendix: Key Files", 1)
    add_bullets(
        doc,
        [
            "app.py",
            "templates/index.html",
            "scraper/search.py",
            "scraper/vendors/amazon.py",
            "scraper/vendors/meta.py",
            "scraper/vendors/walmart.py",
            "run.ps1 / run.bat",
            "requirements.txt",
        ],
    )

    return doc


def main() -> None:
    doc = build_report()
    doc.save("docs/Job_Scraper_Implementation_Report.docx")


if __name__ == "__main__":
    main()
