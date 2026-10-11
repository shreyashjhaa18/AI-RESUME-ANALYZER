from datetime import datetime
from io import StringIO

import pandas as pd
import pytest

from src.analyzer import analyze_resume
from src.report_generator import build_csv_report, build_text_report
from src.sample_data import load_sample_job_descriptions, load_sample_resume


@pytest.fixture
def analysis():
    jobs = load_sample_job_descriptions()
    return analyze_resume(load_sample_resume(), jobs[0]["description"])


def test_sample_data_is_present_and_fictional():
    jobs = load_sample_job_descriptions()
    assert len(jobs) >= 3
    assert "FICTIONAL" in load_sample_resume()
    assert all("fictional" in job["title"] for job in jobs)


def test_analysis_finds_expected_gaps(analysis):
    assert "Python" in analysis["matched_skills"]
    assert "Docker" in analysis["missing_skills"]
    assert analysis["matched_count"] + analysis["missing_count"] == analysis["required_count"]
    assert 0 <= analysis["similarity_score"] <= 100


def test_empty_inputs_raise_value_error():
    with pytest.raises(ValueError):
        analyze_resume("", "python developer")
    with pytest.raises(ValueError):
        analyze_resume("python developer", "   ")


def test_recommendations_only_mention_real_missing_skills(analysis):
    skill_tips = [r["text"] for r in analysis["recommendations"] if r["category"] == "Skills to learn"]
    assert any("Docker" in tip for tip in skill_tips)
    assert not any(tip.startswith("Python:") for tip in skill_tips)  # Python is already matched


def test_text_report_contains_current_results(analysis):
    report = build_text_report(analysis, datetime(2026, 1, 1, 9, 30))
    assert f"{analysis['similarity_score']}%" in report
    assert "MISSING SKILLS" in report and "Docker" in report
    assert "not a prediction" in report


def test_csv_report_is_valid_and_matches_analysis(analysis):
    frame = pd.read_csv(StringIO(build_csv_report(analysis)))
    assert list(frame.columns) == ["Section", "Item", "Detail"]
    missing_rows = frame[frame["Section"] == "Missing skill"]["Item"].tolist()
    assert missing_rows == analysis["missing_skills"]
