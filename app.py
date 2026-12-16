"""Streamlit dashboard for Research Trend Observatory.
Run locally: streamlit run app.py
Deploy: push to GitHub, then Streamlit Community Cloud -> New app -> app.py
"""
import os, shutil, sqlite3
import pandas as pd
import streamlit as st
from database import DB_PATH, create_schema
from demo_data import seed_demo
from collect_real_data import collect

st.set_page_config(page_title="Research Trend Observatory", layout="wide")
# If a real database was uploaded to the repo root, use it.
_root_db = os.path.join(os.path.dirname(__file__), "research_trends.db")
if os.path.exists(_root_db) and not os.path.exists(DB_PATH):
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    shutil.copy(_root_db, DB_PATH)
create_schema()
# Cloud filesystem is temporary: seed labelled demo data if DB is empty.
with sqlite3.connect(DB_PATH) as c:
    if c.execute("SELECT COUNT(*) FROM works").fetchone()[0] == 0:
        seed_demo()

@st.cache_data(ttl=300)
def load(sql, params=()):
    with sqlite3.connect(DB_PATH) as c:
        return pd.read_sql(sql, c, params=params)

st.title("Research Trend Observatory")
st.caption("Researchers' publications collected with OpenAlex, stored in SQL, explored here. Demo records are labelled in the data source column.")

works = load("SELECT * FROM works ORDER BY cited_by_count DESC")
years = sorted(works.publication_year.dropna().unique().tolist())
topics = load("SELECT DISTINCT topic_name FROM topics ORDER BY topic_name").topic_name.tolist()
insts = load("SELECT DISTINCT institution_name FROM institutions ORDER BY institution_name").institution_name.tolist()

with st.sidebar:
    st.header("Live crawl")
    st.write("Collect real papers now from Crossref + OpenAlex and rebuild the database.")
    crawl_rows = st.number_input("Papers to crawl", 10, 200, 100, step=10)
    if st.button("Crawl real data now"):
        bar = st.progress(0, text="Starting crawl...")
        def _progress(saved, target, title):
            bar.progress(saved / target, text=f"{saved}/{target}: {title[:60]}")
        try:
            saved = collect(target=int(crawl_rows), output=DB_PATH, progress=_progress)
            st.cache_data.clear()
            st.success(f"Crawled {saved} real papers. Reloading...")
            st.rerun()
        except Exception as e:
            st.error(f"Crawl failed: {e}")
    st.header("Filters")
    search = st.text_input("Search title")
    year_range = st.slider("Year range", int(min(years)), int(max(years)),
                           (int(min(years)), int(max(years)))) if years else None
    topic = st.selectbox("Topic", ["All"] + topics)
    inst = st.selectbox("Institution", ["All"] + insts)
    oa_only = st.checkbox("Open access only")

sql = """SELECT DISTINCT w.title,w.publication_year,w.cited_by_count,w.is_open_access,
         w.doi,w.source_name,w.source FROM works w
         LEFT JOIN work_topics wt ON wt.work_id=w.work_id
         LEFT JOIN topics t ON t.topic_id=wt.topic_id
         LEFT JOIN author_institutions ai ON ai.work_id=w.work_id
         LEFT JOIN institutions i ON i.institution_id=ai.institution_id WHERE 1=1"""
params = []
if search:
    sql += " AND LOWER(w.title) LIKE ?"; params.append(f"%{search.lower()}%")
if year_range:
    sql += " AND w.publication_year BETWEEN ? AND ?"; params += list(year_range)
if topic != "All":
    sql += " AND t.topic_name=?"; params.append(topic)
if inst != "All":
    sql += " AND i.institution_name=?"; params.append(inst)
if oa_only:
    sql += " AND w.is_open_access=1"
sql += " ORDER BY w.cited_by_count DESC"
filtered = load(sql, tuple(params))

c1,c2,c3,c4 = st.columns(4)
c1.metric("Papers shown", len(filtered))
c2.metric("Open access", int(filtered.is_open_access.sum()) if len(filtered) else 0)
c3.metric("Average citations", round(float(filtered.cited_by_count.mean()),1) if len(filtered) else 0)
c4.metric("Most cited", int(filtered.cited_by_count.max()) if len(filtered) else 0)

left,right = st.columns(2)
by_year = load("SELECT publication_year,COUNT(*) papers FROM works GROUP BY publication_year ORDER BY publication_year")
by_topic = load("""SELECT t.topic_name,COUNT(DISTINCT wt.work_id) papers FROM topics t
                   JOIN work_topics wt ON wt.topic_id=t.topic_id GROUP BY t.topic_name ORDER BY papers DESC""")
with left:
    st.subheader("Papers by year"); st.bar_chart(by_year.set_index("publication_year"))
with right:
    st.subheader("Papers by topic"); st.bar_chart(by_topic.set_index("topic_name"))

st.subheader("Leading institutions")
st.dataframe(load("""SELECT i.institution_name,i.country_code,COUNT(DISTINCT ai.work_id) papers,
                     SUM(w.cited_by_count) citations FROM institutions i
                     JOIN author_institutions ai ON ai.institution_id=i.institution_id
                     JOIN works w ON w.work_id=ai.work_id
                     GROUP BY i.institution_name,i.country_code ORDER BY papers DESC"""),
             use_container_width=True)

st.subheader("Papers")
st.dataframe(filtered, use_container_width=True)
st.download_button("Download filtered CSV", filtered.to_csv(index=False),
                   "filtered_papers.csv", "text/csv")

st.subheader("SQL explorer (read-only SELECT)")
query = st.text_area("Write a SELECT query",
    "SELECT publication_year, COUNT(*) AS papers FROM works GROUP BY publication_year ORDER BY publication_year")
if st.button("Run query"):
    if query.strip().lower().startswith("select"):
        try: st.dataframe(load(query), use_container_width=True)
        except Exception as e: st.error(str(e))
    else:
        st.warning("Only SELECT queries are allowed here.")
