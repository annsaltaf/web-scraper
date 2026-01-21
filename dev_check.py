import sys, json
from scraper.search import search_all_companies

q = 'data engineer' if len(sys.argv) < 2 else ' '.join(sys.argv[1:])
rows = search_all_companies(q, limit_per_company=5)
print(json.dumps(rows, indent=2, ensure_ascii=False))

