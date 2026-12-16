"""SQLite layer: works, authors, institutions, topics and link tables."""
import os, sqlite3
DB_PATH=os.path.join(os.path.dirname(__file__),"data","research_trends.db")
def connect(path=None):
    path=path or DB_PATH
    os.makedirs(os.path.dirname(path),exist_ok=True)
    conn=sqlite3.connect(path); conn.row_factory=sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON"); return conn
def create_schema(path=None):
    with connect(path) as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS works(
          work_id INTEGER PRIMARY KEY AUTOINCREMENT,
          openalex_id TEXT UNIQUE, doi TEXT UNIQUE, title TEXT NOT NULL,
          publication_year INTEGER, publication_date TEXT, work_type TEXT,
          cited_by_count INTEGER NOT NULL DEFAULT 0,
          is_open_access INTEGER NOT NULL DEFAULT 0, oa_status TEXT,
          source_name TEXT, landing_page_url TEXT, source TEXT NOT NULL DEFAULT 'openalex');
        CREATE TABLE IF NOT EXISTS authors(
          author_id INTEGER PRIMARY KEY AUTOINCREMENT,
          openalex_id TEXT UNIQUE, author_name TEXT NOT NULL, orcid TEXT);
        CREATE TABLE IF NOT EXISTS institutions(
          institution_id INTEGER PRIMARY KEY AUTOINCREMENT,
          openalex_id TEXT UNIQUE, institution_name TEXT NOT NULL,
          country_code TEXT, institution_type TEXT);
        CREATE TABLE IF NOT EXISTS topics(
          topic_id INTEGER PRIMARY KEY AUTOINCREMENT,
          openalex_id TEXT UNIQUE, topic_name TEXT NOT NULL, field_name TEXT, domain_name TEXT);
        CREATE TABLE IF NOT EXISTS work_authors(
          work_id INTEGER NOT NULL, author_id INTEGER NOT NULL,
          author_order INTEGER NOT NULL, is_corresponding INTEGER NOT NULL DEFAULT 0,
          PRIMARY KEY(work_id,author_id),
          FOREIGN KEY(work_id) REFERENCES works(work_id) ON DELETE CASCADE,
          FOREIGN KEY(author_id) REFERENCES authors(author_id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS author_institutions(
          work_id INTEGER NOT NULL, author_id INTEGER NOT NULL, institution_id INTEGER NOT NULL,
          PRIMARY KEY(work_id,author_id,institution_id),
          FOREIGN KEY(work_id) REFERENCES works(work_id) ON DELETE CASCADE,
          FOREIGN KEY(author_id) REFERENCES authors(author_id) ON DELETE CASCADE,
          FOREIGN KEY(institution_id) REFERENCES institutions(institution_id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS work_topics(
          work_id INTEGER NOT NULL, topic_id INTEGER NOT NULL, score REAL,
          PRIMARY KEY(work_id,topic_id),
          FOREIGN KEY(work_id) REFERENCES works(work_id) ON DELETE CASCADE,
          FOREIGN KEY(topic_id) REFERENCES topics(topic_id) ON DELETE CASCADE);
        CREATE INDEX IF NOT EXISTS idx_works_year ON works(publication_year);
        CREATE INDEX IF NOT EXISTS idx_works_cited ON works(cited_by_count);
        CREATE INDEX IF NOT EXISTS idx_authors_name ON authors(author_name);
        CREATE INDEX IF NOT EXISTS idx_topics_name ON topics(topic_name);
        """)
def _id(c,table,openalex_id,insert_sql,params):
    if openalex_id:
        row=c.execute(f"SELECT {table[:-1]}_id FROM {table} WHERE openalex_id=?",(openalex_id,)).fetchone()
        if row: return row[0]
    return c.execute(insert_sql,params).lastrowid
def upsert_work(w,path=None):
    with connect(path) as c:
        key=w.get("openalex_id"); doi=w.get("doi")
        row=None
        if key: row=c.execute("SELECT work_id FROM works WHERE openalex_id=?",(key,)).fetchone()
        if not row and doi: row=c.execute("SELECT work_id FROM works WHERE doi=?",(doi,)).fetchone()
        vals=(key,doi,w["title"],w.get("publication_year"),w.get("publication_date"),w.get("work_type"),
              int(w.get("cited_by_count") or 0),1 if w.get("is_open_access") else 0,w.get("oa_status"),
              w.get("source_name"),w.get("landing_page_url"),w.get("source","openalex"))
        if row:
            wid=row[0]
            c.execute("""UPDATE works SET openalex_id=?,doi=?,title=?,publication_year=?,publication_date=?,
              work_type=?,cited_by_count=?,is_open_access=?,oa_status=?,source_name=?,landing_page_url=?,source=?
              WHERE work_id=?""",vals+(wid,))
            c.execute("DELETE FROM work_authors WHERE work_id=?",(wid,))
            c.execute("DELETE FROM author_institutions WHERE work_id=?",(wid,))
            c.execute("DELETE FROM work_topics WHERE work_id=?",(wid,))
        else:
            wid=c.execute("""INSERT INTO works(openalex_id,doi,title,publication_year,publication_date,work_type,
              cited_by_count,is_open_access,oa_status,source_name,landing_page_url,source)
              VALUES(?,?,?,?,?,?,?,?,?,?,?,?)""",vals).lastrowid
        for order,a in enumerate(w.get("authors",[]),1):
            aid=_id(c,"authors",a.get("openalex_id"),
                    "INSERT INTO authors(openalex_id,author_name,orcid) VALUES(?,?,?)",
                    (a.get("openalex_id"),a["name"],a.get("orcid")))
            c.execute("INSERT OR IGNORE INTO work_authors VALUES(?,?,?,?)",
                      (wid,aid,order,1 if a.get("is_corresponding") else 0))
            for inst in a.get("institutions",[]):
                iid=_id(c,"institutions",inst.get("openalex_id"),
                        "INSERT INTO institutions(openalex_id,institution_name,country_code,institution_type) VALUES(?,?,?,?)",
                        (inst.get("openalex_id"),inst["name"],inst.get("country_code"),inst.get("type")))
                c.execute("INSERT OR IGNORE INTO author_institutions VALUES(?,?,?)",(wid,aid,iid))
        for t in w.get("topics",[]):
            tid=_id(c,"topics",t.get("openalex_id"),
                    "INSERT INTO topics(openalex_id,topic_name,field_name,domain_name) VALUES(?,?,?,?)",
                    (t.get("openalex_id"),t["name"],t.get("field"),t.get("domain")))
            c.execute("INSERT OR REPLACE INTO work_topics VALUES(?,?,?)",(wid,tid,t.get("score")))
        return wid
