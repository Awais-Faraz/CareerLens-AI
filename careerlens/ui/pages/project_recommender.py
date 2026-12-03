"""Project Recommendation page."""
from __future__ import annotations

import streamlit as st

from ... import config, database as db
from ...careers import CAREER_NAMES
from ...projects import recommend_projects
from ...skill_gap import analyze_gap, target_skills_for
from .. import theme
from ..common import demo_note, pick_resume, show_flash


def render() -> None:
    theme.page_header("Project Recommendations", "Projects chosen by logic: your target career, current level, skills you have and skills you still need.")
    show_flash()
    s = db.get_settings()
    picked = pick_resume("Resume (optional)", allow_none="No resume (assume no skills yet)")
    a, b = st.columns(2)
    pref = s["preferred_career"] if s["preferred_career"] in CAREER_NAMES else CAREER_NAMES[0]
    career = a.selectbox("Target career", CAREER_NAMES, index=CAREER_NAMES.index(pref))
    level = b.selectbox("Learning level", config.LEVELS, index=config.LEVELS.index(s["skill_level"]) if s["skill_level"] in config.LEVELS else 0)
    skills, text = set(), ""
    if picked:
        demo_note(picked[0]["is_demo"])
        skills, text = picked[1].skill_names, picked[1].raw_text
    gap = analyze_gap(skills, target_skills_for(career), text)
    missing = {g.skill for g in gap.missing}
    recs = recommend_projects(career, skills, missing, level)

    with st.expander("How recommendations are scored"):
        st.markdown("Score = 35% career fit + 25% level fit + 20% learning value (share of the project's skills you are missing) + "
                    "20% readiness (share of the project's skills you already have). Nothing is random: the same inputs give the same list.")
    tabs = st.tabs(config.LEVELS)
    for tab, lv in zip(tabs, config.LEVELS):
        with tab:
            items = recs[lv]
            if not items:
                st.caption("No projects at this level.")
            for p in items:
                with st.container(border=True):
                    c1, c2 = st.columns([4, 1])
                    c1.markdown(f"#### {p['title']}")
                    c1.write(p["description"])
                    c2.markdown(theme.score_ring(p["score"], "fit", 88, 4), unsafe_allow_html=True)
                    theme.md("<b>Required skills:</b> " + "".join(theme.chip(x, "good" if x in p["have"] else "warn" if x in p["gaps"] else "") for x in p["skills"])
                             + "<br><b>Technologies:</b> " + theme.chips(p["technologies"], "teal"))
                    st.markdown("**Learning outcomes:** " + "; ".join(p["outcomes"]))
                    st.caption("Why: " + " | ".join(p["reasons"]))
