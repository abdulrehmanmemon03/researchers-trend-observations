import os,sys,tempfile,unittest
sys.path.insert(0,os.path.dirname(os.path.dirname(__file__)))
from crawler import parse_work
from database import connect,create_schema,upsert_work
from demo_data import seed_demo
class T(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.db=os.path.join(self.tmp.name,"t.db"); create_schema(self.db)
 def tearDown(self): self.tmp.cleanup()
 def test_parse(self):
  w=parse_work({"id":"W1","doi":"https://doi.org/10.1/x","title":"T","publication_year":2024,
   "cited_by_count":5,"open_access":{"is_oa":True,"oa_status":"gold"},
   "authorships":[{"author":{"id":"A1","display_name":"Sara"},"institutions":[{"id":"I1","display_name":"Uni","country_code":"IT"}]}],
   "topics":[{"id":"T1","display_name":"ML","score":.9}]})
  self.assertEqual(w["doi"],"10.1/x"); self.assertEqual(w["authors"][0]["institutions"][0]["name"],"Uni")
 def test_no_duplicate_and_stale_links(self):
  base={"openalex_id":"W1","doi":"10.1/x","title":"T","authors":[{"openalex_id":"A1","name":"Old"}],"topics":[]}
  upsert_work(base,self.db); base["authors"]=[{"openalex_id":"A2","name":"New"}]; upsert_work(base,self.db)
  with connect(self.db) as c:
   self.assertEqual(c.execute("SELECT COUNT(*) FROM works").fetchone()[0],1)
   self.assertEqual(c.execute("SELECT COUNT(*) FROM work_authors").fetchone()[0],1)
 def test_demo_idempotent(self):
  seed_demo(self.db); seed_demo(self.db)
  with connect(self.db) as c:
   self.assertEqual(c.execute("SELECT COUNT(*) FROM works WHERE source='demo'").fetchone()[0],14)
if __name__=="__main__": unittest.main()
