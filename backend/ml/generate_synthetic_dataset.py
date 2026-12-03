"""Generate a SYNTHETIC resume dataset (fallback when no real dataset is available).

IMPORTANT: this data is artificially generated from templates. Tell your teacher
it is synthetic. If you can, replace it with a real dataset (e.g. Kaggle
"Resume Dataset", columns: Category, Resume) -- train_model.py accepts both.

Run from the backend/ folder:
    python -m ml.generate_synthetic_dataset
"""
import csv
import os
import random

random.seed(42)

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "resume_dataset.csv")
PER_CLASS = 200

# Core skills per category (these overlap on purpose, like real life).
CATEGORIES = {
    "Python Developer": ["Python", "FastAPI", "Django", "Flask", "REST API", "SQL", "PostgreSQL", "Docker", "Git", "Pytest", "SQLAlchemy"],
    "Machine Learning Engineer": ["Python", "Machine Learning", "Scikit-learn", "PyTorch", "TensorFlow", "Pandas", "NumPy", "Deep Learning", "Model Training", "Feature Engineering"],
    "Frontend Developer": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "TailwindCSS", "Redux", "Vite", "Responsive Design", "REST API"],
    "Full Stack Engineer": ["React", "Node.js", "Python", "FastAPI", "JavaScript", "PostgreSQL", "MongoDB", "Docker", "REST API", "Express"],
    "Data Analyst": ["SQL", "Excel", "Tableau", "Power BI", "Pandas", "Data Analysis", "Statistics", "Data Visualization", "Python", "Reporting"],
    "NLP Engineer": ["NLP", "Transformers", "spaCy", "NLTK", "HuggingFace", "LLMs", "LangChain", "Text Classification", "Python", "PyTorch"],
    "DevOps Engineer": ["Docker", "Kubernetes", "AWS", "CI/CD", "Linux", "Terraform", "Jenkins", "Ansible", "Git", "Monitoring"],
    "Data Engineer": ["SQL", "Python", "Spark", "Airflow", "ETL", "PostgreSQL", "Kafka", "Data Pipelines", "Pandas", "Data Warehousing"],
}

ACTIONS = ["Developed", "Built", "Implemented", "Designed", "Optimized", "Deployed", "Automated", "Maintained", "Integrated", "Improved"]
GENERIC = ["Git", "Communication", "Teamwork", "Problem Solving", "Agile", "Linux", "SQL", "Python", "JavaScript"]
DEGREES = ["Bachelor of Science in Information Technology", "Bachelor of Science in Computer Science",
           "Bachelor of Science in Software Engineering", "Bachelor of Science in Information Systems"]
LEVELS = ["Junior", "Mid-level", "Senior", "Entry-level"]
OBJECTS = ["a web application", "an internal tool", "a data pipeline", "a customer-facing platform",
           "a prototype system", "a student project", "an automation script", "a reporting dashboard"]


def make_resume(label: str) -> str:
    core = CATEGORIES[label]
    n_core = random.randint(5, len(core))
    skills = random.sample(core, n_core)
    # noise: skills from other categories + generic ones (makes the task realistic)
    others = [s for k, v in CATEGORIES.items() if k != label for s in v]
    skills += random.sample(others, random.randint(1, 4))
    skills += random.sample(GENERIC, random.randint(1, 3))
    random.shuffle(skills)
    skills = list(dict.fromkeys(skills))

    # NOTE: the label is NOT written in the text (that would be data leakage).
    parts = [f"{random.choice(LEVELS)} IT professional. {random.choice(DEGREES)}."]
    parts.append("Skills: " + ", ".join(skills) + ".")
    for _ in range(random.randint(2, 4)):
        s1, s2 = random.sample(skills, 2)
        parts.append(f"{random.choice(ACTIONS)} {random.choice(OBJECTS)} using {s1} and {s2}.")
    if random.random() < 0.5:
        parts.append(f"Improved performance by {random.randint(10, 60)}% in a team of {random.randint(2, 8)} people.")
    return " ".join(parts)


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    rows = [(label, make_resume(label)) for label in CATEGORIES for _ in range(PER_CLASS)]
    random.shuffle(rows)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Category", "Resume"])
        w.writerows(rows)
    print(f"Wrote {len(rows)} synthetic resumes -> {OUT}")


if __name__ == "__main__":
    main()
