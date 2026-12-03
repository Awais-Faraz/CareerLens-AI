"""Job Matching page: single match and ranking."""
from __future__ import annotations

import streamlit as st

from ... import database as db
from ...matching_engine import job_from_dict, match_resume_to_job, rank_jobs
from .. import charts, theme
from ..common import demo_note, flash, no_resume_state, pick_resume, show_flash
from ..navigation import go

FORMULA = """
**Overall match = weighted sum of five parts (each 0-100):**

| Part | Weight | What it measures |
|---|---|---|
| Required skill coverage | 35% | Required skills that appear on your resume |
| Optional skill coverage | 10% | Preferred skills that appear on your resume |
| Technical skill coverage | 15% | All technical skills found anywhere in the job text |
| TF-IDF text similarity | 20% | Cosine similarity between resume and job text, rescaled (0.45 cosine = 100%) |
| Keyword coverage | 20% | The job's top 25 keywords that appear in your resume |

If a job lists no optional skills, that weight is shared proportionally by the other parts.
The calculation is deterministic: the same resume and job always give the same score.
"""


def _skills_block(r) -> None:
    a, b = st.columns(2)
    with a:
        theme.card("<b>Matching required skills</b><br>" + theme.chips(r.matching_skills, "good", "None yet") +
                   "<br><b>Matching optional skills</b><br>" + theme.chips(r.matching_optional, "teal", "None"), tight=True)
        theme.card("<b>Additional skills you have</b><br>" + theme.chips(r.additional_skills[:12], "info", "None"), tight=True)
    with b:
        theme.card("<b>Missing required skills</b><br>" + theme.chips(r.missing_required, "bad", "None - great!") +
                   "<br><b>Missing optional skills</b><br>" + theme.chips(r.missing_optional, "warn", "None"), tight=True)
        theme.card("<b>Missing job keywords</b><br>" + theme.chips(r.missing_keywords[:12], "warn", "None"), tight=True)


def show_result(r, job_row: dict, resume_row: dict) -> None:
    c = st.columns([1.1, 1, 1, 1, 1])
    c[0].markdown(theme.score_ring(r.overall, r.label, 150), unsafe_allow_html=True)
    c[1].markdown(theme.stat_card("Technical skills", f"{r.technical:.0f}%", "all tech skills in job"), unsafe_allow_html=True)
    c[2].markdown(theme.stat_card("Keywords", f"{r.keyword:.0f}%", "job keywords found"), unsafe_allow_html=True)
    c[3].markdown(theme.stat_card("Required skills", f"{r.required_coverage:.0f}%", f"{len(r.matching_skills)} of {len(r.matching_skills) + len(r.missing_required)}"), unsafe_allow_html=True)
    c[4].markdown(theme.stat_card("Text similarity", f"{r.tfidf_score:.0f}%", f"cosine {r.tfidf_cosine:.2f}"), unsafe_allow_html=True)
    theme.callout(r.explanation, "info")

    a, b = st.columns([1, 1.1])
    with a:
        st.markdown("#### How the score was calculated")
        st.dataframe([{"Component": x["component"], "Score %": x["score"], "Weight %": x["weight"], "Points": x["points"]} for x in r.breakdown]
                     + [{"Component": "TOTAL", "Score %": None, "Weight %": 100.0, "Points": r.overall}], hide_index=True, width="stretch")
    with b:
        st.plotly_chart(charts.match_breakdown(r.breakdown), width="stretch", config={"displayModeBar": False})

    _skills_block(r)
    s, w = st.columns(2)
    with s:
        st.markdown("#### Strengths")
        for x in r.strengths:
            st.markdown(f"- {x}")
    with w:
        st.markdown("#### Weaknesses")
        for x in r.weaknesses:
            st.markdown(f"- {x}")
    with st.expander("Scoring formula"):
        st.markdown(FORMULA)

    c1, c2, _ = st.columns([1, 1, 3])
    if c1.button("Add to job tracker", key=f"mt_trk_{job_row['id']}"):
        db.add_opportunity(job_row["title"], job_row["company"] or "", job_row["description"], r.overall, "Interested", None, "", job_row["id"], bool(job_row["is_demo"]))
        flash("Added to your job tracker.")
        st.rerun()
    if c2.button("See skill gap", key=f"mt_gap_{job_row['id']}"):
        st.session_state["gap_job_id"] = job_row["id"]
        go("gap")


def render() -> None:
    theme.page_header("Job Matching Engine", "Compare a resume with a job description using TF-IDF, cosine similarity and skill overlap.")
    show_flash()
    jobs = db.list_jobs()
    picked = pick_resume("Resume")
    if not picked:
        no_resume_state()
        return
    if not jobs:
        theme.empty_state("No jobs to match against", "Add a job description (or load a sample) first.")
        if st.button("Add a job", type="primary"):
            go("jobs")
        return
    row, prof = picked
    demo_note(row["is_demo"])
    tab1, tab2 = st.tabs(["Match one job", "Rank all jobs"])

    with tab1:
        by_id = {j["id"]: j for j in jobs}
        ids = [j["id"] for j in jobs]
        default = st.session_state.get("last_job_id")
        if default not in ids:
            pref = db.get_settings()["preferred_career"].lower()
            default = next((j["id"] for j in jobs if pref in j["title"].lower() or j["title"].lower() in pref), None)
        job_id = st.selectbox("Job", ids, index=ids.index(default) if default in ids else 0,
                              format_func=lambda i: f"{by_id[i]['title']} - {by_id[i]['company'] or 'no company'}{'  [DEMO]' if by_id[i]['is_demo'] else ''}")
        job_row = by_id[job_id]
        if st.button("Run match", type="primary"):
            r = match_resume_to_job(prof.raw_text, prof.skill_names, job_from_dict(job_row))
            db.save_match(row["id"], job_id, r)
            st.session_state["match_view"] = (row["id"], job_id)
        saved = db.get_match(row["id"], job_id)
        if saved:
            show_result(saved, job_row, row)
        else:
            theme.empty_state("No result yet", "Press Run match to calculate the score for this resume and job.")

    with tab2:
        st.caption("Ranks every saved job for the selected resume. Results are saved to the database.")
        if st.button("Rank all jobs", type="primary"):
            ranked = rank_jobs(prof.raw_text, prof.skill_names, [(j["id"], job_from_dict(j)) for j in jobs])
            for jid, _, r in ranked:
                db.save_match(row["id"], jid, r)
            st.session_state["rank_for"] = row["id"]
        if st.session_state.get("rank_for") == row["id"]:
            ms = db.list_matches(row["id"])
            if ms:
                st.plotly_chart(charts.job_scores_bar([f"{m['title']}" for m in ms], [m["overall"] for m in ms]), width="stretch", config={"displayModeBar": False})
                st.dataframe([{"Job": m["title"], "Company": m["company"], "Overall %": round(m["overall"], 1), "Required %": round(m["required_cov"], 1),
                               "Technical %": round(m["technical"], 1), "Keywords %": round(m["keyword"], 1)} for m in ms], hide_index=True, width="stretch")
        else:
            theme.empty_state("Not ranked yet", "Press Rank all jobs to compare this resume with every saved job.")
