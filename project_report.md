# Research Trend Observatory — Project Report
**Course:** Fundamentals of Programming and Data Management
**Student:** Abdul Rehman Memon

## Objective
Design and develop a project that collects information about researchers'
publications and articles, stores it in a SQL database, and demonstrates how
the data can be queried.

## Approach
The crawler queries the OpenAlex API for works matching a search phrase,
following cursor pagination and retrying on rate limits. Each work is parsed
into title, DOI, year, type, citation count, open-access status, authors,
their institutions, and topics. Records are upserted into SQLite so reruns
update rather than duplicate. If the live API is unavailable, clearly labelled
demo records keep the demonstration working.

## Database design
Core tables `works`, `authors`, `institutions`, `topics`; link tables
`work_authors`, `author_institutions`, `work_topics`. This normalized model
represents many-to-many relationships without repeating names, preserves author
order and topic scores, and enforces integrity with primary keys, foreign keys,
unique DOI/OpenAlex IDs and indexes.

## Querying and analysis
Twelve SQL queries answer: papers per year, topic trends, leading institutions,
most cited works, open-access share, productive authors, co-authors (self-join),
countries, OA vs closed citations, title search and data-quality checks.
Pandas exports CSV summaries and charts (papers by year, papers by topic).

## Limitations and future work
Metadata completeness varies; citation counts favour older papers; topic labels
are algorithmic; the live API is rate-limited. Future work: ORCID enrichment,
citation-network visualisation, a dashboard, scheduled collection and Oracle export.

## Conclusion
Python collects the information, the database stores it, SQL retrieves it, and
Pandas turns it into findings about how research is changing.
