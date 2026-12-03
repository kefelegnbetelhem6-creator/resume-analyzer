
from app.services.recommender import recommend_jobs

resume = """
Python developer with experience in FastAPI, React, SQL,
machine learning, NLP and data analysis.
"""

results = recommend_jobs(resume, top_n=3)

for job in results:
    print(f"\nJob: {job['title']}")
    print(f"Similarity: {job['similarity_score']}%")
    print(f"Skills: {', '.join(job['required_skills'])}")