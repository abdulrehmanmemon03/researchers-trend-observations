"""Clearly-labelled demo records so the project runs offline.
They are examples for demonstration, not claimed as live OpenAlex data."""
from database import upsert_work
U=[("University of Naples Federico II","IT"),("Politecnico di Milano","IT"),("University of Bologna","IT"),("University of Oxford","GB")]
T=[("Machine Learning","Computer Science"),("Data Management","Computer Science"),("Natural Language Processing","Computer Science"),("Health Informatics","Medicine")]
ROWS=[
 ("Learning from Research Data at Scale",2021,142,1,0,0),("Databases for Scientific Publications",2021,88,0,1,1),
 ("Neural Models for Text Understanding",2022,210,1,3,2),("Open Access and Research Visibility",2022,64,1,2,1),
 ("Responsible Machine Learning in Practice",2023,176,1,0,0),("Knowledge Graphs for Universities",2023,97,0,1,1),
 ("Large Language Models for Literature Search",2023,301,1,3,2),("Clinical Data Pipelines and Privacy",2024,119,1,2,3),
 ("Topic Trends in Data Science",2024,73,1,0,0),("Citation Networks and Collaboration",2024,156,0,3,1),
 ("Multimodal Learning for Documents",2025,48,1,1,2),("AI Assistants for Research Discovery",2025,92,1,0,0),
 ("Federated Learning for Hospitals",2025,67,1,2,3),("Reproducible Data Workflows",2025,39,1,1,1)]
def seed_demo(path=None):
    for i,(title,year,cites,oa,uni,topic) in enumerate(ROWS,1):
        upsert_work({"openalex_id":f"demo-work-{i}","doi":f"10.5555/trend.demo.{i:03d}","title":title,
          "publication_year":year,"publication_date":str(year),"work_type":"article","cited_by_count":cites,
          "is_open_access":bool(oa),"oa_status":"gold" if oa else "closed","source_name":"Demo Journal",
          "landing_page_url":None,"source":"demo",
          "authors":[{"openalex_id":f"demo-author-{i}","name":f"Demo Researcher {i}","institutions":[
              {"openalex_id":f"demo-inst-{uni}","name":U[uni][0],"country_code":U[uni][1],"type":"education"}]},
             {"openalex_id":f"demo-author-{i+20}","name":f"Demo Collaborator {i}","institutions":[
              {"openalex_id":f"demo-inst-{(uni+1)%4}","name":U[(uni+1)%4][0],"country_code":U[(uni+1)%4][1],"type":"education"}]}],
          "topics":[{"openalex_id":f"demo-topic-{topic}","name":T[topic][0],"field":T[topic][1],"domain":"Physical Sciences","score":0.9}]},path)
    return len(ROWS)
