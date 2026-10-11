"""Load the fictional sample resume and sample job descriptions from the data folder."""

import json
from pathlib import Path

# Path is built from this file's location, so it works on any computer.
DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_sample_job_descriptions():
    """Return a list of {"title": ..., "description": ...} dictionaries."""
    with open(DATA_DIR / "sample_job_descriptions.json", encoding="utf-8") as file:
        return json.load(file)


def load_sample_resume():
    """Return the fictional sample resume as text."""
    return (DATA_DIR / "sample_resume.txt").read_text(encoding="utf-8")
