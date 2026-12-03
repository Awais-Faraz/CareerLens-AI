"""Home dashboard: all numbers come from the database (demo rows are labelled)."""
from __future__ import annotations

import streamlit as st

from ... import database as db, sample_data
from ...skill_gap import analyze_gap, readiness_label, target_skills_for
from .. import charts, theme
from ..common import active_resume, flash, show_flash
from ..navigation import go


def render() -> None:
    show_flash()
    s = db.get_settings()
    c = db.counts()
    name = s["user_name"].strip()
    theme.md(f'<div class="cl-hero"><h1>Welcome{", " + theme.esc(name) if name else ""}</h1>'
             f'<p>Analyze your resume, compare it with real job descriptions, close skill gaps and track your applications. '
             f'Everything runs locally on your computer.</p></div>')

    has_data = c["resumes"]["total"] or c["jobs"]["total"]
    demo_total = sum(c[t]["demo"] for t in ("resumes", "jobs", "career_roadmaps", "saved_opportunities"))
    if demo_total:
        theme.callout(f"{demo_total} records on this dashboard are DEMO sample data. Remove them anytime in Settings.", "demo")
    if not has_data:
        theme.empty_state("Your dashboard is empty", "Upload your resume to get started, or load clearly labelled demo data to explore every feature right away.")
        a, b, _ = st.columns([1, 1, 3])
        if a.button("Analyze my resume", type="primary"):
            go("resume")
        if b.button("Load demo data"):
            res = sample_data.load_demo_data()
            flash("Demo data loaded." if res["loaded"] else res["reason"])
            st.rerun()
        return

    cur = active_resume()
    readiness_val, readiness_txt, rcol = "-", "Analyze a resume first", None
    gap = None
    if cur:
        _, prof = cur
        career = s["preferred_career"]
        gap = analyze_gap(prof.skill_names, target_skills_for(career), prof.raw_text, int(s["weekly_hours"]), s["skill_level"], career,
                          len(prof.projects), len(prof.certifications), prof.completeness)
        readiness_val, readiness_txt, rcol = f"{gap.readiness:.0f}", f"{readiness_label(gap.readiness)} for {career}", theme.score_color(gap.readiness)

    def sub(t, key):
        d = c[key]["demo"]
        return f"{d} demo" if d else "all yours"

    cols = st.columns(5)
    cols[0].markdown(theme.stat_card("Resumes analyzed", c["resumes"]["total"], sub(0, "resumes")), unsafe_allow_html=True)
    cols[1].markdown(theme.stat_card("Jobs analyzed", c["jobs"]["total"], sub(0, "jobs")), unsafe_allow_html=True)
    cols[2].markdown(theme.stat_card("Average match score", f'{c["avg_match"]:.0f}%' if c["avg_match"] is not None else "-",
                                     f'{c["matches"]} matches run' if c["matches"] else "Run a job match"), unsafe_allow_html=True)
    cols[3].markdown(theme.stat_card("Skills identified", c["distinct_skills"], "distinct, across resumes"), unsafe_allow_html=True)
    cols[4].markdown(theme.stat_card("Career readiness", readiness_val, readiness_txt, rcol), unsafe_allow_html=True)
    st.write("")

    left, right = st.columns([1.1, 1])
    with left:
        st.markdown("#### Career progress")
        rms = db.list_roadmaps()
        if rms:
            rm_row = rms[0]
            rm = db.get_roadmap(rm_row["id"])
            done = db.done_tasks(rm_row["id"])
            names, pct = [], []
            for ph in rm.phases:
                ids = [t["id"] for t in ph["tasks"]]
                names.append(f'{ph["index"]}. {ph["name"]}')
                pct.append(100 * len([i for i in ids if i in done]) / len(ids) if ids else 0)
            d, t = db.roadmap_completion(rm_row["id"])
            st.caption(f'Latest roadmap: {rm_row["career"]} ({rm_row["level"]}){"  [DEMO]" if rm_row["is_demo"] else ""} - {d} of {t} tasks done')
            st.plotly_chart(charts.phase_progress(names, pct), width="stretch", config={"displayModeBar": False})
        else:
            theme.empty_state("No roadmap yet", "Generate a personalised learning roadmap to track your progress here.")
            if st.button("Create a roadmap"):
                go("roadmap")
    with right:
        st.markdown("#### Skill distribution")
        if cur:
            st.caption(f"Based on {cur[0]['filename']}")
            st.plotly_chart(charts.category_donut(cur[1].skills), width="stretch", config={"displayModeBar": False})
        else:
            theme.empty_state("No skills yet", "Skills appear after you analyze a resume.")

    l2, r2 = st.columns([1.1, 1])
    with l2:
        st.markdown("#### Recent activity")
        acts = db.recent_activity(8)
        if acts:
            html = "".join(f'<div class="cl-row"><span><b>{theme.esc(a["kind"])}</b> {theme.esc(a["detail"])}'
                           f'{" " + theme.chip("DEMO", "demo") if a["is_demo"] else ""}</span><span class="a">{theme.esc(a["ts"][:16].replace("T", " "))}</span></div>' for a in acts)
            theme.card(html, tight=True)
        else:
            st.caption("Nothing yet.")
    with r2:
        st.markdown("#### Quick actions")
        actions = [("Analyze resume", "resume", "primary"), ("Add a job", "jobs", "secondary"), ("Match jobs", "matching", "secondary"),
                   ("Skill gap", "gap", "secondary"), ("Build roadmap", "roadmap", "secondary"), ("Practice interview", "interview", "secondary")]
        for i in range(0, len(actions), 2):
            cc = st.columns(2)
            for col, (label, key, kind) in zip(cc, actions[i:i + 2]):
                if col.button(label, key=f"qa_{key}", type=kind, width="stretch"):
                    go(key)
