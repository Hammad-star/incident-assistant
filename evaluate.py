import sys
from search import search_runbooks
from semantic_search import semantic_search

search = semantic_search if "semantic" in sys.argv else search_runbooks

CASES = [
    ("Error rate above 5%", "high-error-rate.md"),
    ("Disk full on database server", "disk-full.md"),
    ("Requests are slow", "high-latency.md"),
    ("Many 5xx responses after deployment", "high-error-rate.md"),
    ("Storage exhausted", "disk-full.md"),
    ("API response times have spiked", "high-latency.md"),
    ("No space left on device", "disk-full.md"),
    ("Customers are seeing failures", "high-error-rate.md"),
]

passed = 0
for query, expected in CASES:
    results = search(query)
    top = results[0]["file"] if results else None
    ok = top == expected
    passed += ok
    print("PASS" if ok else "FAIL", f"{query!r} -> {top}")

print(f"Score: {passed}/{len(CASES)}")
