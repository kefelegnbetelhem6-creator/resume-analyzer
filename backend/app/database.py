# backend/app/database.py
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# ----------------------------------------------------------------------
# Load environment variables (optional .env file)
# ----------------------------------------------------------------------
# NOTE: The original code had an extra parenthesis that caused a SyntaxError.
env_path = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env"
)
load_dotenv(dotenv_path=env_path)

# ----------------------------------------------------------------------
# Database connection
# NOTE: The project uses machine‑learning tools, but it doesn’t use a model that was trained specifically for this project.
# It finds skills by looking for matching words in the resume, then compares the resume with job descriptions using TF‑IDF and cosine similarity.


# ----------------------------------------------------------------------
DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resume_app.db"
)
DATABASE_URL = os.getenv("DATABASE_URL")

# Fall back to SQLite if no external DB URL is provided.
if not DATABASE_URL or "YOUR_PASSWORD" in DATABASE_URL:
    DATABASE_URL = f"sqlite:///{DEFAULT_DB_PATH}"

# SQLite needs `check_same_thread=False` for FastAPI's async workers.
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        DATABASE_URL, connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """FastAPI dependency that provides a DB session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
