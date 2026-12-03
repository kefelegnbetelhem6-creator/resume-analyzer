
from app.services.extractor import analyze_resume

sample_resume = """
John Doe
Email: john@example.com
Phone: +251911123456

Education
Bachelor of Science in Computer Science

Skills
Python, FastAPI, React, SQL, Machine Learning, NLP

Professional Experience
Software Developer Intern
"""

result = analyze_resume(sample_resume)

for key, value in result.items():
    print(f"{key}: {value}")