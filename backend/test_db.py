import os
import sys
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# Safe UTF-8 output on Windows consoles
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from app.database import engine, SessionLocal
from app.models import User, Job, SavedJob, ResumeAnalysis
from app.init_db import init_db

print("==================================================")
print("     RESUME SYSTEM - DATABASE CONNECTION TEST     ")
print("==================================================")

# Ensure tables and initial data are present
init_db()

with engine.connect() as conn:
    print(f" Database Engine: {engine.name.upper()} ({engine.url})")
    
    if engine.name == "sqlite":
        ver = conn.execute(text("SELECT sqlite_version()")).scalar()
        print(f" SQLite Version: {ver}")
    else:
        ver = conn.execute(text("SELECT version()")).scalar()
        print(f" SQL Server Version: {ver}")

db = SessionLocal()
try:
    user_count = db.query(User).count()
    job_count = db.query(Job).count()
    saved_count = db.query(SavedJob).count()
    analysis_count = db.query(ResumeAnalysis).count()

    print("\n--- Current Database Summary ---")
    print(f" Registered Users:  {user_count}")
    for u in db.query(User).all():
        print(f"   - {u.name} ({u.email})")
    
    print(f" Available Jobs:     {job_count}")
    print(f" Saved Jobs:         {saved_count}")
    print(f" Resume Analyses:    {analysis_count}")
    print("---------------------------------")
    print(" STATUS: Database is connected, active, and persistent!\n")
finally:
    db.close()