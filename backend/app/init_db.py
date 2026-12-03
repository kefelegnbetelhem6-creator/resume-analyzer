import hashlib
from app.database import engine, Base, SessionLocal
from app.models import User, UserToken, Job

INITIAL_JOBS = [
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


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
    """Create database tables and seed initial demo users and jobs."""
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # 1. Seed demo user 1: demo@example.com
        demo1_email = "demo@example.com"
        demo1 = db.query(User).filter(User.email == demo1_email).first()
        if not demo1:
            demo1 = User(
                id="usr_demo_engineer",
                email=demo1_email,
                name="Alex Chen",
                avatar="👤",
                bio="Full-Stack Software Engineer",
                password_hash=hash_password("demo123")
            )
            db.add(demo1)
            db.flush()

        # Seed demo token 1
        demo1_token = "token_demo_session_777"
        token1 = db.query(UserToken).filter(UserToken.token == demo1_token).first()
        if not token1:
            db.add(UserToken(token=demo1_token, user_id=demo1.id))

        # 2. Seed demo user 2: demo@cute.dev
        demo2_email = "demo@cute.dev"
        demo2 = db.query(User).filter(User.email == demo2_email).first()
        if not demo2:
            demo2 = User(
                id="usr_demo_legacy",
                email=demo2_email,
                name="Alex Chen",
                avatar="👤",
                bio="Full-Stack Software Engineer",
                password_hash=hash_password("mochi123")
            )
            db.add(demo2)
            db.flush()

        # Seed demo token 2
        demo2_token = "cute_token_mochi_demo_777"
        token2 = db.query(UserToken).filter(UserToken.token == demo2_token).first()
        if not token2:
            db.add(UserToken(token=demo2_token, user_id=demo2.id))

        # 3. Seed jobs if empty
        jobs_count = db.query(Job).count()
        if jobs_count == 0:
            for job_item in INITIAL_JOBS:
                db_job = Job(
                    title=job_item["title"],
                    company=job_item.get("company", "Tech Partner"),
                    location=job_item.get("location", "Remote"),
                    work_type=job_item.get("work_type", "Remote"),
                    experience_level=job_item.get("experience_level", "Mid-Level"),
                    salary_range=job_item.get("salary_range", "Competitive"),
                    description=job_item["description"],
                    required_skills=job_item.get("required_skills", [])
                )
                db.add(db_job)

        db.commit()
        print("[SUCCESS] SQLite Database initialized with tables, demo users, and jobs!")
    except Exception as e:
        db.rollback()
        print(f"[ERROR] Database initialization failed: {e}")
        raise e
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
