"""Personalised roadmap page with saved task progress."""
from __future__ import annotations

import streamlit as st

from ... import config, database as db
from ...careers import CAREER_NAMES
from ...roadmap import Roadmap, generate_roadmap
from .. import charts, theme
from ..common import confirm_delete, demo_note, fmt_resume, flash, show_flash


def _toggle(roadmap_id: int, task_id: str, key: str) -> None:
    db.set_task_done(roadmap_id, task_id, bool(st.session_state.get(key)))


def render() -> None:
    theme.page_header("Career Roadmap", "A six-phase plan built from your current skills, target career, level and weekly study time. Tick tasks as you finish them; progress is saved.")
    show_flash()
    s = db.get_settings()
    tab_gen, tab_my = st.tabs(["Generate roadmap", "My roadmaps"])

    with tab_gen:
        resumes = db.list_resumes()
        by_id = {r["id"]: r for r in resumes}
        options = [0] + list(by_id)
        active = st.session_state.get("active_resume_id")
        a, b = st.columns(2)
        rid = a.selectbox("Based on resume", options, index=options.index(active) if active in options else (1 if len(options) > 1 else 0),
                          format_func=lambda i: "No resume (start from zero skills)" if i == 0 else fmt_resume(by_id[i]))
        pref = s["preferred_career"] if s["preferred_career"] in CAREER_NAMES else CAREER_NAMES[0]
        career = b.selectbox("Target career", CAREER_NAMES, index=CAREER_NAMES.index(pref))
        c, d = st.columns(2)
        level = c.selectbox("Your level", config.LEVELS, index=config.LEVELS.index(s["skill_level"]) if s["skill_level"] in config.LEVELS else 0)
        hours = d.number_input("Available study hours per week", 1, 80, int(s["weekly_hours"]))
        if st.button("Generate and save roadmap", type="primary"):
            skills, text, is_demo = set(), "", False
            if rid:
                _, prof = db.get_resume(rid)
                skills, text, is_demo = prof.skill_names, prof.raw_text, bool(by_id[rid]["is_demo"])
            rm = generate_roadmap(career, skills, level, int(hours), text)
            new_id = db.save_roadmap(rid or None, rm, is_demo)
            st.session_state["roadmap_view"] = new_id
            flash(f"Roadmap saved: about {rm.total_weeks} weeks at {int(hours)} hours per week. Open the 'My roadmaps' tab.")
            st.rerun()
        st.caption("Duration = estimated hours of each missing skill, scaled by level (Beginner x1.0, Intermediate x0.8, Advanced x0.65), divided by your weekly hours.")

    with tab_my:
        rms = db.list_roadmaps()
        if not rms:
            theme.empty_state("No roadmaps yet", "Generate one in the first tab and it will appear here with progress tracking.")
            return
        ids = [r["id"] for r in rms]
        meta = {r["id"]: r for r in rms}
        default = st.session_state.get("roadmap_view")
        rid = st.selectbox("Roadmap", ids, index=ids.index(default) if default in ids else 0,
                           format_func=lambda i: f"#{i}  {meta[i]['career']} ({meta[i]['level']}, {meta[i]['weekly_hours']} h/week)  {meta[i]['created_at'][:10]}{'  [DEMO]' if meta[i]['is_demo'] else ''}")
        st.session_state["roadmap_view"] = rid
        demo_note(meta[rid]["is_demo"])
        rm: Roadmap = db.get_roadmap(rid)
        done = db.done_tasks(rid)
        total_tasks = rm.all_task_ids()
        n_done = len(set(total_tasks) & done)
        pct_total = 100 * n_done / len(total_tasks) if total_tasks else 0

        c1, c2 = st.columns([1, 2])
        c1.markdown(theme.score_ring(pct_total, "Complete", 140), unsafe_allow_html=True)
        with c2:
            theme.card(theme.rows([("Target career", rm.career), ("Level", rm.level), ("Study time", f"{rm.weekly_hours} h/week"),
                                   ("Estimated total", f"{rm.total_hours} h  (about {rm.total_weeks} weeks)"),
                                   ("Tasks completed", f"{n_done} of {len(total_tasks)}")]), tight=True)
        names = [f"{p['index']}. {p['name']}" for p in rm.phases]
        pcts = [100 * len([t for t in p["tasks"] if t["id"] in done]) / len(p["tasks"]) if p["tasks"] else 0 for p in rm.phases]
        st.plotly_chart(charts.phase_progress(names, pcts), width="stretch", config={"displayModeBar": False})

        for p, pct in zip(rm.phases, pcts):
            status = "Completed" if pct >= 100 else "In progress" if pct > 0 else "Not started"
            kind = {"Completed": "good", "In progress": "info", "Not started": ""}[status]
            with st.expander(f"Phase {p['index']}: {p['name']}  -  {status} ({pct:.0f}%)", expanded=(0 < pct < 100)):
                theme.md(theme.chip(status, kind) + theme.chip(f"{p['hours']} h", "teal") + theme.chip(f"about {p['weeks']} weeks", ""))
                if p.get("note"):
                    st.caption(p["note"])
                if p["skills"]:
                    st.markdown("**Skills to learn**")
                    theme.md(theme.chips(p["skills"], "info"))
                st.markdown("**Learning objectives**")
                for o in p["objectives"]:
                    st.markdown(f"- {o}")
                if p.get("project"):
                    theme.callout(f"Recommended project: {p['project']['title']}. {p['project']['description']}", "info")
                st.markdown("**Practice tasks** (tick when done)")
                for t in p["tasks"]:
                    key = f"rm{rid}_{t['id']}"
                    st.checkbox(t["text"], value=t["id"] in done, key=key, on_change=_toggle, args=(rid, t["id"], key))
        with st.expander("Delete this roadmap"):
            if confirm_delete("Delete roadmap", f"delrm_{rid}"):
                db.delete_roadmap(rid)
                st.session_state.pop("roadmap_view", None)
                flash("Roadmap deleted.")
                st.rerun()
