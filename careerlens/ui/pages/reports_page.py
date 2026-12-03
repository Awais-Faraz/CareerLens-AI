"""Reports page: PDF and CSV downloads."""
from __future__ import annotations

import streamlit as st

from ... import database as db
from ...ats_checker import evaluate_resume, keywords_for_career
from ...careers import CAREER_NAMES
from ...matching_engine import job_from_dict, match_resume_to_job
from ...reports import build_report_data, report_csv, report_pdf
from ...roadmap import generate_roadmap
from ...skill_gap import analyze_gap, readiness_label, target_skills_for
from .. import theme
from ..common import demo_note, no_resume_state, pick_resume, show_flash


def render() -> None:
    theme.page_header("Reports", "Generate a downloadable report with your resume analysis, skills, readiness, job match, gaps and roadmap.")
    show_flash()
    picked = pick_resume("Resume")
    if not picked:
        no_resume_state()
        return
    row, prof = picked
    demo_note(row["is_demo"])
    s = db.get_settings()
    jobs = db.list_jobs()
    a, b = st.columns(2)
    pref = s["preferred_career"] if s["preferred_career"] in CAREER_NAMES else CAREER_NAMES[0]
    career = a.selectbox("Target career", CAREER_NAMES, index=CAREER_NAMES.index(pref))
    by_id = {j["id"]: j for j in jobs}
    jid = b.selectbox("Job match to include (optional)", [0] + list(by_id), format_func=lambda i: "None" if i == 0 else f"{by_id[i]['title']} - {by_id[i]['company'] or ''}")
    include_rm = st.checkbox("Include recommended roadmap", value=True)

    job = job_from_dict(by_id[jid]) if jid else None
    gap = analyze_gap(prof.skill_names, target_skills_for(career, job), prof.raw_text, int(s["weekly_hours"]), s["skill_level"], career,
                      len(prof.projects), len(prof.certifications), prof.completeness)
    match = match_resume_to_job(prof.raw_text, prof.skill_names, job) if job else None
    rm = generate_roadmap(career, prof.skill_names, s["skill_level"], int(s["weekly_hours"]), prof.raw_text) if include_rm else None
    ats = evaluate_resume(prof, keywords_for_career(career), f"{career} core skills")
    data = build_report_data(prof, career, gap, match, job.title if job else "", rm, ats, bool(row["is_demo"]))

    st.divider()
    st.markdown("#### Report preview")
    c = st.columns(4)
    c[0].markdown(theme.stat_card("Career readiness", f"{gap.readiness:.0f}", readiness_label(gap.readiness), theme.score_color(gap.readiness)), unsafe_allow_html=True)
    c[1].markdown(theme.stat_card("Resume quality", f"{prof.quality:.0f}", f"completeness {prof.completeness:.0f}"), unsafe_allow_html=True)
    c[2].markdown(theme.stat_card("Job match", f"{match.overall:.0f}%" if match else "-", job.title if job else "none selected"), unsafe_allow_html=True)
    c[3].markdown(theme.stat_card("Missing skills", len(gap.missing), f"about {gap.total_weeks} weeks"), unsafe_allow_html=True)
    st.write("")
    stem = f"careerlens_report_{row['id']}"
    d1, d2, _ = st.columns([1, 1, 3])
    try:
        d1.download_button("Download PDF report", report_pdf(data), f"{stem}.pdf", "application/pdf", type="primary")
    except Exception as exc:  # defensive: never crash the page because of PDF layout issues
        d1.error(f"PDF could not be created: {exc}")
    d2.download_button("Download CSV", report_csv(data), f"{stem}.csv", "text/csv")
    st.caption("PDF is built locally with ReportLab. The CSV opens in Excel and contains skills, gaps, match breakdown and roadmap.")
