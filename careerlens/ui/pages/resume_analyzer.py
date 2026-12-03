"""Resume Analyzer page."""
from __future__ import annotations

import streamlit as st

from ... import config, database as db, sample_data
from ...resume_parser import SECTION_LABELS, RECOMMENDED_SECTIONS, ResumeReadError, parse_resume_pdf, parse_resume_text
from ...skill_extractor import group_by_category
from .. import charts, theme
from ..common import confirm_delete, demo_note, flash, pick_resume, show_flash


def _save_and_select(profile, is_demo=False) -> None:
    rid = db.save_resume(profile, is_demo=is_demo)
    st.session_state["active_resume_id"] = rid
    flash(f"Analysis saved: {len(profile.skills)} skills found, completeness {profile.completeness:.0f}, quality {profile.quality:.0f}.")
    st.rerun()


def render() -> None:
    theme.page_header("Resume Analyzer", "Upload a PDF resume, paste text or open a sample. We extract skills, sections and score your resume.")
    show_flash()
    t_up, t_paste, t_sample = st.tabs(["Upload PDF", "Paste text", "Sample resumes"])

    with t_up:
        file = st.file_uploader("Resume (PDF, up to %d MB)" % config.MAX_UPLOAD_MB, type=["pdf"], key="resume_pdf")
        if st.button("Analyze PDF", type="primary", disabled=file is None):
            try:
                with st.spinner("Reading and analyzing your resume..."):
                    prof = parse_resume_pdf(file.getvalue(), file.name)
                _save_and_select(prof)
            except ResumeReadError as exc:
                st.error(str(exc))
            except db.ValidationError as exc:
                st.error(str(exc))
        st.caption("Your file is processed locally and never leaves your computer. Scanned (image-only) PDFs need OCR, which is not included.")

    with t_paste:
        name = st.text_input("Label for this resume", value="Pasted resume")
        text = st.text_area("Paste resume text", height=240, placeholder="Paste the full text of your resume here...")
        if st.button("Analyze text", type="primary"):
            if len(text.strip()) < config.MIN_RESUME_CHARS:
                st.error(f"Please paste at least {config.MIN_RESUME_CHARS} characters of resume text.")
            else:
                _save_and_select(parse_resume_text(text, filename=(name.strip() or "Pasted resume")[:80]))

    with t_sample:
        profiles = sample_data.sample_profiles()
        if not profiles:
            st.warning("Sample resume files were not found in data/sample_resumes.")
        else:
            theme.callout("These are fictional DEMO resumes for trying the app. They are labelled DEMO everywhere.", "demo")
            choice = st.selectbox("Sample resume", profiles, format_func=lambda p: f"{p['name']} - {p['description']}")
            with st.expander("Preview sample text"):
                st.text(sample_data.sample_resume_text(choice["resume_file"]))
            if st.button("Analyze sample resume", type="primary"):
                fname = f"DEMO - {choice['resume_file']}"
                existing = next((r for r in db.list_resumes() if r["filename"] == fname), None)
                if existing:
                    st.session_state["active_resume_id"] = existing["id"]
                    flash("This sample was already analyzed. Showing the saved analysis.", "info")
                    st.rerun()
                _save_and_select(parse_resume_text(sample_data.sample_resume_text(choice["resume_file"]), filename=fname), is_demo=True)

    st.divider()
    picked = pick_resume("Analysis to view")
    if not picked:
        theme.empty_state("No analysis yet", "Analyze a resume above and the full report will appear here.")
        return
    row, p = picked
    demo_note(row["is_demo"])

    c1, c2, c3 = st.columns([1, 1, 2.2])
    c1.markdown(theme.score_ring(p.completeness, "Completeness"), unsafe_allow_html=True)
    c2.markdown(theme.score_ring(p.quality, "Quality"), unsafe_allow_html=True)
    with c3:
        theme.card(theme.rows([
            ("Words / pages", f"{p.word_count} / {p.page_count}"),
            ("Highest degree", p.highest_degree or "Not detected" ) ,
            ("CGPA / GPA", p.gpa or "Not detected"),
            ("Experience (estimated)", f"{p.experience_years} years" if p.experience_years else "None detected"),
            ("Projects / certifications", f"{len(p.projects)} / {len(p.certifications)}"),
            ("Skills detected", f"{len(p.technical_skills)} technical, {len(p.soft_skills)} soft")]), tight=True)

    st.markdown("#### Sections")
    present = set(p.sections_present)
    theme.md("".join(theme.chip(("✓ " if s in present else "✗ ") + SECTION_LABELS[s], "good" if s in present else "bad") for s in RECOMMENDED_SECTIONS))
    if p.missing_sections:
        theme.callout("Missing: " + ", ".join(SECTION_LABELS[s] for s in p.missing_sections) + ". See the ATS Checker for how to fix this.", "warn")

    st.markdown("#### Skills detected")
    if p.skills:
        for cat, names in group_by_category(p.skills).items():
            kind = "teal" if cat == "Soft Skills" else "info"
            theme.card(theme.chips([f"{n} x{p.skills[n]['mentions']}" if p.skills[n]['mentions'] > 1 else n for n in names], kind), cat, tight=True)
        a, b = st.columns(2)
        a.plotly_chart(charts.category_donut(p.skills), width="stretch", config={"displayModeBar": False})
        b.plotly_chart(charts.top_skills_bar(p.skills), width="stretch", config={"displayModeBar": False})
    else:
        theme.callout("No known skills were detected. Add a Skills section that lists tools and languages by name.", "warn")

    a, b = st.columns(2)
    with a:
        theme.card("".join(f"<div class='cl-row'><span>{theme.esc(x)}</span></div>" for x in p.education) or "<span class='cl-small'>No education lines detected</span>", "Education", True)
        theme.card("".join(f"<div class='cl-row'><span>{theme.esc(x)}</span></div>" for x in p.experience_entries) or "<span class='cl-small'>No experience detected</span>", "Experience", True)
    with b:
        theme.card("".join(f"<div class='cl-row'><span>{theme.esc(x)}</span></div>" for x in p.projects) or "<span class='cl-small'>No projects detected</span>", "Projects", True)
        theme.card("".join(f"<div class='cl-row'><span>{theme.esc(x)}</span></div>" for x in p.certifications) or "<span class='cl-small'>No certifications detected</span>", "Certifications", True)
    theme.card(theme.chips(p.keywords, "", "No keywords"), "Relevant keywords (most frequent meaningful words)", True)
    ct = p.contact
    theme.card(theme.rows([("Name (guess)", ct.get("name") or "-"), ("Email", ct.get("email") or "Not found"), ("Phone", ct.get("phone") or "Not found"),
                           ("LinkedIn", ct.get("linkedin") or "Not found"), ("GitHub", ct.get("github") or "Not found")]), "Contact information detected", True)

    with st.expander("How were these scores calculated?"):
        st.markdown("**Completeness (max 100)** adds points for each part of the resume that is present.")
        st.dataframe([{"Check": k.title(), "Points": v, "Max": w} for (k, v), w in zip(p.completeness_breakdown.items(), [15, 5, 20, 20, 15, 15, 5, 5])], hide_index=True, width="stretch")
        st.markdown("**Quality (max 100)** rewards sensible length, many relevant skills, action verbs, measurable results and readability.")
        st.dataframe([{"Check": k, "Points": v} for k, v in p.quality_breakdown.items()], hide_index=True, width="stretch")
    with st.expander("Extracted resume text"):
        st.text_area("Text", p.raw_text, height=300, disabled=True, label_visibility="collapsed")

    with st.expander("Delete this analysis"):
        st.caption("Also removes its saved job matches.")
        if confirm_delete("Delete analysis", f"del_resume_{row['id']}"):
            db.delete_resume(row["id"])
            st.session_state.pop("active_resume_id", None)
            flash("Analysis deleted.")
            st.rerun()
