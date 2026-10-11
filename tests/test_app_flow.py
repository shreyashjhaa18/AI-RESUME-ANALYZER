"""Smoke test: runs the real Streamlit app headlessly and clicks through the demo."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def find_button(app, label):
    return next(button for button in app.button if button.label == label)


def test_demo_flow_shows_results_and_reset_clears_them():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    assert not app.exception

    find_button(app, "Load fictional demo").click().run()
    find_button(app, "Analyze match").click().run()
    assert not app.exception
    assert app.session_state["analysis"] is not None
    assert any("Results" in markdown.value for markdown in app.markdown)

    find_button(app, "New analysis").click().run()
    assert app.session_state["analysis"] is None
    assert app.session_state["jd_text"] == ""


def test_empty_job_description_shows_error():
    app = AppTest.from_file(APP_PATH, default_timeout=30).run()
    app.radio(key="resume_source").set_value("Use fictional sample").run()
    find_button(app, "Analyze match").click().run()
    assert len(app.error) == 1
    assert "job description" in app.error[0].value.lower()
