-- 1 Papers by year: is the field growing?
SELECT publication_year, COUNT(*) AS papers, ROUND(AVG(cited_by_count),1) AS avg_citations
FROM works GROUP BY publication_year ORDER BY publication_year;
-- 2 Topic trend by year
SELECT t.topic_name, w.publication_year, COUNT(DISTINCT w.work_id) AS papers
FROM topics t JOIN work_topics wt ON wt.topic_id=t.topic_id
JOIN works w ON w.work_id=wt.work_id
GROUP BY t.topic_name,w.publication_year ORDER BY t.topic_name,w.publication_year;
-- 3 Leading institutions
SELECT i.institution_name,i.country_code,COUNT(DISTINCT ai.work_id) AS papers,SUM(w.cited_by_count) AS citations
FROM institutions i JOIN author_institutions ai ON ai.institution_id=i.institution_id
JOIN works w ON w.work_id=ai.work_id
GROUP BY i.institution_name,i.country_code ORDER BY papers DESC,citations DESC;
-- 4 Most cited papers
SELECT title,publication_year,cited_by_count,doi FROM works ORDER BY cited_by_count DESC FETCH FIRST 10 ROWS ONLY;
-- 5 Open access share by year
SELECT publication_year,COUNT(*) AS papers,SUM(is_open_access) AS open_access,
ROUND(100.0*SUM(is_open_access)/COUNT(*),1) AS oa_percent
FROM works GROUP BY publication_year ORDER BY publication_year;
-- 6 Most productive authors
SELECT a.author_name,COUNT(DISTINCT wa.work_id) AS papers,SUM(w.cited_by_count) AS citations
FROM authors a JOIN work_authors wa ON wa.author_id=a.author_id
JOIN works w ON w.work_id=wa.work_id GROUP BY a.author_name ORDER BY papers DESC,citations DESC;
-- 7 Co-authors of a selected author (self-join)
SELECT DISTINCT a2.author_name AS co_author FROM authors a1
JOIN work_authors wa1 ON wa1.author_id=a1.author_id
JOIN work_authors wa2 ON wa2.work_id=wa1.work_id
JOIN authors a2 ON a2.author_id=wa2.author_id
WHERE a1.author_name='Demo Researcher 1' AND a2.author_name<>'Demo Researcher 1';
-- 8 Papers with their authors in order
SELECT w.title,w.publication_year,a.author_name,wa.author_order FROM works w
JOIN work_authors wa ON wa.work_id=w.work_id JOIN authors a ON a.author_id=wa.author_id
ORDER BY w.title,wa.author_order;
-- 9 Countries represented
SELECT i.country_code,COUNT(DISTINCT ai.work_id) AS papers FROM institutions i
JOIN author_institutions ai ON ai.institution_id=i.institution_id
GROUP BY i.country_code ORDER BY papers DESC;
-- 10 Average citations: open access vs closed
SELECT is_open_access,COUNT(*) AS papers,ROUND(AVG(cited_by_count),1) AS avg_citations
FROM works GROUP BY is_open_access;
-- 11 Search titles
SELECT title,publication_year,cited_by_count FROM works
WHERE LOWER(title) LIKE '%learning%' ORDER BY cited_by_count DESC;
-- 12 Data-quality check: missing DOI or year
SELECT title,doi,publication_year FROM works WHERE doi IS NULL OR publication_year IS NULL;
