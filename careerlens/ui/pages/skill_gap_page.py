"""Skill Gap Analysis page."""
from __future__ import annotations

import streamlit as st

from ... import config, database as db
from ...careers import CAREER_NAMES
from ...matching_engine import job_from_dict
from ...skill_gap import analyze_gap, readiness_label, target_skills_for
from ...skills_data import CATEGORY_ORDER, category_of
from .. import charts, theme
from ..common import demo_note, no_resume_state, pick_resume, show_flash


def render() -> None:
    theme.page_header("Skill Gap Analysis", "See which skills you have, which are missing, how important they are and what to learn first.")
    show_flash()
    picked = pick_resume("Resume")
    if not picked:
        no_resume_state()
        return
    row, prof = picked
    demo_note(row["is_demo"])
    s = db.get_settings()
    jobs = db.list_jobs()

    a, b, c = st.columns([1.2, 1.4, 1])
    mode = a.radio("Target based on", ["Career", "Saved job", "Career + job"], horizontal=False)
    career = None
    job = None
    if mode in ("Career", "Career + job"):
        pref = s["preferred_career"] if s["preferred_career"] in CAREER_NAMES else CAREER_NAMES[0]
        career = b.selectbox("Target career", CAREER_NAMES, index=CAREER_NAMES.index(pref))
    if mode in ("Saved job", "Career + job"):
        if not jobs:
            st.warning("No saved jobs yet. Add one in Job Analyzer, or switch the target to Career.")
            return
        by_id = {j["id"]: j for j in jobs}
        ids = list(by_id)
        default = st.session_state.pop("gap_job_id", None)
        jid = b.selectbox("Target job", ids, index=ids.index(default) if default in ids else 0,
                          format_func=lambda i: f"{by_id[i]['title']} - {by_id[i]['company'] or 'no company'}")
        job = job_from_dict(by_id[jid])
    hours = c.number_input("Weekly study hours", 1, 80, int(s["weekly_hours"]))
    level = c.selectbox("Skill level", config.LEVELS, index=config.LEVELS.index(s["skill_level"]) if s["skill_level"] in config.LEVELS else 0)

    target = target_skills_for(career, job)
    label = " + ".join(x for x in [career, job.title if job else None] if x)
    gap = analyze_gap(prof.skill_names, target, prof.raw_text, hours, level, label, len(prof.projects), len(prof.certifications), prof.completeness)

    st.divider()
    r1, r2, r3 = st.columns([1.1, 1.4, 1.4])
    r1.markdown(theme.score_ring(gap.readiness, "Readiness", 150), unsafe_allow_html=True)
    with r2:
        theme.md(f"<b>{theme.esc(readiness_label(gap.readiness))}</b> for {theme.esc(label)}")
        for k, v in gap.readiness_breakdown.items():
            mx = {"Skill coverage": 70, "Project evidence": 15, "Resume completeness": 10, "Certifications": 5}[k]
            theme.md(theme.progress_bar(100 * v / mx, k, f"{v:.1f} / {mx}"))
    with r3:
        theme.card(theme.rows([("Skills you have", len(gap.have)), ("Skills missing", len(gap.missing)),
                               ("Weighted coverage", f"{gap.coverage:.0f}%"),
                               ("Estimated study time", f"{gap.total_hours} h"),
                               (f"At {gap.weekly_hours} h per week", f"about {gap.total_weeks} weeks")]), tight=True)
    with st.expander("Readiness formula"):
        st.markdown("**Career readiness** = 70% importance-weighted skill coverage + 15% project evidence (up to 3 projects) + "
                    "10% resume completeness + 5% certifications (up to 2). Skill importance ranges from 1 to 5; "
                    "4-5 is *High* priority, 3 *Medium*, 1-2 *Low*. Study hours are rough planning estimates for reaching entry-level "
                    "competence and are scaled by your skill level.")

    st.markdown("#### Skills you have vs. skills you need")
    left, right = st.columns(2)
    with left:
        counts = {}
        for pr in ("High", "Medium", "Low"):
            counts[pr] = (len([g for g in gap.have if g.priority == pr]), len(gap.by_priority(pr)))
        st.plotly_chart(charts.gap_priority_bar(counts), width="stretch", config={"displayModeBar": False})
    with right:
        cats = [c for c in CATEGORY_ORDER + ["Other Skills"] if any(category_of(s_) == c for s_ in target)]
        if len(cats) >= 3:
            have_pct = []
            for cat in cats:
                total = sum(i for s_, i in target.items() if category_of(s_) == cat)
                got = sum(g.importance for g in gap.have if g.category == cat)
                have_pct.append(round(100 * got / total, 1) if total else 0)
            st.plotly_chart(charts.radar(cats, have_pct, [100] * len(cats)), width="stretch", config={"displayModeBar": False})
        else:
            st.caption("Not enough categories for a radar chart; see the table below.")

    t1, t2 = st.tabs(["Missing skills and learning order", "Skills you already have"])
    with t1:
        if not gap.missing:
            theme.callout("You cover every skill in this target. Focus on projects and interview practice.", "good")
        else:
            for pr, kind in (("High", "bad"), ("Medium", "warn"), ("Low", "teal")):
                items = gap.by_priority(pr)
                if items:
                    st.markdown(f"**{pr} priority ({len(items)})**")
                    theme.md(theme.chips([g.skill for g in items], kind))
            st.markdown("**Recommended learning order** (prerequisites first, then importance)")
            st.dataframe([{"Order": g.order, "Skill": g.skill, "Category": g.category, "Priority": g.priority, "Importance (1-5)": g.importance,
                           "Est. hours": g.hours, "Est. weeks": g.weeks} for g in gap.missing], hide_index=True, width="stretch")
            st.plotly_chart(charts.hours_bar([(g.skill, g.hours, g.priority) for g in gap.missing]), width="stretch", config={"displayModeBar": False})
    with t2:
        theme.md(theme.chips([f"{g.skill} (importance {g.importance})" for g in gap.have], "good", "No target skills found yet"))
