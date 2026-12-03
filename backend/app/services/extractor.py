import re

SKILLS_DATABASE = [
    # Languages
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Go", "Rust", "PHP", "Ruby", "Swift", "Kotlin", "SQL",
    # Frontend
    "React", "Vue", "Angular", "Next.js", "HTML", "CSS", "TailwindCSS", "Redux", "Bootstrap",
    # Backend & Frameworks
    "FastAPI", "Django", "Flask", "Node.js", "Express", "Spring Boot", "REST API", "GraphQL", "Microservices",
    # Databases & DevOps
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "SQLite", "AWS", "Azure", "GCP", "Docker", "Kubernetes", "CI/CD", "Git", "Linux",
    # Data & AI/ML
    "Machine Learning", "Deep Learning", "NLP", "Natural Language Processing", "Data Analysis",
    "Pandas", "NumPy", "Scikit-learn", "TensorFlow", "PyTorch", "Transformers", "LLMs", "LangChain",
    # Soft skills & Methodologies
    "Communication", "Problem Solving", "Teamwork", "Leadership", "Agile", "Scrum"
]

ACTION_VERBS = [
    "developed", "built", "implemented", "designed", "created", "engineered",
    "optimized", "managed", "led", "architected", "integrated", "improved",
    "reduced", "increased", "delivered", "deployed", "automated", "spearheaded"
]


def extract_email(text: str):
    match = re.search(
        r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        text
    )
    return match.group(0) if match else None


def extract_phone(text: str):
    match = re.search(
        r"(?<!\w)(?:\+?\d[\d\s().-]{7,}\d)(?!\w)",
        text
    )
    return match.group(0).strip() if match else None


def extract_links(text: str):
    links = {}
    github_match = re.search(r"(?:https?://)?(?:www\.)?github\.com/[A-Za-z0-9_-]+", text, re.IGNORECASE)
    if github_match:
        links["github"] = github_match.group(0)

    linkedin_match = re.search(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[A-Za-z0-9_-]+", text, re.IGNORECASE)
    if linkedin_match:
        links["linkedin"] = linkedin_match.group(0)

    return links


def extract_skills(text: str):
    text_lower = text.lower()
    found = []

    for skill in SKILLS_DATABASE:
        pattern = r"(?<!\w)" + re.escape(skill.lower()) + r"(?!\w)"
        if re.search(pattern, text_lower):
            found.append(skill)

    # Return unique sorted list
    return sorted(list(dict.fromkeys(found)), key=lambda s: s.lower())


def extract_education(text: str):
    keywords = [
        "Bachelor", "BSc", "B.Sc", "BA", "B.A",
        "Master", "MSc", "M.Sc", "PhD",
        "Diploma", "Degree", "University", "College"
    ]

    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and any(word.lower() in line.lower() for word in keywords)
    ]


def extract_experience(text: str):
    keywords = [
        "experience", "work history", "employment",
        "internship", "professional experience"
    ]

    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and any(word in line.lower() for word in keywords)
    ]


def calculate_ats_score(text: str, email: str, phone: str, links: dict, skills: list, education: list, experience: list):
    score = 0
    breakdown = {}
    suggestions = []

    # 1. Contact Information (Max 20 points)
    contact_pts = 0
    if email:
        contact_pts += 9
    else:
        suggestions.append("Add a professional email address to your resume header.")

    if phone:
        contact_pts += 7
    else:
        suggestions.append("Add a contact phone number.")

    if links.get("github") or links.get("linkedin"):
        contact_pts += 4
    else:
        suggestions.append("Include your LinkedIn or GitHub profile link.")

    score += min(20, contact_pts)
    breakdown["contact_info"] = {
        "score": contact_pts,
        "max": 20,
        "label": "Contact Info",
        "status": "pass" if contact_pts >= 16 else "warning"
    }

    # 2. Skills Quality & Depth (Max 25 points)
    skill_pts = 0
    num_skills = len(skills)
    if num_skills >= 8:
        skill_pts = 25
    elif num_skills >= 5:
        skill_pts = 19
    elif num_skills >= 2:
        skill_pts = 12
    elif num_skills >= 1:
        skill_pts = 6
    else:
        suggestions.append("Add a dedicated 'Skills' section with relevant technical frameworks and tools.")

    if num_skills < 6:
        suggestions.append(f"Detected only {num_skills} skills. Aim for 6-10 specific industry tools and languages.")

    score += skill_pts
    breakdown["skills"] = {
        "score": skill_pts,
        "max": 25,
        "label": "Technical Skills",
        "status": "pass" if skill_pts >= 19 else "warning"
    }

    # 3. Experience & Action Impact (Max 30 points)
    exp_pts = 0
    has_exp = len(experience) > 0
    if has_exp:
        exp_pts += 15
    else:
        suggestions.append("Ensure your work experience section has standard headings like 'Professional Experience' or 'Work History'.")

    # Check for action verbs
    text_lower = text.lower()
    action_verb_count = sum(1 for verb in ACTION_VERBS if re.search(r"\b" + verb + r"\b", text_lower))
    if action_verb_count >= 5:
        exp_pts += 9
    elif action_verb_count >= 2:
        exp_pts += 5
    else:
        suggestions.append("Use strong action verbs (e.g., Developed, Built, Optimized, Engineered) to start bullet points.")

    # Check for quantifiable achievements (numbers, percentages)
    has_metrics = bool(re.search(r"\b\d+%\b|\$\d+|\b\d+\s*(?:users|projects|clients|x|percent|team members)\b", text_lower))
    if has_metrics:
        exp_pts += 6
    else:
        suggestions.append("Add measurable outcomes and numbers (e.g., 'Improved API speed by 35%', 'Managed 5 microservices').")

    score += min(30, exp_pts)
    breakdown["experience"] = {
        "score": min(30, exp_pts),
        "max": 30,
        "label": "Experience & Impact",
        "status": "pass" if exp_pts >= 22 else "warning"
    }

    # 4. Education & Credentials (Max 15 points)
    edu_pts = 15 if len(education) > 0 else 0
    if not education:
        suggestions.append("Add your educational background or degrees under an 'Education' section.")
    score += edu_pts
    breakdown["education"] = {
        "score": edu_pts,
        "max": 15,
        "label": "Education Section",
        "status": "pass" if edu_pts >= 15 else "warning"
    }

    # 5. Length & Readability (Max 10 points)
    words = text.split()
    word_count = len(words)
    length_pts = 0
    if 200 <= word_count <= 900:
        length_pts = 10
    elif 100 <= word_count < 200:
        length_pts = 6
        suggestions.append("Your resume content seems relatively short. Expand on your project descriptions and responsibilities.")
    elif word_count > 900:
        length_pts = 7
        suggestions.append("Your resume is quite lengthy. Aim to keep it concise and focused on high-impact accomplishments.")
    else:
        length_pts = 4

    score += length_pts
    breakdown["formatting"] = {
        "score": length_pts,
        "max": 10,
        "label": "Length & Readability",
        "status": "pass" if length_pts >= 8 else "warning"
    }

    score = min(100, max(0, score))

    if score >= 80:
        rating = "Strong Match"
        summary = "Your resume has great structure, clear skill signals, and strong ATS compatibility."
    elif score >= 60:
        rating = "Good Potential"
        summary = "Solid resume foundation. Addressing the recommendations below will help you pass automated screening."
    else:
        rating = "Needs Optimization"
        summary = "Your resume is missing critical ATS sections or key details that recruiters scan for."

    return {
        "score": score,
        "rating": rating,
        "summary": summary,
        "breakdown": breakdown,
        "suggestions": suggestions
    }


def analyze_resume(text: str):
    email = extract_email(text)
    phone = extract_phone(text)
    links = extract_links(text)
    skills = extract_skills(text)
    edu = extract_education(text)
    exp = extract_experience(text)

    ats = calculate_ats_score(
        text=text,
        email=email,
        phone=phone,
        links=links,
        skills=skills,
        education=edu,
        experience=exp
    )

    return {
        "email": email,
        "phone": phone,
        "links": links,
        "skills": skills,
        "education": edu,
        "experience": exp,
        "experience_sections": exp,
        "ats": ats
    }