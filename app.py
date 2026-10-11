"""AI Resume Analyzer & Job Matcher - Streamlit interface.

Run with:  streamlit run app.py
This file only builds the user interface. All analysis logic lives in src/.
"""

import html
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.analyzer import analyze_resume
from src.report_generator import DISCLAIMER, build_csv_report, build_text_report
from src.resume_parser import MAX_FILE_SIZE_MB, ResumeParseError, extract_text_from_pdf, validate_upload
from src.sample_data import load_sample_job_descriptions, load_sample_resume

st.set_page_config(page_title="AI Resume Analyzer & Job Matcher", page_icon="📄", layout="wide")

BASE_DIR = Path(__file__).resolve().parent
PAGE_ANALYZER = "Analyzer"
PAGE_HOW = "How it works"
PAGE_LIMITS = "Limits & privacy"
SOURCE_UPLOAD = "Upload PDF"
SOURCE_SAMPLE = "Use fictional sample"
SOURCE_PASTE = "Paste text"
CUSTOM_JD = "Write or paste my own"
MIN_PASTED_CHARACTERS = 50
COLOR_MATCH, COLOR_MISS = "#0F766E", "#B4324F"


# ---------- Setup helpers ----------
def load_css():
    css = (BASE_DIR / "assets" / "style.css").read_text(encoding="utf-8")
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


@st.cache_data
def get_sample_jobs():
    return load_sample_job_descriptions()


def init_state():
    """Create every session key once so widgets can safely read them."""
    defaults = {
        "analysis": None, "uploader_key": 0, "jd_text": "", "sample_choice": CUSTOM_JD,
        "resume_source": SOURCE_UPLOAD, "pasted_resume": "",
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


# ---------- Callbacks (run before the page reruns) ----------
def on_sample_selected():
    """Copy the chosen sample job description into the text area."""
    choice = st.session_state.sample_choice
    if choice != CUSTOM_JD:
        jobs = {job["title"]: job["description"] for job in get_sample_jobs()}
        st.session_state.jd_text = jobs[choice]


def start_demo():
    """Fill every input with fictional sample data."""
    first_job = get_sample_jobs()[0]
    st.session_state.resume_source = SOURCE_SAMPLE
    st.session_state.sample_choice = first_job["title"]
    st.session_state.jd_text = first_job["description"]
    st.session_state.analysis = None


def reset_analysis():
    """Clear results and inputs. Changing the uploader key empties the file box."""
    st.session_state.analysis = None
    st.session_state.jd_text = ""
    st.session_state.sample_choice = CUSTOM_JD
    st.session_state.resume_source = SOURCE_UPLOAD
    st.session_state.pasted_resume = ""
    st.session_state.uploader_key += 1


# ---------- Small HTML builders ----------
def metric_card(label, value, note="", tone=""):
    return (f'<div class="card metric {tone}"><div class="metric-label">{html.escape(label)}</div>'
            f'<div class="metric-value">{html.escape(str(value))}</div>'
            f'<div class="metric-note">{html.escape(note)}</div></div>')


def score_card(analysis):
    score = analysis["similarity_score"]
    return (f'<div class="card metric score-card"><div class="ring" style="--pct:{score}"><span>{score}%</span></div>'
            f'<div><div class="metric-label">Resume-job similarity</div>'
            f'<div class="metric-note">{html.escape(analysis["similarity_label"])}</div></div></div>')


def badges(skills, css_class):
    if not skills:
        return '<p class="none-text">None found</p>'
    items = "".join(f'<span class="badge {css_class}">{html.escape(skill)}</span>' for skill in skills)
    return f'<div class="badges">{items}</div>'


# ---------- Resume input ----------
def get_resume_text(source, uploaded_file):
    """Return resume text for the chosen source or raise a friendly error."""
    if source == SOURCE_SAMPLE:
        return load_sample_resume()
    if source == SOURCE_PASTE:
        text = st.session_state.pasted_resume.strip()
        if len(text) < MIN_PASTED_CHARACTERS:
            raise ResumeParseError("Please paste your resume text (at least a few lines).")
        return text
    if uploaded_file is None:
        raise ResumeParseError("Please upload a PDF resume, or choose the fictional sample.")
    validate_upload(uploaded_file.name, uploaded_file.size)
    return extract_text_from_pdf(uploaded_file.getvalue())


def render_inputs():
    """Draw both input cards and return (source, uploaded_file)."""
    left, right = st.columns(2, gap="large")
    uploaded_file = None
    with left:
        st.markdown('<div class="panel-title">1. Add your resume</div>'
                    '<div class="panel-sub">Processed in memory only. Nothing is saved.</div>', unsafe_allow_html=True)
        source = st.radio("Resume source", [SOURCE_UPLOAD, SOURCE_SAMPLE, SOURCE_PASTE],
                          key="resume_source", horizontal=True, label_visibility="collapsed")
        if source == SOURCE_UPLOAD:
            uploaded_file = st.file_uploader(f"PDF resume (max {MAX_FILE_SIZE_MB} MB)", type=["pdf"],
                                             key=f"uploader_{st.session_state.uploader_key}")
        elif source == SOURCE_SAMPLE:
            st.info("Using a fictional sample resume. It is not a real person.")
            with st.expander("Preview the fictional sample resume"):
                st.text(load_sample_resume())
        else:
            st.text_area("Resume text", key="pasted_resume", height=220,
                         placeholder="Paste the text of your resume here. Useful for scanned PDFs.")
    with right:
        st.markdown('<div class="panel-title">2. Add the job description</div>'
                    '<div class="panel-sub">Paste a real posting or load a fictional sample.</div>', unsafe_allow_html=True)
        titles = [CUSTOM_JD] + [job["title"] for job in get_sample_jobs()]
        st.selectbox("Sample job descriptions", titles, key="sample_choice", on_change=on_sample_selected)
        st.text_area("Job description", key="jd_text", height=220, label_visibility="collapsed",
                     placeholder="Paste the full job description here...")
    return source, uploaded_file


def handle_analyze(source, uploaded_file):
    """Validate inputs, run the analysis and store only the results (not the resume text)."""
    try:
        resume_text = get_resume_text(source, uploaded_file)
        with st.spinner("Analyzing..."):
            st.session_state.analysis = analyze_resume(resume_text, st.session_state.jd_text)
    except (ResumeParseError, ValueError) as error:
        st.session_state.analysis = None
        st.error(str(error))
        return
    st.success("Analysis complete. Your results are below.")


# ---------- Results dashboard ----------
def render_charts(analysis):
    if analysis["required_count"] == 0:
        st.info("Charts appear when the job description contains skills from the dictionary.")
        return
    col_a, col_b = st.columns(2, gap="large")
    with col_a:
        donut = go.Figure(go.Pie(labels=["Matched", "Missing"],
                                 values=[analysis["matched_count"], analysis["missing_count"]],
                                 hole=0.62, marker=dict(colors=[COLOR_MATCH, COLOR_MISS]), sort=False,
                                 textinfo="value"))
        donut.update_layout(title="Required skills: matched vs missing", height=320,
                            margin=dict(t=50, b=10, l=10, r=10), font=dict(family="Segoe UI, Arial", color="#1B2540"),
                            paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(donut)
    with col_b:
        data = pd.DataFrame(analysis["category_breakdown"])
        bars = go.Figure()
        bars.add_bar(y=data["category"], x=data["matched"], name="Matched", orientation="h", marker_color=COLOR_MATCH)
        bars.add_bar(y=data["category"], x=data["missing"], name="Missing", orientation="h", marker_color=COLOR_MISS)
        bars.update_layout(barmode="stack", title="Skills by category", height=320,
                           margin=dict(t=50, b=10, l=10, r=10), font=dict(family="Segoe UI, Arial", color="#1B2540"),
                           xaxis=dict(dtick=1, title="Number of skills"), yaxis=dict(autorange="reversed"),
                           paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                           legend=dict(orientation="h", y=-0.3))
        st.plotly_chart(bars)


def render_results(analysis):
    st.markdown("### Results")
    c1, c2, c3, c4 = st.columns(4, gap="medium")
    c1.markdown(score_card(analysis), unsafe_allow_html=True)
    c2.markdown(metric_card("Skills matched", analysis["matched_count"],
                            f"of {analysis['required_count']} required", "good"), unsafe_allow_html=True)
    c3.markdown(metric_card("Skills missing", analysis["missing_count"], "found in the job, not in the resume",
                            "bad" if analysis["missing_count"] else "good"), unsafe_allow_html=True)
    c4.markdown(metric_card("Required skills detected", analysis["required_count"], "from the job description"),
                unsafe_allow_html=True)

    st.markdown('<p class="disclaimer">The similarity score measures how similar the wording of two texts is. '
                'It is not a probability of getting hired.</p>', unsafe_allow_html=True)
    if analysis["required_count"] == 0:
        st.warning("No known skills were detected in the job description, so the skill gap cannot be measured.")
    else:
        st.progress(min(analysis["coverage_percent"] / 100, 1.0),
                    text=f"Skill coverage: {analysis['coverage_percent']}%")
        if analysis["missing_count"] == 0:
            st.success("Your resume mentions every detected skill.")
        else:
            st.warning(f"{analysis['missing_count']} skill(s) from the job description were not found in your resume.")

    tab_skills, tab_tips, tab_download = st.tabs(["Skills gap", "Suggestions", "Download report"])
    with tab_skills:
        st.markdown("**Matched skills**")
        st.markdown(badges(analysis["matched_skills"], "badge-match"), unsafe_allow_html=True)
        st.markdown("**Missing skills**")
        st.markdown(badges(analysis["missing_skills"], "badge-miss"), unsafe_allow_html=True)
        st.markdown("**Additional resume skills** (not requested in this job description)")
        st.markdown(badges(analysis["additional_skills"], "badge-extra"), unsafe_allow_html=True)
        st.caption("Skills are found by matching keywords from a dictionary. This can miss skills written "
                   "in other words and cannot tell how well you know a skill.")
        render_charts(analysis)
    with tab_tips:
        st.caption("Rule-based suggestions from your actual results. Add a skill to your resume only if you truly have it.")
        for category in dict.fromkeys(item["category"] for item in analysis["recommendations"]):
            st.markdown(f"**{category}**")
            for item in analysis["recommendations"]:
                if item["category"] == category:
                    st.markdown(f'<div class="tip">{html.escape(item["text"])}</div>', unsafe_allow_html=True)
    with tab_download:
        st.caption("Reports are built from the analysis shown above.")
        d1, d2 = st.columns(2)
        d1.download_button("Download TXT report", build_text_report(analysis),
                           file_name="resume_match_report.txt", mime="text/plain")
        d2.download_button("Download CSV report", build_csv_report(analysis),
                           file_name="resume_match_report.csv", mime="text/csv")


def render_empty_state():
    st.markdown('<div class="empty"><strong>No analysis yet</strong>Add a resume and a job description above, '
                'then select Analyze match. Want to see it work first? Use the demo button.</div>',
                unsafe_allow_html=True)


# ---------- Pages ----------
def page_analyzer():
    st.markdown('<div class="hero"><h1>See how your resume lines up with a job</h1>'
                '<p>Upload a PDF resume, paste a job description, and get a similarity score, a skills gap '
                'and practical next steps. Everything runs on your computer.</p></div>', unsafe_allow_html=True)
    source, uploaded_file = render_inputs()

    b1, b2, b3, _ = st.columns([1.2, 1.2, 1.6, 3])
    analyze_clicked = b1.button("Analyze match", type="primary")
    b2.button("New analysis", on_click=reset_analysis)
    b3.button("Load fictional demo", on_click=start_demo)

    if analyze_clicked:
        handle_analyze(source, uploaded_file)
    if st.session_state.analysis:
        render_results(st.session_state.analysis)
    else:
        render_empty_state()


def page_how_it_works():
    st.markdown('<div class="hero"><h1>How it works</h1><p>Four small steps, each in its own file.</p></div>',
                unsafe_allow_html=True)
    st.markdown("""
1. **Read the PDF** (`resume_parser.py`). PyMuPDF pulls the text out of the PDF in memory.
2. **Compare the wording** (`text_matcher.py`). TF-IDF gives each word a weight, so rare, meaningful words count
   more than common ones. Cosine similarity then measures how close the two weight lists are, from 0% to 100%.
3. **Find skills** (`skills_extractor.py`). A dictionary lists skills and their spellings. Whole-word matching stops
   `Java` from matching inside `JavaScript`.
4. **Suggest next steps** (`recommendations.py`). Simple if-rules turn missing skills into things to learn and projects to build.
""")


def page_limits():
    st.markdown('<div class="hero"><h1>Limits & privacy</h1><p>What this tool can and cannot tell you.</p></div>',
                unsafe_allow_html=True)
    st.markdown(f"""
**Limits**
- {DISCLAIMER}
- Scanned PDFs have no text to read. Export a text-based PDF or paste the text instead.
- The dictionary covers a limited set of skills. Words such as "excel" can also be ordinary English.
- TF-IDF compares words, not meaning, so "ML" and "machine learning" count as different words in the similarity score.

**Privacy**
- Your resume is read in memory and is never saved to disk.
- Only the analysis results are kept in your browser session. They are cleared when you press New analysis.
- The app needs no internet connection and no API key.
""")


def main():
    load_css()
    init_state()
    with st.sidebar:
        st.markdown('<div class="brand">AI Resume Analyzer<br>& Job Matcher</div>'
                    '<div class="brand-sub">Skills gap analysis, offline</div>', unsafe_allow_html=True)
        page = st.radio("Navigation", [PAGE_ANALYZER, PAGE_HOW, PAGE_LIMITS], label_visibility="collapsed")
        st.markdown('<div class="side-note">All sample data is fictional. Results are suggestions, '
                    'not a guarantee of any hiring outcome.</div>', unsafe_allow_html=True)
    {PAGE_ANALYZER: page_analyzer, PAGE_HOW: page_how_it_works, PAGE_LIMITS: page_limits}[page]()


main()
