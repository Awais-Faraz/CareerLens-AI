"""CareerLens AI - Streamlit entry point.  Run with:  streamlit run app.py"""
from __future__ import annotations

import streamlit as st

from careerlens import config, database as db
from careerlens.ui import common, navigation, theme
from careerlens.ui.pages import (ats_checker_page, career_explorer, home, interview_page, job_analyzer, job_matching,
                                 job_tracker, project_recommender, reports_page, resume_analyzer, roadmap_page,
                                 settings_page, skill_gap_page)

st.set_page_config(page_title=config.APP_NAME, page_icon="assets/icon.svg", layout="wide", initial_sidebar_state="expanded")
theme.inject_css()
common.init_app()
st.logo("assets/logo.svg", icon_image="assets/icon.svg")

P = st.Page
pages = {
    "dashboard": P(home.render, title="Dashboard", icon=":material/dashboard:", url_path="dashboard", default=True),
    "resume": P(resume_analyzer.render, title="Resume Analyzer", icon=":material/description:", url_path="resume-analyzer"),
    "jobs": P(job_analyzer.render, title="Job Analyzer", icon=":material/work:", url_path="job-analyzer"),
    "matching": P(job_matching.render, title="Job Matching", icon=":material/join_inner:", url_path="job-matching"),
    "gap": P(skill_gap_page.render, title="Skill Gap", icon=":material/query_stats:", url_path="skill-gap"),
    "roadmap": P(roadmap_page.render, title="Career Roadmap", icon=":material/route:", url_path="roadmap"),
    "ats": P(ats_checker_page.render, title="ATS Checker", icon=":material/fact_check:", url_path="ats-checker"),
    "interview": P(interview_page.render, title="Interview Prep", icon=":material/record_voice_over:", url_path="interview-prep"),
    "explorer": P(career_explorer.render, title="Career Explorer", icon=":material/explore:", url_path="career-explorer"),
    "projects": P(project_recommender.render, title="Project Ideas", icon=":material/lightbulb:", url_path="project-ideas"),
    "tracker": P(job_tracker.render, title="Job Tracker", icon=":material/checklist:", url_path="job-tracker"),
    "reports": P(reports_page.render, title="Reports", icon=":material/download:", url_path="reports"),
    "settings": P(settings_page.render, title="Settings", icon=":material/settings:", url_path="settings"),
}
navigation.register(pages)
nav = st.navigation({
    "Overview": [pages["dashboard"]],
    "Analyze": [pages["resume"], pages["jobs"], pages["matching"], pages["gap"], pages["ats"]],
    "Grow": [pages["roadmap"], pages["interview"], pages["explorer"], pages["projects"]],
    "Manage": [pages["tracker"], pages["reports"], pages["settings"]],
})

with st.sidebar:
    cur = common.active_resume()
    c = db.counts()
    if cur:
        theme.md(f'<div class="cl-card tight"><div class="cl-small">Active resume</div><b>{theme.esc(cur[0]["filename"][:34])}</b>'
                 f'{"<br>" + theme.chip("DEMO", "demo") if cur[0]["is_demo"] else ""}</div>')
    else:
        theme.md('<div class="cl-card tight"><div class="cl-small">Active resume</div><b>None yet</b></div>')
    st.caption(f"{config.APP_NAME} v{config.VERSION}  -  runs 100% locally")

nav.run()
