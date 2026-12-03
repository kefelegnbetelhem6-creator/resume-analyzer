import sys
if sys.stdout.encoding and sys.stdout.encoding.lower() != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models import User, SavedJob, ResumeAnalysis

client = TestClient(app)

print("==================================================")
print("     TESTING FASTAPI WITH SQLITE DATABASE        ")
print("==================================================")

# 1. Test /health
res = client.get("/health")
assert res.status_code == 200, f"Health check failed: {res.text}"
print("[PASS] 1. GET /health ->", res.json())

# 2. Test Register
test_email = "teststudent@example.com"
reg_payload = {
    "name": "Beti Candidate",
    "email": test_email,
    "password": "secretpassword",
    "avatar": "🐰",
    "bio": "AI & Software Engineering Student"
}
res = client.post("/api/auth/register", json=reg_payload)
if res.status_code == 400 and "already exists" in res.text:
    print("[INFO] User already registered in SQLite, continuing...")
else:
    assert res.status_code == 200, f"Register failed: {res.text}"
    print("[PASS] 2. POST /api/auth/register ->", res.json()["message"])

# 3. Test Login
login_payload = {
    "email": test_email,
    "password": "secretpassword"
}
res = client.post("/api/auth/login", json=login_payload)
assert res.status_code == 200, f"Login failed: {res.text}"
login_data = res.json()
token = login_data["token"]
print("[PASS] 3. POST /api/auth/login ->", login_data["message"], f"(Token: {token[:16]}...)")

# 4. Test /api/auth/me
headers = {"Authorization": f"Bearer {token}"}
res = client.get("/api/auth/me", headers=headers)
assert res.status_code == 200, f"Auth me failed: {res.text}"
print("[PASS] 4. GET /api/auth/me ->", res.json()["user"]["name"], f"({res.json()['user']['email']})")

# 5. Test Save Job
save_payload = {
    "job_id": "job_sqlite_1",
    "title": "Senior AI Systems Engineer",
    "company": "NextGen Labs",
    "location": "Addis Ababa / Remote",
    "work_type": "Remote",
    "salary_range": "$120,000 - $160,000",
    "similarity_score": 94.5,
    "description": "Develop scalable AI applications with Python, FastAPI and SQLite.",
    "required_skills": ["Python", "FastAPI", "SQL", "SQLite"],
    "matched_skills": ["Python", "FastAPI", "SQL"],
    "missing_skills": ["SQLite"]
}
res = client.post("/api/user/saved-jobs", json=save_payload, headers=headers)
assert res.status_code == 200, f"Save job failed: {res.text}"
print("[PASS] 5. POST /api/user/saved-jobs (Save) -> Action:", res.json()["action"], "Count:", res.json()["saved_count"])

# 6. Test Get Saved Jobs
res = client.get("/api/user/saved-jobs", headers=headers)
assert res.status_code == 200, f"Get saved jobs failed: {res.text}"
saved = res.json()["saved_jobs"]
assert len(saved) >= 1
print("[PASS] 6. GET /api/user/saved-jobs ->", f"Found {len(saved)} saved job(s):", saved[0]["title"])

# 7. Test Recommendations & Analysis Audit Log
rec_payload = {
    "resume_text": "Experienced Python and FastAPI developer with machine learning, SQL, and Docker skills.",
    "top_n": 3
}
res = client.post("/api/recommendations", json=rec_payload, headers=headers)
assert res.status_code == 200, f"Recommendations failed: {res.text}"
rec_data = res.json()
print("[PASS] 7. POST /api/recommendations ->", f"Extracted {len(rec_data['resume_analysis']['skills'])} skills, Recommended {rec_data['count']} jobs")

# 8. Direct DB Verification
db = SessionLocal()
try:
    user_in_db = db.query(User).filter(User.email == test_email).first()
    assert user_in_db is not None
    saved_in_db = db.query(SavedJob).filter(SavedJob.user_id == user_in_db.id).all()
    analysis_in_db = db.query(ResumeAnalysis).filter(ResumeAnalysis.user_id == user_in_db.id).all()
    print("\n--- Direct Database Persistence Verification ---")
    print(f" User in SQLite: {user_in_db.name} (ID: {user_in_db.id})")
    print(f" Saved Jobs in DB: {len(saved_in_db)}")
    print(f" Resume Analyses in DB: {len(analysis_in_db)}")
    print(" ALL TESTS PASSED SUCCESSFULLY! Database is persistent and working perfectly! ")
finally:
    db.close()
