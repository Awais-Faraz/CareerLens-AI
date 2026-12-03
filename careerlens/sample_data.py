"""Sample / demo data loader. Everything created here is flagged is_demo = 1."""
from __future__ import annotations

import json

from . import config, database as db
from .matching_engine import analyze_job, match_resume_to_job
from .resume_parser import parse_resume_text
from .roadmap import generate_roadmap


def sample_jobs() -> list[dict]:
    try:
        return json.loads(config.SAMPLE_JOBS_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def sample_profiles() -> list[dict]:
    try:
        return json.loads(config.SAMPLE_PROFILES_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def sample_resume_text(file_name: str) -> str:
    return (config.SAMPLE_RESUME_DIR / file_name).read_text(encoding="utf-8")


def demo_loaded() -> bool:
    return db.counts()["resumes"]["demo"] > 0 or db.counts()["jobs"]["demo"] > 0


def load_demo_data() -> dict:
    """Insert demo resumes, jobs, matches, roadmaps and tracker entries (once)."""
    if demo_loaded():
        return {"loaded": False, "reason": "Demo data is already loaded."}
    summary = {"loaded": True, "resumes": 0, "jobs": 0, "matches": 0, "roadmaps": 0, "opportunities": 0}
    job_ids: dict[str, int] = {}
    job_profiles = {}
    for j in sample_jobs():
        jp = analyze_job(j["title"], j["description"], j["company"], j["required_skills"], j["optional_skills"],
                         j.get("experience_req", ""), j.get("education_req", ""))
        job_ids[j["title"]] = db.save_job(jp, is_demo=True)
        job_profiles[j["title"]] = jp
        summary["jobs"] += 1
    # Saved in reverse so the first sample (the AI student) is the newest, i.e. the default active resume.
    profiles = list(reversed(sample_profiles()))
    first_resume = None
    for sp in profiles:
        text = sample_resume_text(sp["resume_file"])
        prof = parse_resume_text(text, filename=f"DEMO - {sp['resume_file']}")
        rid = db.save_resume(prof, is_demo=True)
        first_resume = rid  # last saved = AI student
        summary["resumes"] += 1
        rm = generate_roadmap(sp["target_career"], prof.skill_names, sp["level"], int(sp["weekly_hours"]), prof.raw_text)
        db.save_roadmap(rid, rm, is_demo=True)
        summary["roadmaps"] += 1
        for title, jid in job_ids.items():
            jp = job_profiles[title]
            # match every demo resume with the job of its own target career, plus the two closest titles
            if sp["target_career"].split()[0] in title or title.split()[0] in sp["target_career"]:
                db.save_match(rid, jid, match_resume_to_job(prof.raw_text, prof.skill_names, jp))
                summary["matches"] += 1
    # a few tracker entries with REAL match scores computed from the demo resume
    if first_resume:
        _, prof = db.get_resume(first_resume)
        for title, status in (("AI Engineer", "Interested"), ("Data Scientist", "Preparing"), ("Python Developer", "Applied")):
            jid = job_ids.get(title)
            if jid:
                r = match_resume_to_job(prof.raw_text, prof.skill_names, job_profiles[title])
                db.save_match(first_resume, jid, r)
                db.add_opportunity(title, job_profiles[title].company, job_profiles[title].description, r.overall, status,
                                   "2026-11-15" if status == "Applied" else None, "Demo entry", jid, is_demo=True)
                summary["opportunities"] += 1
    return summary
