# Real data — how it was collected (viva notes)

The deployed database now contains **100 real papers, 0 demo records**.

## Method
1. **Crossref** search discovered relevant journal-article DOIs for 2021-2025
   (queries: machine learning, data science applications, deep learning,
   artificial intelligence, natural language processing, computer vision,
   big data analytics, data mining). Editorials, corrigenda and similar
   non-research items were excluded; papers needed at least 2 authors and
   at least 3 Crossref citations.
2. Each DOI was looked up individually in **OpenAlex**, which supplied the
   authors, institutions, topics, citation count and open-access status.
3. Records were stored in the normalized SQL tables with `source='openalex'`.
   The exact, rerunnable code is `collect_real_data.py`.

## Verified counts
- Works: 100 (source = openalex), demo records: 0
- Years: 2021 = 19, 2022 = 23, 2023 = 22, 2024 = 21, 2025 = 15
- Authors: 287; institutions: 192; topics: 158
- Open access: 89 of 100; average citations 91.8; most cited 2,222

## Check query (SQL explorer)
```sql
SELECT source, COUNT(*) AS papers FROM works GROUP BY source;
-- Expected: openalex = 100
```

## Honest limitation for the viva
This is a relevance-ranked sample of 100 papers, not every paper in the
field, so year/topic counts describe this sample. Citation counts also
favour older papers because they have had longer to be cited.
