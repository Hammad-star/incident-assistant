from functools import lru_cache
from dotenv import load_dotenv
from openai import OpenAI
from search import RUNBOOK_DIR

load_dotenv()

@lru_cache
def embed(text):
    response = OpenAI().embeddings.create(model="text-embedding-3-small", input=text)
    return response.data[0].embedding

def similarity(a, b):
    return sum(x * y for x, y in zip(a, b))

def semantic_search(query):
    q = embed(query)
    results = [
        {"file": p.name, "score": similarity(q, embed(p.read_text()))}
        for p in RUNBOOK_DIR.glob("*.md")
    ]
    return sorted(results, key=lambda r: r["score"], reverse=True)
