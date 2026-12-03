from typing import Dict, List

# Simple static mapping of common fields of study / industry to typical CV sections/skills.
# In a real system this could be loaded from a database or external knowledge base.
CV_TEMPLATES: Dict[str, Dict[str, List[str]]] = {
    "informatics": {
        "sections": [
            "Personal Information",
            "Professional Summary",
            "Technical Skills",
            "Projects",
            "Education",
            "Certifications",
            "Publications",
            "Languages",
            "Interests",
        ],
        "skills": [
            "Python",
            "Data Structures",
            "Algorithms",
            "Database Design",
            "Machine Learning",
            "Data Visualization",
            "Software Development",
            "Git",
            "Linux",
            "Cloud Platforms",
        ],
    },
    "software_engineering": {
        "sections": [
            "Personal Information",
            "Professional Summary",
            "Technical Skills",
            "Work Experience",
            "Projects",
            "Education",
            "Certifications",
            "Open Source Contributions",
        ],
        "skills": [
            "Java",
            "C++",
            "Python",
            "REST APIs",
            "Docker",
            "Kubernetes",
            "CI/CD",
            "Agile Methodologies",
            "Testing",
            "Version Control",
        ],
    },
    "data_science": {
        "sections": [
            "Personal Information",
            "Professional Summary",
            "Technical Skills",
            "Projects",
            "Publications",
            "Education",
            "Certifications",
        ],
        "skills": [
            "Python",
            "R",
            "SQL",
            "Pandas",
            "NumPy",
            "Scikit-learn",
            "TensorFlow",
            "Data Visualization",
            "Statistical Modeling",
            "Big Data",
        ],
    },
    "agriculture": {
        "sections": [
            "Personal Information",
            "Professional Summary",
            "Technical Skills",
            "Field Experience",
            "Projects",
            "Education",
            "Certifications",
            "Research/Publications",
            "Languages",
            "Interests",
        ],
        "skills": [
            "Crop Management",
            "Soil Science",
            "Agronomy",
            "GIS",
            "Precision Agriculture",
            "Data Analysis",
            "Python",
            "R",
            "Agricultural Economics",
            "Sustainable Farming",
            "Irrigation Systems",
            "Drone Technology",
            "Machine Learning",
        ],
    },
    # Add more fields as needed.

}

def get_cv_template(field: str) -> Dict[str, List[str]]:
    """Return the CV template for a given *field* (case‑insensitive).

    If the field is not found, a ``KeyError`` is raised so the API can respond
    with a 404.
    """
    key = field.lower().replace(" ", "_")
    if key not in CV_TEMPLATES:
        raise KeyError(f"No CV template found for field '{field}'")
    return CV_TEMPLATES[key]

