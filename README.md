# Research Trend Observatory
Fundamentals of Programming and Data Management project by Abdul Rehman Memon.

Collects researchers' publication metadata from the OpenAlex API, stores it in a
normalized SQL database, and answers research-trend questions with SQL and Pandas.

## Questions answered
- How many papers per year? Is the field growing?
- Which topics are rising, and how cited are they?
- Which institutions and countries lead?
- What are the most cited papers?
- How much is open access, and are OA papers cited more?
- Who writes with whom (co-author self-join)?

## Run
```bash
python -m pip install -r requirements.txt
python main.py --query "data science" --rows 100
python main.py --offline          # labelled demo data, no internet needed
python -m unittest discover -s tests -v
sqlite3 data/research_trends.db < sql/queries_sqlite.sql
```
Optional: set `OPENALEX_API_KEY` if OpenAlex asks for a free key (rate limits).
If live collection is unavailable, the program loads clearly labelled demo records
(`source='demo'`) so the demo never breaks; live and demo counts are reported separately.

## Data model
Core tables: `works`, `authors`, `institutions`, `topics`.
Link tables: `work_authors` (with author order), `author_institutions`, `work_topics` (with topic score).
Many-to-many relationships are represented with link tables; DOI and OpenAlex ID are unique.

## Files
- `crawler.py` OpenAlex API, pagination, retry, parsing
- `database.py` SQLite schema and upsert logic
- `analysis.py` Pandas summaries, CSV exports and charts in `output/`
- `demo_data.py` offline demo records
- `sql/` SQLite queries plus Oracle schema/queries
- `VIVA_NOTES.md` every "why" for the viva
- `report/project_report.md` written report
