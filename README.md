# AI Resume Analyzer & Job Matcher

A Streamlit web app that compares a PDF resume with a job description and shows a text-similarity score, a skills-gap breakdown, rule-based improvement suggestions and a downloadable report. It runs fully offline after installation. No API keys and no paid services.

> All sample data (resume and job descriptions) is **fictional**.

## Problem statement
Job descriptions list many technologies, and it is hard to see which ones your resume already shows and which are missing. This project automates that comparison so students can tailor their resumes honestly and plan what to learn next.

## Features
- PDF upload with validation: file type, 5 MB limit, empty, corrupted, password-protected and scanned PDFs give clear messages
- Resume processed in memory only: never saved, never logged
- TF-IDF + cosine similarity score (0-100%)
- Dictionary-based skill extraction with case-insensitive, whole-word matching
- Matched, missing and additional skills, summary cards, progress bar, donut and bar charts
- Rule-based suggestions: skills to learn, project ideas, resume sections to review
- TXT and CSV report downloads built from the current analysis
- 3 fictional job descriptions and a fictional resume for a no-upload demo
- Empty states, success/warning/error messages, "New analysis" reset

## Technology stack
Python 3.11+, Streamlit, scikit-learn, PyMuPDF, pandas, Plotly, pytest.

## Architecture
```
ai-resume-analyzer/
    app.py                     UI only (Streamlit)
    requirements.txt
    pytest.ini
    assets/style.css           Custom look
    .streamlit/config.toml     Theme
    src/
        resume_parser.py       PDF -> text, upload validation
        text_matcher.py        TF-IDF + cosine similarity
        skills_extractor.py    Skill dictionary, extraction, comparison
        recommendations.py     Rule-based suggestions
        analyzer.py            Runs all steps, returns one result dictionary
        report_generator.py    TXT / CSV reports
        sample_data.py         Loads files from data/
    data/
        sample_job_descriptions.json
        sample_resume.txt
    tests/                     pytest tests
    docs/INTERVIEW_QA.md
```
Flow: `app.py` gets resume text -> `analyzer.analyze_resume()` calls the matcher, extractor and recommendations -> the dashboard and reports read the returned dictionary.

## Installation (Windows 11, VS Code, PowerShell)
1. Install Python 3.11 or newer from python.org (tick "Add python.exe to PATH").
2. Open the project folder in VS Code, then open a terminal (Ctrl + `).
3. Create and activate a virtual environment:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```
If PowerShell blocks the script, run once: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, then activate again.

4. Install dependencies:
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run the app
```powershell
streamlit run app.py
```
It opens at http://localhost:8501.

## Run the tests
```powershell
python -m pytest -v
```

## Example usage
1. Select **Load fictional demo**, then **Analyze match**.
2. Read the cards, the matched/missing skills and the suggestions.
3. Open **Download report** to save a TXT or CSV file.
4. Select **New analysis**, upload your own text-based PDF, paste a real job description and analyze again.

## Limitations
- The score compares **words**, not meaning. It is not a probability of being hired or shortlisted.
- TF-IDF is fitted on only two documents, so word weights are rough.
- The skill dictionary is limited and may miss skills or misread context (for example "excel" as a verb).
- Scanned PDFs have no extractable text. Use a text-based PDF or the paste option.
- Suggestions are generic rules, not career advice.

## Future improvements
- Add more skills and synonyms (or load the dictionary from a JSON file)
- Use word embeddings for meaning-aware similarity
- Section-aware parsing (skills vs projects vs experience)
- Optional OCR for scanned PDFs
- Compare one resume against several job descriptions

## Upload to GitHub
1. Create an empty repository on github.com (no README, no .gitignore).
2. In the project folder:
```powershell
git init
git add .
git commit -m "Initial commit: AI Resume Analyzer & Job Matcher"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/ai-resume-analyzer.git
git push -u origin main
```
3. Add screenshots of the dashboard to the README. Never commit real resumes (`.gitignore` already blocks `*.pdf`).
