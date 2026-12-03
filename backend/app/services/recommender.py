"""Job recommender.

How it works (honest description):
  1. Skills are found in the resume by keyword matching (extractor.py).
  2. The resume is compared with each job description using TF-IDF vectors and
     cosine similarity (implemented here in pure Python, no extra libraries).
  3. Final score = 60% text similarity + 40% matched required skills.

The supervised ML model (resume -> job category) is NOT here: see
app/services/classifier.py and ml/train_model.py.
"""

import math
import re
from collections import Counter
from typing import Dict, List

from app.services.extractor import extract_skills


def _tokenize(text: str) -> List[str]:
    return [t.lower() for t in re.findall(r"[A-Za-z0-9+#.]+", text)]


def _compute_idf(corpus: List[List[str]]) -> Dict[str, float]:
    n_docs = len(corpus)
    df: Counter = Counter()
    for tokens in corpus:
        df.update(set(tokens))
    return {term: math.log((n_docs + 1) / (freq + 1)) + 1 for term, freq in df.items()}


def _tf_idf_vector(tokens: List[str], idf: Dict[str, float]) -> Dict[str, float]:
    tf = Counter(tokens)
    total = sum(tf.values()) or 1
    return {term: (count / total) * idf.get(term, 0.0) for term, count in tf.items()}


def _cosine_similarity(a: Dict[str, float], b: Dict[str, float]) -> float:
    dot = sum(a[t] * b[t] for t in set(a) & set(b))
    na = math.sqrt(sum(v * v for v in a.values()))
    nb = math.sqrt(sum(v * v for v in b.values()))
    return dot / (na * nb) if na and nb else 0.0


JOB_DATABASE = [
    {
        "id": 1,
        "title": "Python Developer",
        "company": "TechNova Solutions",
        "location": "San Francisco, CA",
        "work_type": "Remote",
        "experience_level": "Mid-Level",
        "salary_range": "$110,000 - $140,000",
        "description": (
            "Develop high-performance Python services using FastAPI, Django, REST API, "
            "SQL, PostgreSQL, Docker and Git in a microservices environment."
        ),
        "required_skills": [
            "Python", "FastAPI", "SQL", "PostgreSQL", "REST API", "Docker", "Git"
        ]
    },
    {
        "id": 2,
        "title": "Machine Learning Engineer",
        "company": "NeuralGrid AI",
        "location": "New York, NY",
        "work_type": "Hybrid",
        "experience_level": "Senior",
        "salary_range": "$145,000 - $180,000",
        "description": (
            "Build and scale machine learning models using Python, scikit-learn, "
            "Pandas, NumPy, PyTorch, deep learning and natural language processing."
        ),
        "required_skills": [
            "Python", "Machine Learning", "PyTorch", "Scikit-learn", "Pandas", "NumPy"
        ]
    },
    {
        "id": 3,
        "title": "Frontend Developer",
        "company": "PixelCraft Labs",
        "location": "Austin, TX",
        "work_type": "Remote",
        "experience_level": "Mid-Level",
        "salary_range": "$95,000 - $125,000",
        "description": (
            "Build sleek, responsive web applications using React, JavaScript, "
            "TypeScript, HTML, CSS, TailwindCSS and REST API integration."
        ),
        "required_skills": [
            "React", "JavaScript", "TypeScript", "HTML", "CSS", "TailwindCSS", "REST API"
        ]
    },
    {
        "id": 4,
        "title": "Full Stack Engineer",
        "company": "OmniStack Systems",
        "location": "Seattle, WA",
        "work_type": "Remote",
        "experience_level": "Senior",
        "salary_range": "$135,000 - $170,000",
        "description": (
            "Design end-to-end architectures using React, Node.js, Python, "
            "FastAPI, PostgreSQL, Redis, Docker and cloud infrastructure."
        ),
        "required_skills": [
            "Python", "React", "JavaScript", "FastAPI", "Node.js", "PostgreSQL", "Docker"
        ]
    },
    {
        "id": 5,
        "title": "Data Analyst",
        "company": "Apex Analytics",
        "location": "Chicago, IL",
        "work_type": "Hybrid",
        "experience_level": "Junior - Mid",
        "salary_range": "$85,000 - $110,000",
        "description": (
            "Analyze and visualize datasets using Python, SQL, Pandas, NumPy, "
            "statistical modeling, Tableau and interactive business dashboards."
        ),
        "required_skills": [
            "Python", "SQL", "Pandas", "NumPy", "Data Analysis", "Communication"
        ]
    },
    {
        "id": 6,
        "title": "NLP & LLM Engineer",
        "company": "CognitiveAI",
        "location": "Boston, MA",
        "work_type": "Remote",
        "experience_level": "Senior",
        "salary_range": "$150,000 - $195,000",
        "description": (
            "Develop generative AI and natural language processing pipelines using Python, "
            "NLP, PyTorch, Transformers, HuggingFace, LLMs and LangChain."
        ),
        "required_skills": [
            "Python", "NLP", "PyTorch", "Transformers", "LLMs", "LangChain"
        ]
    },
    {
        "id": 7,
        "title": "DevOps & Cloud Engineer",
        "company": "CloudForge Dynamics",
        "location": "Denver, CO",
        "work_type": "Remote",
        "experience_level": "Mid - Senior",
        "salary_range": "$125,000 - $160,000",
        "description": (
            "Automate cloud deployments and orchestrations using Docker, Kubernetes, "
            "AWS, CI/CD pipelines, Linux, Terraform and Git."
        ),
        "required_skills": [
            "Docker", "Kubernetes", "AWS", "CI/CD", "Linux", "Git", "Python"
        ]
    },
    {
        "id": 8,
        "title": "Data Engineer",
        "company": "DataStream Corp",
        "location": "Atlanta, GA",
        "work_type": "Hybrid",
        "experience_level": "Mid-Level",
        "salary_range": "$120,000 - $150,000",
        "description": (
            "Build robust data pipelines and warehousing systems with Python, SQL, "
            "PostgreSQL, Pandas, Redis, Docker and cloud data lakes."
        ),
        "required_skills": [
            "Python", "SQL", "PostgreSQL", "Pandas", "Docker", "Git"
        ]
    }
]


def recommend_jobs(resume_text: str, user_skills: list = None, top_n: int = 5):
    if not resume_text or not resume_text.strip():
        return []

    if user_skills is None:
        user_skills = extract_skills(resume_text)

    user_skills_lower = {s.lower() for s in user_skills}

    job_texts = [
        job["title"] + " " + job["description"] + " " + " ".join(job["required_skills"])
        for job in JOB_DATABASE
    ]

    tokens_corpus = [_tokenize(t) for t in [resume_text] + job_texts]
    idf = _compute_idf(tokens_corpus)
    resume_vec = _tf_idf_vector(tokens_corpus[0], idf)
    scores = [_cosine_similarity(resume_vec, _tf_idf_vector(toks, idf)) for toks in tokens_corpus[1:]]

    recommendations = []
    for job, text_score in zip(JOB_DATABASE, scores):
        req_skills = job["required_skills"]
        matched = [s for s in req_skills if s.lower() in user_skills_lower]
        missing = [s for s in req_skills if s.lower() not in user_skills_lower]
        skill_ratio = (len(matched) / len(req_skills)) if req_skills else 0.0

        # Weighted composite score: 60% text similarity + 40% hard skill match
        composite_score = round((float(text_score) * 100 * 0.6) + (skill_ratio * 100 * 0.4), 1)

        recommendations.append({
            "job_id": job["id"],
            "title": job["title"],
            "company": job.get("company", "Tech Partner"),
            "location": job.get("location", "Remote"),
            "work_type": job.get("work_type", "Remote"),
            "experience_level": job.get("experience_level", "Mid-Level"),
            "salary_range": job.get("salary_range", "Competitive"),
            "description": job["description"],
            "required_skills": req_skills,
            "matched_skills": matched,
            "missing_skills": missing,
            "skill_match_percentage": round(skill_ratio * 100, 1),
            "similarity_score": max(5.0, min(99.0, composite_score)),
        })

    recommendations.sort(key=lambda item: item["similarity_score"], reverse=True)
    return recommendations[:max(1, top_n)]
