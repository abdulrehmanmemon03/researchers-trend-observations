"""Collect 100 real papers and build research_trends.db.

Method (honest and reproducible):
1. Crossref search discovers relevant journal-article DOIs (2021-2025).
2. Each DOI is looked up individually in OpenAlex, which supplies authors,
   institutions, topics, citations and open-access status.
3. Records are stored with source='openalex'. No demo records are added.

Run from the repository root:
    python collect_real_data.py
This writes ./research_trends.db (the file the Streamlit app reads first).
"""
import os
import re
import time

import requests

from crawler import SELECT, parse_work
from database import create_schema, upsert_work

QUERIES = [
    "machine learning",
    "data science applications",
    "deep learning",
    "artificial intelligence",
    "natural language processing",
    "computer vision",
    "big data analytics",
    "data mining",
]
TARGET = 100
OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "research_trends.db")
HEADERS = {"User-Agent": "ResearchTrendObservatory/1.0 (student project; mailto:abdulrehmanmemon89@gmail.com)"}
SKIP_TITLE_WORDS = (
    "special issue", "editorial", "corrigendum", "erratum", "retraction",
    "summit", "call for papers", "preface",
)


def clean_title(item):
    raw = (item.get("title") or [""])[0]
    return " ".join(re.sub(r"<[^>]+>", " ", raw).split())


def discover_dois(session):
    """Return DOIs interleaved across queries so topics stay diverse."""
    per_query = []
    for query in QUERIES:
        response = None
        for attempt in range(5):
            response = session.get(
                "https://api.crossref.org/works",
                params={
                    "query.bibliographic": query,
                    "filter": "from-pub-date:2021-01-01,until-pub-date:2025-12-31,type:journal-article",
                    "rows": 60,
                    "select": "DOI,title,is-referenced-by-count,author",
                    "mailto": "abdulrehmanmemon89@gmail.com",
                },
                timeout=30,
            )
            if response.status_code != 429:
                break
            wait = int(response.headers.get("Retry-After", 0) or 0) or (2 ** attempt * 3)
            print(f"Crossref rate limit, waiting {wait}s...")
            time.sleep(min(wait, 30))
        if response.status_code == 429:
            print(f"Crossref query {query!r}: skipped after rate limit")
            per_query.append([])
            continue
        response.raise_for_status()
        dois = []
        for item in response.json()["message"]["items"]:
            title = clean_title(item)
            if not item.get("DOI") or len(title) < 25:
                continue
            if any(word in title.lower() for word in SKIP_TITLE_WORDS):
                continue
            if len(item.get("author") or []) < 2:
                continue
            if (item.get("is-referenced-by-count") or 0) < 3:
                continue
            dois.append(item["DOI"])
        per_query.append(dois)
        time.sleep(1)
        print(f"Crossref query {query!r}: {len(dois)} usable DOIs")

    ordered, seen = [], set()
    for rank in range(max((len(d) for d in per_query), default=0)):
        for dois in per_query:
            if rank < len(dois) and dois[rank] not in seen:
                seen.add(dois[rank])
                ordered.append(dois[rank])
    return ordered


def fetch_openalex(session, doi):
    for attempt in range(4):
        response = session.get(
            f"https://api.openalex.org/works/doi:{doi}",
            params={"select": SELECT},
            timeout=30,
        )
        if response.status_code == 404:
            return None
        if response.status_code != 429:
            response.raise_for_status()
            return response.json()
        time.sleep(2 ** attempt * 2)
    response.raise_for_status()


def usable(work):
    if not work or not (2021 <= (work.get("publication_year") or 0) <= 2025):
        return False
    if len(work.get("authors") or []) < 2 or not work.get("topics"):
        return False
    return any(a.get("institutions") for a in work["authors"])


def collect(target=TARGET, output=OUTPUT, progress=None):
    """Crawl real papers live and rebuild the database. Returns saved count."""
    if os.path.exists(output):
        os.remove(output)
    create_schema(output)
    session = requests.Session()
    session.headers.update(HEADERS)
    saved = 0
    for doi in discover_dois(session):
        if saved >= target:
            break
        work = parse_work(fetch_openalex(session, doi) or {})
        if not usable(work):
            continue
        upsert_work(work, output)
        saved += 1
        print(f"{saved:3d}. {work['publication_year']}  {work['title'][:80]}")
        if progress:
            progress(saved, target, work["title"])
        time.sleep(0.05)
    print(f"\nSaved {saved} real OpenAlex records to {output}")
    return saved


def main():
    saved = collect()
    if saved < TARGET:
        raise SystemExit(f"Only {saved} usable records found; database kept for inspection.")


if __name__ == "__main__":
    main()
