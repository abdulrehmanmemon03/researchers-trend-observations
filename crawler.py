"""Collect works from OpenAlex. Metadata only; no full-text download."""
import os,time,requests
from database import upsert_work
API_URL="https://api.openalex.org/works"
SELECT="id,doi,title,publication_year,publication_date,type,cited_by_count,open_access,primary_location,authorships,topics"
def parse_work(item):
    if not item.get("title"): return None
    authors=[]
    for a in item.get("authorships") or []:
        person=a.get("author") or {}
        if not person.get("display_name"): continue
        authors.append({"openalex_id":person.get("id"),"name":person["display_name"],
          "orcid":person.get("orcid"),"is_corresponding":a.get("is_corresponding",False),
          "institutions":[{"openalex_id":i.get("id"),"name":i.get("display_name"),
            "country_code":i.get("country_code"),"type":i.get("type")}
            for i in a.get("institutions") or [] if i.get("display_name")]})
    topics=[{"openalex_id":t.get("id"),"name":t.get("display_name"),"score":t.get("score"),
             "field":(t.get("field") or {}).get("display_name"),
             "domain":(t.get("domain") or {}).get("display_name")}
            for t in item.get("topics") or [] if t.get("display_name")]
    loc=item.get("primary_location") or {}; src=loc.get("source") or {}; oa=item.get("open_access") or {}
    doi=(item.get("doi") or "").replace("https://doi.org/","") or None
    return {"openalex_id":item.get("id"),"doi":doi,"title":item["title"],
      "publication_year":item.get("publication_year"),"publication_date":item.get("publication_date"),
      "work_type":item.get("type"),"cited_by_count":item.get("cited_by_count",0),
      "is_open_access":oa.get("is_oa",False),"oa_status":oa.get("oa_status"),
      "source_name":src.get("display_name"),"landing_page_url":loc.get("landing_page_url"),
      "authors":authors,"topics":topics,"source":"openalex"}
def crawl(query="data science",rows=100,email=None,api_key=None,path=None):
    rows=max(1,min(int(rows),500)); cursor="*"; saved=0
    headers={"User-Agent":"ResearchTrendObservatory/1.0 (student project)"}
    while saved<rows and cursor:
        params={"search":query,"per-page":min(100,rows-saved),"cursor":cursor,"select":SELECT}
        if email: params["mailto"]=email
        key=api_key or os.environ.get("OPENALEX_API_KEY")
        if key: params["api_key"]=key
        for attempt in range(4):
            r=requests.get(API_URL,params=params,headers=headers,timeout=30)
            if r.status_code!=429: break
            time.sleep(min(2**attempt*2,20))
        r.raise_for_status(); data=r.json()
        for item in data.get("results",[]):
            w=parse_work(item)
            if w: upsert_work(w,path); saved+=1
        cursor=(data.get("meta") or {}).get("next_cursor")
        if not data.get("results"): break
    return saved
