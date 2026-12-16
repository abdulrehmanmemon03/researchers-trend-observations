import argparse
from analysis import analyse
from crawler import crawl
from database import connect, create_schema
from demo_data import seed_demo

def summary():
    with connect() as c:
        def q(sql):
            return c.execute(sql).fetchone()[0]
        live = q("SELECT COUNT(*) FROM works WHERE source='openalex'")
        demo = q("SELECT COUNT(*) FROM works WHERE source='demo'")
        print(f"Works: {q('SELECT COUNT(*) FROM works')} (live={live}, demo={demo})")
        print("Authors:", q("SELECT COUNT(*) FROM authors"),
              "| Institutions:", q("SELECT COUNT(*) FROM institutions"),
              "| Topics:", q("SELECT COUNT(*) FROM topics"))

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Research Trend Observatory")
    p.add_argument("--query", default="data science")
    p.add_argument("--rows", type=int, default=100)
    p.add_argument("--email")
    p.add_argument("--offline", action="store_true", help="Use labelled demo data")
    a = p.parse_args()
    create_schema()
    if a.offline:
        print("Demo records loaded:", seed_demo())
    else:
        try:
            print("OpenAlex records processed:", crawl(a.query, a.rows, a.email))
        except Exception as e:
            print("Live OpenAlex collection unavailable:", e)
            print("Loading labelled demo data so analysis and demo still run.")
            seed_demo()
    s = analyse()
    summary()
    print("Open access:", s["open_access"], "| Average citations:", s["avg_citations"])
    print("Charts and CSV files written to output/")
