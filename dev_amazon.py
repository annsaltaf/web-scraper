import json
from scraper.vendors.amazon import search_jobs

rows = search_jobs('data engineer', limit=10)
print(len(rows))
print(json.dumps(rows, ensure_ascii=False, indent=2))

