"""Settings page."""
from __future__ import annotations

import streamlit as st

from ... import config, database as db, sample_data
from ...careers import CAREER_NAMES
from .. import theme
from ..common import flash, show_flash


def render() -> None:
    theme.page_header("Settings", "Your profile, demo mode and data management.")
    show_flash()
    s = db.get_settings()
    st.markdown("#### Profile and preferences")
    with st.form("settings_form"):
        name = st.text_input("Your name", value=s["user_name"])
        career = st.selectbox("Preferred career", CAREER_NAMES, index=CAREER_NAMES.index(s["preferred_career"]) if s["preferred_career"] in CAREER_NAMES else 0)
        a, b = st.columns(2)
        hours = a.number_input("Weekly learning hours", 1, 80, int(s["weekly_hours"]))
        level = b.selectbox("Skill level", config.LEVELS, index=config.LEVELS.index(s["skill_level"]) if s["skill_level"] in config.LEVELS else 0)
        if st.form_submit_button("Save settings", type="primary"):
            try:
                db.save_settings(dict(user_name=name, preferred_career=career, weekly_hours=int(hours), skill_level=level))
                flash("Settings saved.")
                st.rerun()
            except db.ValidationError as exc:
                st.error(str(exc))

    st.divider()
    st.markdown("#### Demo mode")
    c = db.counts()
    demo = sample_data.demo_loaded()
    if demo:
        theme.callout(f"Demo data is loaded: {c['resumes']['demo']} resumes, {c['jobs']['demo']} jobs, {c['career_roadmaps']['demo']} roadmaps, {c['saved_opportunities']['demo']} tracker entries. All are labelled DEMO.", "demo")
    else:
        st.caption("Load fictional sample resumes, jobs, roadmaps and tracker entries to explore the app instantly. Your own data is never changed.")
    d1, d2, _ = st.columns([1, 1, 3])
    if d1.button("Load demo data", disabled=demo, type="primary"):
        res = sample_data.load_demo_data()
        flash(f"Demo data loaded ({res['resumes']} resumes, {res['jobs']} jobs).")
        st.rerun()
    with d2.popover("Remove demo data", disabled=not demo):
        st.write("Deletes only records labelled DEMO. Your own data stays.")
        if st.button("Yes, remove demo data"):
            n = db.delete_demo_data()
            st.session_state.pop("active_resume_id", None)
            flash(f"Removed {n} demo records.")
            st.rerun()

    st.divider()
    st.markdown("#### Data management")
    st.caption(f"Database file: {config.get_db_path()}")
    st.download_button("Export all data (JSON)", db.export_all_json(), "careerlens_export.json", "application/json")
    with st.expander("Reset database (delete ALL data)"):
        theme.callout("This permanently deletes every resume, job, match, roadmap, interview answer, tracker entry and setting.", "warn")
        typed = st.text_input("Type RESET to confirm")
        ok = st.checkbox("I understand all my data will be deleted")
        if st.button("Reset database", disabled=not (ok and typed.strip() == "RESET")):
            db.reset_database()
            for k in list(st.session_state.keys()):
                if k != "_db_ready":
                    del st.session_state[k]
            flash("Database reset. You are starting fresh.")
            st.rerun()
