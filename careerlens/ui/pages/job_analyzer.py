"""Job Description Analyzer page."""
from __future__ import annotations

import streamlit as st

from ... import database as db, sample_data
from ...matching_engine import analyze_job, job_from_dict, match_resume_to_job
from ...skill_extractor import parse_skill_list
from ...skills_data import all_skill_names
from .. import theme
from ..common import active_resume, confirm_delete, flash, show_flash

KEYS = ["job_title", "job_company", "job_desc", "job_req_sel", "job_req_txt", "job_opt_sel", "job_opt_txt", "job_exp", "job_edu"]


def _load_sample(index: int) -> None:
    j = sample_data.sample_jobs()[index]
    st.session_state.update(job_title=j["title"], job_company=j["company"], job_desc=j["description"],
                            job_req_sel=[], job_req_txt="", job_opt_sel=[], job_opt_txt="",
                            job_exp=j.get("experience_req", ""), job_edu=j.get("education_req", ""))


def _clear() -> None:
    for k in KEYS:
        st.session_state[k] = [] if k.endswith("_sel") else ""


def render() -> None:
    theme.page_header("Job Description Analyzer", "Paste a job post. We extract the required and optional skills and keywords, then save it for matching.")
    show_flash()
    for k in KEYS:
        st.session_state.setdefault(k, [] if k.endswith("_sel") else "")

    samples = sample_data.sample_jobs()
    if samples:
        c1, c2 = st.columns([3, 1])
        idx = c1.selectbox("Load a sample job (DEMO)", range(len(samples)),
                           format_func=lambda i: f"{samples[i]['category']} - {samples[i]['company']}")
        c2.write("")
        c2.write("")
        c2.button("Load into form", on_click=_load_sample, args=(idx,), width="stretch")

    with st.container(border=True):
        a, b = st.columns(2)
        a.text_input("Job title *", key="job_title", placeholder="e.g. Machine Learning Engineer")
        b.text_input("Company", key="job_company", placeholder="e.g. Acme Corp")
        st.text_area("Job description *", key="job_desc", height=240, placeholder="Paste the full job description...")
        a, b = st.columns(2)
        a.multiselect("Required skills (optional)", all_skill_names(), key="job_req_sel", help="Skills in the text are detected automatically; add any that are missing.")
        a.text_input("Other required skills (comma-separated)", key="job_req_txt")
        b.multiselect("Optional / preferred skills", all_skill_names(), key="job_opt_sel")
        b.text_input("Other optional skills (comma-separated)", key="job_opt_txt")
        a, b = st.columns(2)
        a.text_input("Experience requirement", key="job_exp", placeholder="e.g. 1-3 years")
        b.text_input("Education requirement", key="job_edu", placeholder="e.g. Bachelor's in Computer Science")
        ca, cb, _ = st.columns([1, 1, 3])
        analyze = ca.button("Analyze and save", type="primary")
        cb.button("Clear form", on_click=_clear)

    if analyze:
        title, desc = st.session_state.job_title.strip(), st.session_state.job_desc.strip()
        if not title:
            st.error("Enter a job title.")
        elif len(desc) < 30:
            st.error("Paste a job description with at least 30 characters.")
        else:
            req = list(st.session_state.job_req_sel) + parse_skill_list(st.session_state.job_req_txt)
            opt = list(st.session_state.job_opt_sel) + parse_skill_list(st.session_state.job_opt_txt)
            job = analyze_job(title, desc, st.session_state.job_company, req, opt, st.session_state.job_exp.strip(), st.session_state.job_edu.strip())
            try:
                jid = db.save_job(job)
                st.session_state["last_job_id"] = jid
                flash(f"Saved '{job.title}'. Found {len(job.required_skills)} required and {len(job.optional_skills)} optional skills.")
                st.rerun()
            except db.ValidationError as exc:
                st.error(str(exc))

    st.divider()
    st.markdown("#### Saved jobs")
    jobs = db.list_jobs()
    if not jobs:
        theme.empty_state("No jobs saved", "Load a sample above or paste a real job description, then press Analyze and save.")
        return
    cur = active_resume()
    for j in jobs:
        label = f"{j['title']}" + (f" - {j['company']}" if j["company"] else "") + ("   [DEMO]" if j["is_demo"] else "")
        with st.expander(label, expanded=(j["id"] == st.session_state.get("last_job_id"))):
            st.markdown("**Required skills**")
            theme.md(theme.chips(j["required_skills"], "info", "None detected"))
            st.markdown("**Optional skills**")
            theme.md(theme.chips(j["optional_skills"], "teal", "None"))
            st.markdown("**Top keywords**")
            theme.md(theme.chips(j["keywords"][:15], "", "None"))
            theme.md(theme.rows([("Experience", j["experience_req"] or "Not specified"), ("Education", j["education_req"] or "Not specified")]))
            with st.popover("Read description"):
                st.write(j["description"])
            c1, c2, c3 = st.columns([1, 1, 2])
            if c1.button("Add to tracker", key=f"trk_{j['id']}"):
                score = None
                if cur:
                    score = match_resume_to_job(cur[1].raw_text, cur[1].skill_names, job_from_dict(j)).overall
                db.add_opportunity(j["title"], j["company"] or "", j["description"], score, "Interested", None, "", j["id"], bool(j["is_demo"]))
                flash("Added to your job tracker" + (f" with match score {score:.0f}%." if score is not None else "."))
                st.rerun()
            with c3.popover("Delete job"):
                if confirm_delete("Delete this job", f"deljob_{j['id']}"):
                    db.delete_job(j["id"])
                    flash("Job deleted.")
                    st.rerun()
