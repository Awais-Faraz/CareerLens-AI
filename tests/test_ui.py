"""UI tests: run each page in Streamlit's headless AppTest harness and click real widgets."""
import pytest
from streamlit.testing.v1 import AppTest

from careerlens import config, database as db, sample_data

PAGES = {
    "home": "home", "resume": "resume_analyzer", "jobs": "job_analyzer", "matching": "job_matching", "gap": "skill_gap_page",
    "roadmap": "roadmap_page", "ats": "ats_checker_page", "interview": "interview_page", "explorer": "career_explorer",
    "projects": "project_recommender", "tracker": "job_tracker", "reports": "reports_page", "settings": "settings_page",
}


def page(name, **state):
    mod = PAGES[name]
    at = AppTest.from_string(
        "import sys; sys.path.insert(0, %r)\nfrom careerlens.ui import theme, common\ncommon.init_app()\n"
        "from careerlens.ui.pages import %s\n%s.render()" % (str(config.BASE_DIR), mod, mod), default_timeout=90)
    for k, v in state.items():
        at.session_state[k] = v
    return at.run()


def click(at, label):
    matches = [b for b in at.button if b.label == label]
    assert matches, f"button {label!r} not found; have {[b.label for b in at.button]}"
    return matches[0].click().run()


def texts(at):
    return " ".join([e.value for e in at.error] + [e.value for e in at.success] + [e.value for e in at.info] + [e.value for e in at.warning])


@pytest.fixture
def demo():
    sample_data.load_demo_data()


@pytest.mark.parametrize("name", list(PAGES))
def test_page_renders_empty_and_with_data(name):
    assert not page(name).exception
    sample_data.load_demo_data()
    at = page(name)
    assert not at.exception, [e.value for e in at.exception]


def test_resume_paste_flow_saves_to_db():
    at = page("resume")
    ta = next(t for t in at.text_area if t.label == "Paste resume text")
    ta.input("short").run()
    at = click(at, "Analyze text")
    assert "at least" in texts(at) and not db.list_resumes()
    text = (config.SAMPLE_RESUME_DIR / "demo_web_developer.txt").read_text(encoding="utf-8")
    at = page("resume")
    next(t for t in at.text_area if t.label == "Paste resume text").input(text).run()
    at = click(at, "Analyze text")
    assert len(db.list_resumes()) == 1 and not at.exception
    at = page("resume")
    assert any("Skills detected" in m.value for m in at.markdown)


def test_resume_sample_flow_and_delete():
    at = click(page("resume"), "Analyze sample resume")
    rows = db.list_resumes()
    assert len(rows) == 1 and rows[0]["is_demo"] == 1
    click(page("resume"), "Analyze sample resume")  # same sample again must not duplicate
    assert len(db.list_resumes()) == 1
    at = page("resume")
    btn = next(b for b in at.button if b.label == "Delete analysis")
    assert btn.disabled  # needs the confirmation checkbox first
    next(c for c in at.checkbox if c.label.startswith("I understand")).check().run()
    click(at, "Delete analysis")
    assert db.list_resumes() == []


def test_job_form_validation_and_save():
    at = page("jobs")
    at = click(at, "Analyze and save")
    assert "job title" in texts(at).lower() and not db.list_jobs()
    at = page("jobs")
    at = click(at, "Load into form")
    assert at.session_state["job_title"]
    at = click(at, "Analyze and save")
    jobs = db.list_jobs()
    assert len(jobs) == 1 and jobs[0]["required_skills"] and "Python" in jobs[0]["required_skills"]


def test_matching_run_and_rank(demo):
    at = click(page("matching"), "Run match")
    assert db.list_matches() and not at.exception
    at = click(page("matching"), "Rank all jobs")
    rid = db.list_resumes()[0]["id"]
    assert len(db.list_matches(rid)) == len(db.list_jobs())


def test_matching_add_to_tracker(demo):
    before = len(db.list_opportunities())
    at = click(page("matching"), "Run match")
    btn = next(b for b in at.button if b.label == "Add to job tracker")
    btn.click().run()
    assert len(db.list_opportunities()) == before + 1


def test_roadmap_generate_and_progress_persist(demo):
    at = click(page("roadmap"), "Generate and save roadmap")
    n = len(db.list_roadmaps())
    assert n == 5
    at = page("roadmap")
    boxes = [c for c in at.checkbox if c.key and c.key.startswith("rm")]
    assert boxes
    boxes[0].check().run()
    rid = db.list_roadmaps()[0]["id"]
    assert len(db.done_tasks(rid)) == 1
    at = page("roadmap")  # simulate a fresh session / restart
    checked = [c for c in at.checkbox if c.key and c.key.startswith("rm") and c.value]
    assert len(checked) == 1


def test_interview_session_saves_progress(demo):
    at = click(page("interview"), "Start practice session")
    sess = at.session_state["iv_session"]
    assert 5 <= len(sess["questions"]) <= 15
    next(t for t in at.text_area if t.label == "Your answer").input(
        "I would explain the main idea in my own words, give a clear example from a project, and mention the trade-offs I considered.").run()
    at = click(at, "Submit answer")
    assert len(db.list_attempts()) == 1 and not at.exception
    at = click(at, "Next question")
    assert at.session_state["iv_session"]["idx"] == 1
    at = click(at, "Skip")
    assert at.session_state["iv_session"]["idx"] == 2


def test_tracker_add_edit_delete():
    at = page("tracker")
    at = click(at, "Save opportunity")
    assert "title is required" in texts(at).lower() and not db.list_opportunities()
    at = page("tracker")
    next(t for t in at.text_input if t.label == "Job title *").input("Data Analyst")  # form: values are sent on submit
    at = click(at, "Save opportunity")
    opps = db.list_opportunities()
    assert len(opps) == 1 and opps[0]["status"] == "Interested"
    db.update_opportunity(opps[0]["id"], status="Interview")
    at = page("tracker")
    assert not at.exception
    next(c for c in at.checkbox if c.label.startswith("I understand")).check().run()
    click(at, "Delete opportunity")
    assert db.list_opportunities() == []


def test_settings_save_demo_toggle_and_reset():
    at = page("settings")
    next(t for t in at.text_input if t.label == "Your name").input("Ali")  # form: values are sent on submit
    click(at, "Save settings")
    assert db.get_settings()["user_name"] == "Ali"
    at = click(page("settings"), "Load demo data")
    assert sample_data.demo_loaded()
    at = page("settings")
    btn = next(b for b in at.button if b.label == "Reset database")
    assert btn.disabled
    next(t for t in at.text_input if t.label == "Type RESET to confirm").input("RESET").run()
    next(c for c in at.checkbox if c.label.startswith("I understand all")).check().run()
    click(at, "Reset database")
    assert db.counts()["resumes"]["total"] == 0 and db.get_settings()["user_name"] == ""


def test_explorer_checklist_persists():
    at = page("explorer")
    box = next(c for c in at.checkbox if c.key and c.key.startswith("chk_"))
    box.check().run()
    at = page("explorer")
    assert any(c.value for c in at.checkbox if c.key and c.key.startswith("chk_"))


def test_user_text_is_escaped_in_html():
    db.add_opportunity("<script>alert(1)</script>", "<b>Evil</b>")
    from careerlens.ui import theme
    assert "<script>" not in theme.chip("<script>alert(1)</script>")
    assert not page("tracker").exception


def test_full_app_with_navigation_starts():
    at = AppTest.from_file(str(config.BASE_DIR / "app.py"), default_timeout=90).run()
    assert not at.exception, [e.value for e in at.exception]


def test_tracker_save_changes_path_with_dates(demo):
    at = page("tracker")
    assert not at.exception
    at = click(at, "Save changes")  # nothing edited: must report that, not crash
    assert not at.exception and "No changes" in texts(at)
