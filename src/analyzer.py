"""Run the whole analysis: similarity score, skills comparison and recommendations."""

from src.recommendations import generate_recommendations
from src.skills_extractor import compare_skills, extract_skills, get_category_breakdown
from src.text_matcher import calculate_similarity_score, get_similarity_label


def analyze_resume(resume_text, job_text):
    """Return one dictionary with every result the dashboard and report need."""
    if not resume_text or not resume_text.strip():
        raise ValueError("The resume text is empty.")
    if not job_text or not job_text.strip():
        raise ValueError("Please paste a job description before running the analysis.")

    score = calculate_similarity_score(resume_text, job_text)
    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_text)
    comparison = compare_skills(resume_skills, job_skills)

    return {
        "similarity_score": score,
        "similarity_label": get_similarity_label(score),
        "matched_skills": comparison["matched"],
        "missing_skills": comparison["missing"],
        "additional_skills": comparison["additional"],
        "required_count": comparison["required_count"],
        "matched_count": len(comparison["matched"]),
        "missing_count": len(comparison["missing"]),
        "coverage_percent": comparison["coverage_percent"],
        "category_breakdown": get_category_breakdown(comparison["matched"], comparison["missing"]),
        "recommendations": generate_recommendations(score, comparison, resume_text, job_text),
        "resume_word_count": len(resume_text.split()),
    }
