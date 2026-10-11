"""Find technical skills in text using a configurable dictionary.

The dictionary maps  category -> {skill name: [spellings to look for]}.
To support a new skill, add one line to SKILL_DICTIONARY. No other code changes.
"""

import re
from functools import lru_cache

SKILL_DICTIONARY = {
    "Programming": {
        "Python": ["python", "python3"],
        "C++": ["c++", "cpp"],
        "Java": ["java"],
        "JavaScript": ["javascript"],
        "SQL": ["sql", "mysql", "postgresql", "sqlite"],
    },
    "Data & Machine Learning": {
        "pandas": ["pandas"],
        "NumPy": ["numpy"],
        "scikit-learn": ["scikit-learn", "sklearn"],
        "Machine Learning": ["machine learning", "ml"],
        "Deep Learning": ["deep learning"],
        "NLP": ["nlp", "natural language processing"],
        "TensorFlow": ["tensorflow"],
        "PyTorch": ["pytorch"],
        "Data Analysis": ["data analysis", "data analytics"],
        "Statistics": ["statistics", "statistical"],
        "Data Visualization": ["data visualization", "data visualisation", "matplotlib", "plotly", "seaborn"],
        "Excel": ["excel"],
        "Power BI": ["power bi", "powerbi"],
        "Tableau": ["tableau"],
    },
    "Web & Tools": {
        "Git": ["git"],
        "GitHub": ["github"],
        "Flask": ["flask"],
        "Django": ["django"],
        "FastAPI": ["fastapi"],
        "Streamlit": ["streamlit"],
        "REST APIs": ["rest api", "rest apis", "restful api", "restful apis", "restful"],
        "HTML": ["html", "html5"],
        "CSS": ["css", "css3"],
        "Docker": ["docker"],
        "Linux": ["linux"],
    },
    "CS Fundamentals": {
        "DBMS": ["dbms", "database management"],
        "OOP": ["oop", "oops", "object oriented", "object-oriented"],
        "Data Structures and Algorithms": ["data structures and algorithms", "data structures", "dsa"],
        "Operating Systems": ["operating systems", "operating system"],
    },
}


@lru_cache(maxsize=None)
def _build_pattern(alias):
    """Build a regex that matches the alias only as a whole word.

    The lookbehind/lookahead pieces mean "not touching another letter or digit".
    This is why "java" does not match inside "javascript", and "git" does not
    match inside "github". Spaces and hyphens in an alias are interchangeable,
    so "scikit learn" and "scikit-learn" both match.
    """
    words = re.split(r"[\s\-]+", alias.strip())
    body = r"[\s\-]+".join(re.escape(word) for word in words)
    return re.compile(r"(?<![A-Za-z0-9_])" + body + r"(?![A-Za-z0-9_])", re.IGNORECASE)


def flatten_dictionary(skill_dictionary=None):
    """Return {skill: [aliases]} without the category level."""
    skill_dictionary = skill_dictionary or SKILL_DICTIONARY
    flat = {}
    for skills in skill_dictionary.values():
        flat.update(skills)
    return flat


def extract_skills(text, skill_dictionary=None):
    """Return the set of skill names found in the text (case-insensitive)."""
    if not text:
        return set()
    found = set()
    for skill, aliases in flatten_dictionary(skill_dictionary).items():
        if any(_build_pattern(alias).search(text) for alias in aliases):
            found.add(skill)
    return found


def compare_skills(resume_skills, job_skills):
    """Split skills into matched, missing and additional lists.

    matched    = in the job description AND in the resume
    missing    = in the job description but NOT in the resume
    additional = in the resume but not asked for in the job description
    """
    resume_skills = set(resume_skills)
    job_skills = set(job_skills)

    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)
    additional = sorted(resume_skills - job_skills)

    required_count = len(job_skills)
    coverage = round(len(matched) / required_count * 100, 1) if required_count else 0.0

    return {
        "matched": matched,
        "missing": missing,
        "additional": additional,
        "required_count": required_count,
        "coverage_percent": coverage,
    }


def get_category_breakdown(matched, missing, skill_dictionary=None):
    """Count matched and missing skills per category (used for the chart)."""
    skill_dictionary = skill_dictionary or SKILL_DICTIONARY
    rows = []
    for category, skills in skill_dictionary.items():
        matched_here = [skill for skill in matched if skill in skills]
        missing_here = [skill for skill in missing if skill in skills]
        if matched_here or missing_here:
            rows.append({
                "category": category,
                "matched": len(matched_here),
                "missing": len(missing_here),
            })
    return rows
