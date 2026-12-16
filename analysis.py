"""Pandas analysis + charts. Answers questions, not only storage."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from database import connect
OUT=os.path.join(os.path.dirname(__file__),"output")
def analyse(path=None):
    os.makedirs(OUT,exist_ok=True)
    with connect(path) as c:
        works=pd.read_sql("SELECT * FROM works",c)
        years=pd.read_sql("""SELECT publication_year,COUNT(*) papers,ROUND(AVG(cited_by_count),1) avg_citations,
          SUM(is_open_access) open_access FROM works GROUP BY publication_year ORDER BY publication_year""",c)
        topics=pd.read_sql("""SELECT t.topic_name,COUNT(DISTINCT wt.work_id) papers,
          ROUND(AVG(w.cited_by_count),1) avg_citations FROM topics t
          JOIN work_topics wt ON wt.topic_id=t.topic_id JOIN works w ON w.work_id=wt.work_id
          GROUP BY t.topic_name ORDER BY papers DESC""",c)
        inst=pd.read_sql("""SELECT i.institution_name,i.country_code,COUNT(DISTINCT ai.work_id) papers,
          SUM(w.cited_by_count) citations FROM institutions i
          JOIN author_institutions ai ON ai.institution_id=i.institution_id
          JOIN works w ON w.work_id=ai.work_id GROUP BY i.institution_name,i.country_code
          ORDER BY papers DESC,citations DESC""",c)
        top=pd.read_sql("""SELECT title,publication_year,cited_by_count,is_open_access,doi
          FROM works ORDER BY cited_by_count DESC LIMIT 10""",c)
    for name,df in [("papers_by_year",years),("papers_by_topic",topics),
                    ("papers_by_institution",inst),("top_cited",top)]:
        df.to_csv(os.path.join(OUT,name+".csv"),index=False)
    if not years.empty:
        ax=years.plot(x="publication_year",y="papers",kind="bar",legend=False,color="#2563eb")
        ax.set_title("Papers by year"); ax.set_xlabel("Year"); ax.set_ylabel("Papers")
        plt.tight_layout(); plt.savefig(os.path.join(OUT,"papers_by_year.png"),dpi=180); plt.close()
    if not topics.empty:
        ax=topics.sort_values("papers").plot(x="topic_name",y="papers",kind="barh",legend=False,color="#059669")
        ax.set_title("Papers by topic"); ax.set_xlabel("Papers"); ax.set_ylabel("")
        plt.tight_layout(); plt.savefig(os.path.join(OUT,"papers_by_topic.png"),dpi=180); plt.close()
    summary={"works":len(works),"open_access":int(works.is_open_access.sum()) if len(works) else 0,
             "avg_citations":round(float(works.cited_by_count.mean()),1) if len(works) else 0,
             "years":years.to_dict("records"),"topics":topics.to_dict("records"),
             "institutions":inst.to_dict("records"),"top_cited":top.to_dict("records")}
    with open(os.path.join(OUT,"summary.txt"),"w") as f:
        f.write(f"Works analysed: {summary['works']}\nOpen access: {summary['open_access']}\n")
        f.write(f"Average citations: {summary['avg_citations']}\n\nPapers by year\n{years.to_string(index=False)}\n")
        f.write(f"\nPapers by topic\n{topics.to_string(index=False)}\n\nInstitutions\n{inst.to_string(index=False)}\n")
        f.write(f"\nMost cited\n{top.to_string(index=False)}\n")
    return summary
