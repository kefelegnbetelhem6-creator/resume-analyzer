import hashlib
import os
import sys
import uuid
from contextlib import asynccontextmanager
from typing import List, Optional, Dict, Any

from fastapi import FastAPI, HTTPException, UploadFile, File, Header, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database import engine, get_db, SessionLocal
from app.models import User, UserToken, SavedJob, Job, ResumeAnalysis
from app.init_db import init_db
from app.services.parser import extract_text_from_pdf
from app.services.extractor import analyze_resume
from app.services.recommender import recommend_jobs, JOB_DATABASE
from app.services.embedding_recommender import rank_jobs_embedding
from app.services.extractor import extract_skills
from app.services.cv_templates import get_cv_template
from app.services.classifier import predict_category

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize SQLite database and seed initial demo users/jobs on startup
    init_db()
    yield


app = FastAPI(
    title="Resume Analyzer and Job Recommendation System",
    description="AI-powered resume analysis and job recommendation API with persistent SQLite database & SQLAlchemy ORM",
    version="2.0.0",
    lifespan=lifespan
)

# Enable CORS for frontend applications (Vite dev server, localhost, etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class LoginRequest(BaseModel):
    email: str = Field(..., description="User's email address")
    password: str = Field(..., min_length=4, description="User's password")


class RegisterRequest(BaseModel):
    name: str = Field(default="Candidate", min_length=1, max_length=50)
    email: str = Field(..., description="User's email address")
    password: str = Field(..., min_length=4, description="User's password")
    avatar: str = Field(default="👤", max_length=10)
    bio: Optional[str] = Field(default="Software Engineer")


class SavedJobItem(BaseModel):
    job_id: Any
    title: str
    company: str
    location: Optional[str] = "Remote"
    work_type: Optional[str] = "Remote"
    salary_range: Optional[str] = None
    similarity_score: Optional[float] = None
    description: Optional[str] = ""
    required_skills: Optional[List[str]] = []
    matched_skills: Optional[List[str]] = []
    missing_skills: Optional[List[str]] = []


class RecommendationRequest(BaseModel):
    resume_text: str = Field(
        ...,
        min_length=1,
        description="Text extracted or pasted from the user's resume"
    )
    top_n: int = Field(default=5, ge=1, le=10)


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Resolve logged-in user from the Bearer token in the database."""
    if not authorization:
        return None
    token_str = authorization.replace("Bearer ", "").strip()
    token_record = db.query(UserToken).filter(UserToken.token == token_str).first()
    if token_record:
        return token_record.user
    return None


@app.get("/")
def root():
    return {
        "message": "Resume Analyzer and Job Recommendation System API is running",
        "database": "SQLite (SQLAlchemy ORM)",
        "docs_url": "/docs"
    }


@app.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        users_count = db.query(User).count()
        jobs_count = db.query(Job).count()
        saved_jobs_count = db.query(SavedJob).count()
        analyses_count = db.query(ResumeAnalysis).count()

        return {
            "status": "healthy",
            "database": {
                "engine": "SQLite",
                "orm": "SQLAlchemy 2.0",
                "persistence": "Persistent on disk (resume_app.db)",
                "total_users": users_count,
                "total_jobs": jobs_count,
                "total_saved_jobs": saved_jobs_count,
                "total_resume_analyses": analyses_count
            }
        }
    except Exception as exc:
        return {
            "status": "warning",
            "error": str(exc)
        }


@app.post("/api/auth/register")
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    email_clean = request.email.strip().lower()
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email_clean).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="An account with this email already exists.")
    
    user_id = f"usr_{uuid.uuid4().hex[:10]}"
    token_str = f"tok_{uuid.uuid4().hex}"
    
    new_user = User(
        id=user_id,
        email=email_clean,
        name=request.name.strip() or "Candidate",
        avatar=request.avatar or "👤",
        bio=request.bio or "Software Engineer",
        password_hash=hash_password(request.password)
    )
    db.add(new_user)
    db.flush()

    # Create persistent session token
    new_token = UserToken(token=token_str, user_id=new_user.id)
    db.add(new_token)
    db.commit()
    db.refresh(new_user)
    
    return {
        "message": "Account created successfully! Welcome aboard!",
        "token": token_str,
        "user": new_user.to_dict()
    }


@app.post("/api/auth/login")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    email_clean = request.email.strip().lower()
    user = db.query(User).filter(User.email == email_clean).first()
    
    if not user or user.password_hash != hash_password(request.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password. Please check your credentials."
        )
    
    # Generate persistent token
    token_str = f"tok_{uuid.uuid4().hex}"
    new_token = UserToken(token=token_str, user_id=user.id)
    db.add(new_token)
    db.commit()
    db.refresh(user)
    
    return {
        "message": f"Welcome back, {user.name}!",
        "token": token_str,
        "user": user.to_dict()
    }


@app.post("/api/auth/demo")
def demo_login(db: Session = Depends(get_db)):
    """Instant login for demonstration purposes without typing."""
    demo_email = "demo@example.com"
    user = db.query(User).filter(User.email == demo_email).first()
    if not user:
        init_db()
        user = db.query(User).filter(User.email == demo_email).first()
    
    token_str = "token_demo_session_777"
    existing_token = db.query(UserToken).filter(UserToken.token == token_str).first()
    if not existing_token and user:
        db.add(UserToken(token=token_str, user_id=user.id))
        db.commit()

    return {
        "message": "Logged in successfully as Demo User.",
        "token": token_str,
        "user": user.to_dict() if user else {}
    }


@app.get("/api/auth/me")
def get_me(current_user: Optional[User] = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Please log in to continue.")
    
    user_dict = current_user.to_dict()
    user_dict["saved_jobs"] = [job.to_dict() for job in current_user.saved_jobs]
    return {"user": user_dict}


@app.get("/api/user/saved-jobs")
def get_saved_jobs(current_user: Optional[User] = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Please log in to view saved jobs.")
    
    saved_list = [job.to_dict() for job in current_user.saved_jobs]
    return {"saved_jobs": saved_list}


@app.post("/api/user/saved-jobs")
def toggle_saved_job(
    job: SavedJobItem,
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Please log in to save jobs.")
    
    # Check if job is already saved by this user
    existing = db.query(SavedJob).filter(
        SavedJob.user_id == current_user.id,
        (SavedJob.job_id == str(job.job_id)) | (SavedJob.title == job.title)
    ).first()
    
    if existing:
        db.delete(existing)
        db.commit()
        db.refresh(current_user)
        updated_jobs = [j.to_dict() for j in current_user.saved_jobs]
        return {
            "action": "removed",
            "message": f"Removed '{job.title}' from your saved favorites! 💔",
            "saved_jobs": updated_jobs,
            "saved_count": len(updated_jobs)
        }
    else:
        new_saved = SavedJob(
            user_id=current_user.id,
            job_id=str(job.job_id),
            title=job.title,
            company=job.company,
            location=job.location or "Remote",
            work_type=job.work_type or "Remote",
            salary_range=job.salary_range,
            similarity_score=job.similarity_score,
            description=job.description or "",
            required_skills=job.required_skills or [],
            matched_skills=job.matched_skills or [],
            missing_skills=job.missing_skills or []
        )
        db.add(new_saved)
        db.commit()
        db.refresh(current_user)
        updated_jobs = [j.to_dict() for j in current_user.saved_jobs]
        return {
            "action": "saved",
            "message": f"Added '{job.title}' to your saved favorites! 💖",
            "saved_jobs": updated_jobs,
            "saved_count": len(updated_jobs)
        }


@app.post("/api/recommendations")
def get_recommendations(
    request: RecommendationRequest,
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        resume_data = analyze_resume(request.resume_text)
        resume_data["predicted_category"] = predict_category(request.resume_text)
        results = recommend_jobs(
            request.resume_text,
            user_skills=resume_data.get("skills", []),
            top_n=request.top_n
        )

        # Record resume analysis history in database
        try:
            analysis_record = ResumeAnalysis(
                user_id=current_user.id if current_user else None,
                filename="Direct Input",
                candidate_name=resume_data.get("name"),
                candidate_email=resume_data.get("email"),
                candidate_phone=resume_data.get("phone"),
                skills=resume_data.get("skills", []),
                skills_count=len(resume_data.get("skills", []))
            )
            db.add(analysis_record)
            db.commit()
        except Exception:
            db.rollback()

        return {
            "count": len(results),
            "resume_analysis": resume_data,
            "recommendations": results
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to generate job recommendations: {str(exc)}"
        ) from exc


@app.post("/api/analyze-resume")
async def analyze_resume_file(
    file: UploadFile = File(...),
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF resume (.pdf extension)."
        )

    if file.content_type and file.content_type not in (
        "application/pdf",
        "application/x-pdf",
        "application/octet-stream"
    ):
        raise HTTPException(
            status_code=400,
            detail="The uploaded file must be a valid PDF."
        )

    file_bytes = await file.read()

    if not file_bytes:
        raise HTTPException(
            status_code=400,
            detail="The uploaded PDF file is empty."
        )

    if len(file_bytes) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail="The PDF must be 5 MB or smaller."
        )

    try:
        resume_text = extract_text_from_pdf(file_bytes)

        if not resume_text:
            raise HTTPException(
                status_code=422,
                detail="No readable text found in this PDF. It may be scanned or image-based."
            )

        resume_data = analyze_resume(resume_text)
        resume_data["predicted_category"] = predict_category(resume_text)   

        jobs = recommend_jobs(
            resume_text,
            user_skills=resume_data.get("skills", []),
            top_n=5
        )

        # Record resume analysis history in persistent SQLite database
        try:
            analysis_record = ResumeAnalysis(
                user_id=current_user.id if current_user else None,
                filename=file.filename,
                candidate_name=resume_data.get("name"),
                candidate_email=resume_data.get("email"),
                candidate_phone=resume_data.get("phone"),
                skills=resume_data.get("skills", []),
                skills_count=len(resume_data.get("skills", []))
            )
            db.add(analysis_record)
            db.commit()
        except Exception:
            db.rollback()

        return {
            "filename": file.filename,
            "resume_analysis": resume_data,
            "recommendations": jobs
        }

    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc)
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to analyze this resume: {str(exc)}"
        )
    finally:
        await file.close()


# New endpoint: Return CV template for a given field of study (e.g., "informatics")
@app.get("/api/cv-template/{field}")
async def cv_template(field: str, current_user: Optional[User] = Depends(get_current_user)):
    """Return CV sections and recommended skills for *field*.

    *field* is case‑insensitive; spaces are replaced with underscores.
    Returns 404 when no template is defined.
    """
    try:
        template = get_cv_template(field)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return {"field": field, **template}


@app.post("/api/extract-pdf-text")
async def extract_pdf_text(
    file: UploadFile = File(...),
    current_user: Optional[User] = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Extract plain text from an uploaded PDF and return it.

    Useful for clients that only need the raw text (e.g., to copy‑paste
    into another editor) without running the full resume‑analysis pipeline.
    """
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file (.pdf extension)."
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded PDF is empty.")

    try:
        extracted_text = extract_text_from_pdf(file_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    finally:
        await file.close()

    return {"filename": file.filename, "text": extracted_text}

if __name__ == "__main__":
    import uvicorn
    current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)