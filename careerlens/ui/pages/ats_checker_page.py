"""ATS-style resume checker page."""
from __future__ import annotations

import streamlit as st

from ... import config, database as db
from ...ats_checker import evaluate_resume, keywords_for_career
from ...careers import CAREER_NAMES
from ...resume_parser import parse_resume_text
from .. import theme
from ..common import demo_note, no_resume_state, pick_resume, show_flash

ICON = {"pass": ("✓ Pass", "good"), "warn": ("! Improve", "warn"), "fail": ("✗ Fix", "bad")}


def render() -> None:
    theme.page_header("ATS-Style Resume Checker", "Check structure, contact details, sections and keywords the way applicant tracking systems tend to read a resume.")
    show_flash()
    theme.callout(config.ATS_DISCLAIMER, "warn")
    source = st.radio("Resume source", ["Saved resume", "Paste text"], horizontal=True)
    prof = None
    if source == "Saved resume":
        picked = pick_resume("Resume")
        if not picked:
            no_resume_state()
            return
        row, prof = picked
        demo_note(row["is_demo"])
    else:
        text = st.text_area("Paste resume text", height=200)
        if len(text.strip()) >= config.MIN_RESUME_CHARS:
            prof = parse_resume_text(text, "pasted_text")
        else:
            st.info(f"Paste at least {config.MIN_RESUME_CHARS} characters to run the check.")
            return

    s = db.get_settings()
    jobs = db.list_jobs()
    a, b = st.columns(2)
    mode = a.radio("Compare keywords with", ["Career profile", "Saved job", "Nothing"], horizontal=True)
    kws, src = None, ""
    if mode == "Career profile":
        pref = s["preferred_career"] if s["preferred_career"] in CAREER_NAMES else CAREER_NAMES[0]
        career = b.selectbox("Career", CAREER_NAMES, index=CAREER_NAMES.index(pref))
        kws, src = keywords_for_career(career), f"{career} core skills"
    elif mode == "Saved job":
        if not jobs:
            b.warning("No saved jobs yet.")
        else:
            by_id = {j["id"]: j for j in jobs}
            jid = b.selectbox("Job", list(by_id), format_func=lambda i: by_id[i]["title"])
            kws = by_id[jid]["required_skills"] + by_id[jid]["optional_skills"] + by_id[jid]["keywords"][:8]
            src = by_id[jid]["title"]

    rep = evaluate_resume(prof, kws, src)
    st.divider()
    c1, c2 = st.columns([1, 2.3])
    c1.markdown(theme.score_ring(rep.score, "ATS-style score", 150), unsafe_allow_html=True)
    with c2:
        theme.md("<b>Section checklist</b>")
        for it in rep.items:
            label, kind = ICON[it.status]
            theme.md(f'<div class="cl-row"><span>{theme.chip(label, kind)} <b>{theme.esc(it.name)}</b><br><span class="cl-small">{theme.esc(it.detail)}</span></span>'
                     f'<span class="a">{it.points:.1f} / {it.max_points:g}</span></div>')

    a, b = st.columns(2)
    with a:
        theme.card(theme.chips(rep.missing_sections, "bad", "No recommended sections are missing"), "Missing sections", True)
        theme.card(theme.chips(rep.keyword_matched, "good", "-"), "Keywords found", True)
    with b:
        theme.card(theme.chips(rep.keyword_missing, "warn", "-" if kws else "Select a career or job to compare"), "Keyword suggestions (add only if true for you)", True)
    st.markdown("#### Improvement recommendations")
    if rep.recommendations:
        for r in rep.recommendations:
            st.markdown(f"- {r}")
    else:
        theme.callout("No major issues found by this analyzer.", "good")
