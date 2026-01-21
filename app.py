from __future__ import annotations

import csv
import io
import os
from typing import List, Dict

from flask import Flask, render_template, request, send_file, redirect, url_for

from scraper.search import search_all_companies


app = Flask(__name__)


def _query_param() -> str:
    q = request.args.get("q", "").strip()
    return q


@app.get("/")
def index():
    q = _query_param()
    results: List[Dict[str, str]] = []
    error = None
    if q:
        try:
            # Keep results organic: do not enforce a tiny per-company cap
            results = search_all_companies(q, limit_per_company=50)
        except Exception as e:
            # keep UI simple; show error at top
            error = str(e)
    return render_template("index.html", q=q, results=results, error=error)


@app.get("/download.csv")
def download_csv():
    q = _query_param()
    if not q:
        return redirect(url_for("index"))
    rows = search_all_companies(q, limit_per_company=50)
    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=[
            "company",
            "title",
            "url",
            "location",
            "job_type",
            "requirements",
        ],
    )
    writer.writeheader()
    for r in rows:
        # ensure requirements is a joined string for CSV
        req = r.get("requirements")
        if isinstance(req, list):
            r = dict(r)
            r["requirements"] = "; ".join(req)
        writer.writerow(r)
    mem = io.BytesIO(output.getvalue().encode("utf-8"))
    filename = f"jobs_{q.replace(' ', '_')}.csv"
    return send_file(
        mem,
        mimetype="text/csv",
        as_attachment=True,
        download_name=filename,
    )


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    try:
        port = int(os.environ.get("PORT", "8000"))
    except ValueError:
        port = 8000
    app.run(host=host, port=port, debug=False)
