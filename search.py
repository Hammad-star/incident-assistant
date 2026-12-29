import re
from pathlib import Path

RUNBOOK_DIR = Path(__file__).parent / "runbooks"
STOPWORDS = {"the", "and", "for", "are", "with", "above", "check"}

def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in found if len(w) > 2 and w not in STOPWORDS}

def search_runbooks(query):
    results = []
    for path in RUNBOOK_DIR.glob("*.md"):
        score = len(words(query) & words(path.read_text()))
        if score > 0:
            results.append({"file": path.name, "score": score})
    return sorted(results, key=lambda r: r["score"], reverse=True)
