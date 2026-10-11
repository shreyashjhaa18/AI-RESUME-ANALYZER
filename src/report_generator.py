"""Create downloadable TXT and CSV reports from one analysis result."""

from datetime import datetime

import pandas as pd

DISCLAIMER = (
    "The similarity score measures textual overlap between two documents. It is not a prediction "
    "of shortlisting or hiring. Skill detection uses a keyword dictionary and may miss skills or "
    "misread context."
)


def _list_or_none(items):
    return ", ".join(items) if items else "None"


def build_text_report(analysis, generated_at=None):
    """Return a plain-text report as a string."""
    generated_at = generated_at or datetime.now()
    lines = [
        "AI RESUME ANALYZER & JOB MATCHER - REPORT",
        f"Generated: {generated_at.strftime('%Y-%m-%d %H:%M')}",
        "",
        "SUMMARY",
        f"Similarity score: {analysis['similarity_score']}% ({analysis['similarity_label']})",
        f"Required skills detected: {analysis['required_count']}",
        f"Skills matched: {analysis['matched_count']}",
        f"Skills missing: {analysis['missing_count']}",
        f"Skill coverage: {analysis['coverage_percent']}%",
        "",
        "MATCHED SKILLS",
        _list_or_none(analysis["matched_skills"]),
        "",
        "MISSING SKILLS",
        _list_or_none(analysis["missing_skills"]),
        "",
        "ADDITIONAL RESUME SKILLS (not requested in the job description)",
        _list_or_none(analysis["additional_skills"]),
        "",
        "RECOMMENDATIONS",
    ]
    for item in analysis["recommendations"]:
        lines.append(f"- [{item['category']}] {item['text']}")
    lines += ["", "NOTE", DISCLAIMER, ""]
    return "\n".join(lines)


def build_csv_report(analysis):
    """Return a CSV report as a string (columns: Section, Item, Detail)."""
    rows = [
        ("Summary", "Similarity score (%)", analysis["similarity_score"]),
        ("Summary", "Similarity label", analysis["similarity_label"]),
        ("Summary", "Required skills detected", analysis["required_count"]),
        ("Summary", "Skills matched", analysis["matched_count"]),
        ("Summary", "Skills missing", analysis["missing_count"]),
        ("Summary", "Skill coverage (%)", analysis["coverage_percent"]),
    ]
    rows += [("Matched skill", skill, "") for skill in analysis["matched_skills"]]
    rows += [("Missing skill", skill, "") for skill in analysis["missing_skills"]]
    rows += [("Additional skill", skill, "") for skill in analysis["additional_skills"]]
    rows += [("Recommendation", item["category"], item["text"]) for item in analysis["recommendations"]]
    rows.append(("Note", "Disclaimer", DISCLAIMER))

    return pd.DataFrame(rows, columns=["Section", "Item", "Detail"]).to_csv(index=False)
