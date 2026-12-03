# backend/app/models.py
import datetime
from sqlalchemy import Column, String, Integer, Float, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    """Registered user of the system."""
    __tablename__ = "users"

    id = Column(String(50), primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(100), nullable=False, default="Candidate")
    avatar = Column(String(50), default="👤")
    bio = Column(String(500), default="Software Engineer")
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    tokens = relationship("UserToken", back_populates="user", cascade="all, delete-orphan")
    saved_jobs = relationship("SavedJob", back_populates="user", cascade="all, delete-orphan")
    analyses = relationship("ResumeAnalysis", back_populates="user", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "email": self.email,
            "name": self.name,
            "avatar": self.avatar,
            "bio": self.bio or "",
            "saved_jobs_count": len(self.saved_jobs) if self.saved_jobs else 0,
            "created_at": self.created_at.strftime("%Y-%m-%d") if self.created_at else "",
        }


class UserToken(Base):
    """Persistent bearer token for a user."""
    __tablename__ = "user_tokens"

    token = Column(String(128), primary_key=True, index=True)
    user_id = Column(String(50), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="tokens")


class SavedJob(Base):
    """Job saved by a user (with optional similarity data)."""
    __tablename__ = "saved_jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(50), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = Column(String(100), nullable=False)
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255), default="Remote")
    work_type = Column(String(100), default="Remote")
    salary_range = Column(String(100), nullable=True)
    similarity_score = Column(Float, nullable=True)
    description = Column(Text, default="")
    required_skills = Column(JSON, default=list)
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="saved_jobs")

    def to_dict(self):
        return {
            "job_id": self.job_id,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "work_type": self.work_type,
            "salary_range": self.salary_range,
            "similarity_score": self.similarity_score,
            "description": self.description,
            "required_skills": self.required_skills or [],
            "matched_skills": self.matched_skills or [],
            "missing_skills": self.missing_skills or [],
        }


class Job(Base):
    """Job posting that can be recommended to users."""
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=False)
    location = Column(String(255), default="Remote")
    work_type = Column(String(100), default="Remote")
    experience_level = Column(String(100), default="Mid-Level")
    salary_range = Column(String(100), default="Competitive")
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, default=list)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "company": self.company,
            "location": self.location,
            "work_type": self.work_type,
            "experience_level": self.experience_level,
            "salary_range": self.salary_range,
            "description": self.description,
            "required_skills": self.required_skills or [],
        }


class ResumeAnalysis(Base):
    """Result of analysing a user’s uploaded resume."""
    __tablename__ = "resume_analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String(50), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    filename = Column(String(255), nullable=True)
    candidate_name = Column(String(200), nullable=True)
    candidate_email = Column(String(255), nullable=True)
    candidate_phone = Column(String(100), nullable=True)
    skills = Column(JSON, default=list)
    skills_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="analyses")
