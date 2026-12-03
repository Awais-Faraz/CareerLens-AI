"""Career Explorer page."""
from __future__ import annotations

import json

import streamlit as st

from ... import database as db
from ...careers import CAREER_NAMES, CAREERS, importance_priority
from ...projects import projects_for_career
from .. import theme
from ..common import active_resume, flash, show_flash
from ..navigation import go


def _project_cards(projects) -> None:
    if not projects:
        st.caption("No projects listed.")
    for p in projects:
        with st.expander(f"{p['title']}"):
            st.write(p["description"])
            theme.md("<b>Skills:</b> " + theme.chips(p["skills"], "info") + "<br><b>Technologies:</b> " + theme.chips(p["technologies"], "teal"))
            st.markdown("**You will learn:** " + "; ".join(p["outcomes"]))


def _toggle_check(career: str, idx: int, key: str) -> None:
    stored = json.loads(db.get_setting(f"checklist::{career}", "[]"))
    done = set(stored)
    (done.add if st.session_state.get(key) else done.discard)(idx)
    db.set_setting(f"checklist::{career}", json.dumps(sorted(done)))


def render() -> None:
    theme.page_header("Career Explorer", "General, non-salary profiles of popular technology careers: skills, learning topics, projects and a preparation checklist.")
    show_flash()
    s = db.get_settings()
    pref = s["preferred_career"] if s["preferred_career"] in CAREER_NAMES else CAREER_NAMES[0]
    career = st.selectbox("Career", CAREER_NAMES, index=CAREER_NAMES.index(pref))
    prof = CAREERS[career]
    cur = active_resume()
    have = cur[1].skill_names if cur else set()

    theme.card(f"<p style='margin:0'>{theme.esc(prof['overview'])}</p>", career)
    a, b, _ = st.columns([1.3, 1.3, 3])
    if career != s["preferred_career"] and a.button("Set as my target career", type="primary"):
        db.set_setting("preferred_career", career)
        flash(f"{career} is now your target career.")
        st.rerun()
    if b.button("Build roadmap"):
        go("roadmap")

    t1, t2, t3, t4 = st.tabs(["Core skills", "Learning topics", "Projects", "Preparation checklist"])
    with t1:
        if not cur:
            st.caption("Analyze a resume to see which of these skills you already have.")
        rows = [{"Skill": k, "Importance (1-5)": v, "Priority": importance_priority(v),
                 "You have it": ("Yes" if k in have else "No") if cur else "-"} for k, v in sorted(prof["core"].items(), key=lambda kv: (-kv[1], kv[0]))]
        st.dataframe(rows, hide_index=True, width="stretch")
    with t2:
        for t in prof["topics"]:
            st.markdown(f"- {t}")
    with t3:
        l, r = st.columns(2)
        with l:
            st.markdown("**Beginner projects**")
            _project_cards(projects_for_career(career, "Beginner"))
        with r:
            st.markdown("**Intermediate and advanced projects**")
            _project_cards(projects_for_career(career, "Intermediate") + projects_for_career(career, "Advanced"))
    with t4:
        done = set(json.loads(db.get_setting(f"checklist::{career}", "[]")))
        st.caption("Your ticks are saved.")
        for i, item in enumerate(prof["checklist"]):
            key = f"chk_{prof['key']}_{i}"
            st.checkbox(item, value=i in done, key=key, on_change=_toggle_check, args=(career, i, key))
        st.progress(len(done & set(range(len(prof["checklist"])))) / len(prof["checklist"]))
