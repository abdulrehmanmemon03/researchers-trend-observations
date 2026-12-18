# Research Trend Observatory
Fundamentals of Programming and Data Management project by Abdul Rehman Memon (D03000398) & Ali Hussain (D03000316).

Collects researchers' publication metadata by live crawling, stores it in a
normalized SQL database, and answers research-trend questions with SQL, Pandas
and a Streamlit dashboard.

## Live crawl (real data)
The dashboard sidebar has a **Crawl real data now** button. It discovers real
journal-article DOIs with Crossref search, enriches each paper through OpenAlex
(authors, institutions, topics, citations, open-access status), rebuilds the
SQLite database, and reloads the dashboard. Rate limits are handled with
retry and backoff. The same collection can be run from a terminal:

```bash
python collect_real_data.py
```

Proof query (SQL explorer): `SELECT source, COUNT(*) FROM works GROUP BY source;`
Real crawled records have `source='openalex'`.

## Questions answered
- How many papers per year? Is the field growing?
- Which topics are rising, and how cited are they?
- Which institutions and countries lead?
- What are the most cited papers?
- How much is open access, and are OA papers cited more?
- Who writes with whom (co-author self-join)?

## Run locally
```bash
python -m pip install -r requirements.txt
streamlit run app.py
python main.py --offline   # labelled demo data, no internet needed
```

## Data model
Core tables: `works`, `authors`, `institutions`, `topics`.
Link tables: `work_authors` (author order), `author_institutions`,
`work_topics` (topic score). DOI and OpenAlex ID are unique; upserts prevent
duplicates on rerun.

## Files
- `app.py` Streamlit dashboard: live crawl, filters, charts, SQL explorer
- `collect_real_data.py` live Crossref + OpenAlex crawler with retry/backoff
- `crawler.py` direct OpenAlex search crawler
- `database.py` SQLite schema and upsert logic
- `analysis.py` Pandas summaries, CSV exports and charts
- `demo_data.py` clearly labelled offline demo records (`source='demo'`)
- `queries_sqlite.sql`, `oracle_schema.sql`, `oracle_queries.sql` SQL scripts
- , `REAL_DATA_NOTES.md`, `QUERY_COOKBOOK.md` documentation
- `project_report.md` written report

## Limitations
Metadata only, not full text. Free APIs are rate-limited, so the project
collects a 50-100 paper sample with retry/backoff. Citation counts favour
older papers. Demo records exist only as an offline fallback and are labelled.
