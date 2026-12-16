# Query Cookbook — what this project can answer

## Dashboard filters (sidebar)
- **Crawl real data now:** live-collects real papers (Crossref discovers DOIs, OpenAlex enriches), rebuilds DB, progress bar, dashboard reloads.
- **Search title:** case-insensitive substring search in paper titles (SQL LIKE).
- **Year range:** slider, publication_year BETWEEN.
- **Topic:** exact topic from work_topics/topics.
- **Institution:** exact institution from author_institutions/institutions.
- **Open access only:** is_open_access = 1.
Filters combine (AND). Metrics + papers table update; year/topic charts always show the full dataset.
CSV download exports the currently filtered papers. SQL explorer runs read-only SELECT.

## Tables and columns you can query
- works: work_id, openalex_id, doi, title, publication_year, publication_date, work_type, cited_by_count, is_open_access, oa_status, source_name, landing_page_url, source
- authors: author_id, openalex_id, author_name, orcid
- institutions: institution_id, openalex_id, institution_name, country_code, institution_type
- topics: topic_id, openalex_id, topic_name, field_name, domain_name
- work_authors: work_id, author_id, author_order, is_corresponding
- author_institutions: work_id, author_id, institution_id
- work_topics: work_id, topic_id, score

## Ready queries (sql/queries_sqlite.sql)
1. Papers by year + average citations
2. Topic trend by year
3. Leading institutions (papers + citations)
4. Most cited papers (top 10)
5. Open-access share by year
6. Most productive authors
7. Co-authors of a selected author (self-join)
8. Papers with authors in author order
9. Countries represented
10. Average citations: open access vs closed
11. Title search (LIKE)
12. Data-quality check: missing DOI/year

## More questions the schema can answer
- Source proof: SELECT source, COUNT(*) FROM works GROUP BY source;
- Papers per country per year (institutions + works)
- Top topic by citations, not just count (AVG cited_by_count by topic)
- Authors who always publish open access (GROUP BY author, HAVING MIN(is_open_access)=1)
- First authors only (author_order = 1) and their citation totals
- Corresponding authors (is_corresponding = 1)
- International collaboration: papers whose authors span >1 country
  (COUNT DISTINCT country_code per work > 1)
- Institution pairs that collaborate (self-join on author_institutions)
- Journals/sources with most papers (GROUP BY source_name)
- Citation leaders per year (MAX cited_by_count per publication_year)
- Topic score strength (AVG score by topic)
- Papers with no institution/topic recorded (LEFT JOIN ... IS NULL)

## What it cannot answer (honest limits)
- Full-text content of papers (metadata only)
- Why a paper was cited (no citation context)
- Exact author identity beyond OpenAlex IDs/ORCID
- Future trends (sample describes collected papers, not the whole field)
