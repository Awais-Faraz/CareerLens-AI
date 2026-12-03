"""Unit tests for the non-UI logic."""
import json

import pytest

from careerlens import config, database as db, sample_data
from careerlens.ats_checker import evaluate_resume
from careerlens.careers import CAREERS
from careerlens.interview import build_session, evaluate_answer, readiness_from_attempts
from careerlens.interview_data import QUESTION_BANK
from careerlens.matching_engine import analyze_job, match_resume_to_job, rank_jobs
from careerlens.projects import PROJECTS, recommend_projects
from careerlens.reports import build_report_data, report_csv, report_pdf
from careerlens.resume_parser import ResumeReadError, parse_resume_pdf, parse_resume_text
from careerlens.roadmap import generate_roadmap
from careerlens.skill_extractor import extract_skills, parse_skill_list, split_job_requirements
from careerlens.skill_gap import analyze_gap, order_for_learning, target_skills_for
from careerlens.skills_data import PREREQUISITES, SKILLS

AI_TXT = (config.SAMPLE_RESUME_DIR / "demo_ai_student.txt").read_text(encoding="utf-8")
DA_TXT = (config.SAMPLE_RESUME_DIR / "demo_data_analyst.txt").read_text(encoding="utf-8")


def job(title):
    j = next(x for x in sample_data.sample_jobs() if x["title"] == title)
    return analyze_job(j["title"], j["description"], j["company"], j["required_skills"], j["optional_skills"])


# ---------------------------------------------------------------- taxonomy
def test_taxonomy_references_are_valid():
    for name, c in CAREERS.items():
        for s in list(c["core"]) + sum(c["phases"].values(), []):
            assert s in SKILLS, f"{name}: unknown skill {s}"
    for s, pre in PREREQUISITES.items():
        assert s in SKILLS and all(p in SKILLS for p in pre)
    for p in PROJECTS:
        assert all(s in SKILLS for s in p["skills"]), p["title"]
    for q in QUESTION_BANK:
        assert q["skill"] in SKILLS or q["skill"] == "Communication", q["question"]
    for j in sample_data.sample_jobs():
        assert all(s in SKILLS for s in j["required_skills"] + j["optional_skills"]), j["title"]


def test_prerequisite_graph_has_no_cycles():
    def visit(s, seen):
        assert s not in seen, f"cycle at {s}"
        for p in PREREQUISITES.get(s, []):
            visit(p, seen | {s})
    for s in PREREQUISITES:
        visit(s, set())


# --------------------------------------------------------------- extraction
def test_skill_word_boundaries_and_case():
    found = extract_skills("Used MySQL and NoSQL. Knows C++, C#, Node.js, React and scikit-learn. We react quickly. AI and ML.")
    assert "MySQL" in found and "NoSQL" in found
    assert "SQL" not in found, "SQL must not match inside MySQL/NoSQL"
    assert {"C++", "C#", "Node.js", "React", "Scikit-learn", "Artificial Intelligence", "Machine Learning"} <= set(found)
    assert extract_skills("they react to events and go home") == {}


def test_pdf_line_wrap_and_hyphen_variants():
    assert "Machine Learning" in extract_skills("machine\nlearning")
    assert "Scikit-learn" in extract_skills("scikit learn and sklearn")


def test_job_requirement_split():
    req, opt = split_job_requirements("Requirements\nPython and SQL\nPreferred\nDocker\nSpark experience is a plus")
    assert req == ["Python", "SQL"] and set(opt) == {"Docker", "Apache Spark"}


def test_parse_skill_list():
    assert parse_skill_list("sklearn, python; Figma\n") == ["Scikit-learn", "Python", "Figma"]


# ------------------------------------------------------------------ parsing
def test_resume_sections_and_scores():
    p = parse_resume_text(AI_TXT, "ai")
    assert p.contact["email"] and p.contact["phone"] and p.contact["linkedin"] and p.contact["github"]
    assert p.highest_degree == "Bachelor's" and p.gpa.startswith("3.62")
    assert len(p.projects) == 2 and len(p.certifications) >= 2
    assert 0 <= p.completeness <= 100 and 0 <= p.quality <= 100
    assert abs(sum(p.completeness_breakdown.values()) - p.completeness) < 0.2
    assert "experience" in p.missing_sections


def test_unusual_text_does_not_crash():
    for text in ["x" * 500, "\n\n\n" + "!@#$%^&*() " * 50, "日本語のテキスト " * 40, "a@b.c " * 30, " ".join(["Python"] * 300)]:
        p = parse_resume_text(text, "weird")
        assert 0 <= p.completeness <= 100 and 0 <= p.quality <= 100


def test_sample_pdfs_match_text_versions():
    for f in config.SAMPLE_RESUME_DIR.glob("*.pdf"):
        d = parse_resume_pdf(f.read_bytes(), f.name)
        t = parse_resume_text(f.with_suffix(".txt").read_text(encoding="utf-8"), "t")
        assert set(d.skills) == set(t.skills) and d.projects == t.projects


@pytest.mark.parametrize("data,msg", [(b"", "empty"), (b"hello", "not a valid PDF"), (b"%PDF-1.4 junk", "corrupted")])
def test_bad_pdfs_raise_friendly_errors(data, msg):
    with pytest.raises(ResumeReadError, match=msg):
        parse_resume_pdf(data)


def test_blank_and_encrypted_pdfs():
    import pymupdf
    blank = pymupdf.open(); blank.new_page()
    with pytest.raises(ResumeReadError, match="No readable text"):
        parse_resume_pdf(blank.tobytes())
    enc = pymupdf.open(); enc.new_page().insert_text((72, 72), "hello " * 40)
    with pytest.raises(ResumeReadError, match="password"):
        parse_resume_pdf(enc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, user_pw="a", owner_pw="b"))


# ----------------------------------------------------------------- matching
def test_match_is_deterministic_and_bounded():
    p = parse_resume_text(DA_TXT, "da"); j = job("Data Analyst")
    a = match_resume_to_job(p.raw_text, p.skill_names, j); b = match_resume_to_job(p.raw_text, p.skill_names, j)
    assert a.to_dict() == b.to_dict()
    assert 0 <= a.overall <= 100
    assert abs(sum(x["points"] for x in a.breakdown) - a.overall) < 0.3


def test_weights_sum_to_one():
    assert abs(sum(config.MATCH_WEIGHTS.values()) - 1) < 1e-9
    assert abs(sum(config.READINESS_WEIGHTS.values()) - 1) < 1e-9


def test_match_ranks_relevant_job_first():
    p = parse_resume_text(DA_TXT, "da")
    jobs = [(i, job(t)) for i, t in enumerate(["Data Analyst", "Web Developer", "Cybersecurity Analyst", "Backend Developer"])]
    ranked = rank_jobs(p.raw_text, p.skill_names, jobs)
    assert ranked[0][1].title == "Data Analyst"
    assert ranked[0][2].overall > ranked[-1][2].overall + 20


def test_missing_skills_reported():
    p = parse_resume_text(AI_TXT, "ai")
    r = match_resume_to_job(p.raw_text, p.skill_names, job("AI Engineer"))
    assert "PyTorch" in r.missing_required and "Python" in r.matching_skills
    assert r.strengths and r.weaknesses and r.explanation


def test_job_without_optional_skills_reweights():
    j = analyze_job("Dev", "Requirements\nPython and SQL experience needed for this backend role.", "", [], [])
    p = parse_resume_text(AI_TXT, "ai")
    r = match_resume_to_job(p.raw_text, p.skill_names, j)
    assert sum(b["weight"] for b in r.breakdown) == pytest.approx(100, abs=0.5)


def test_empty_job_text_is_safe():
    r = match_resume_to_job(AI_TXT, {"Python"}, analyze_job("X", "", ""))
    assert 0 <= r.overall <= 100


# ---------------------------------------------------------------- skill gap
def test_gap_extremes_and_priorities():
    target = target_skills_for("Data Analyst")
    none = analyze_gap(set(), target)
    allskills = analyze_gap(set(target), target, completeness=100, projects_count=3, certs_count=2)
    assert none.coverage == 0 and not none.have
    assert allskills.coverage == 100 and allskills.readiness == 100 and not allskills.missing
    assert {g.priority for g in none.missing} == {"High", "Medium", "Low"}


def test_learning_order_respects_prerequisites():
    order = order_for_learning({"Pandas": 5, "Python": 2, "Machine Learning": 5, "Statistics": 3, "NumPy": 4})
    assert order.index("Python") < order.index("Pandas") < order.index("Machine Learning")
    gap = analyze_gap(set(), target_skills_for("AI Engineer"))
    names = [g.skill for g in gap.missing]
    for g in gap.missing:
        for pre in PREREQUISITES.get(g.skill, []):
            if pre in names:
                assert names.index(pre) < names.index(g.skill), f"{pre} must precede {g.skill}"


def test_study_time_scales_with_hours_and_level():
    t = target_skills_for("AI Engineer")
    a = analyze_gap(set(), t, weekly_hours=5); b = analyze_gap(set(), t, weekly_hours=20)
    assert a.total_weeks == pytest.approx(b.total_weeks * 4, rel=0.05)
    assert analyze_gap(set(), t, level="Advanced").total_hours < analyze_gap(set(), t, level="Beginner").total_hours


# ------------------------------------------------------------------ roadmap
def test_roadmap_structure_and_personalisation():
    rm = generate_roadmap("AI Engineer", set(), "Beginner", 10)
    assert [p["index"] for p in rm.phases] == [1, 2, 3, 4, 5, 6]
    ids = rm.all_task_ids()
    assert len(ids) == len(set(ids)) > 20
    assert rm.phases[3]["project"]["title"]
    skilled = generate_roadmap("AI Engineer", set(CAREERS["AI Engineer"]["core"]), "Beginner", 10)
    assert skilled.total_hours < rm.total_hours
    assert generate_roadmap("AI Engineer", set(), "Beginner", 20).total_weeks < rm.total_weeks


@pytest.mark.parametrize("career", list(CAREERS))
def test_every_career_roadmap_builds(career):
    rm = generate_roadmap(career, set(), "Intermediate", 8)
    assert rm.total_hours > 0 and all(p["tasks"] for p in rm.phases)


# --------------------------------------------------------------------- ATS
def test_ats_report():
    p = parse_resume_text(AI_TXT, "ai")
    rep = evaluate_resume(p, ["Python", "PyTorch", "Pandas"], "test")
    assert 0 <= rep.score <= 100 and "not an official" in rep.disclaimer
    assert rep.keyword_matched == ["Python", "Pandas"] and rep.keyword_missing == ["PyTorch"]
    weak = evaluate_resume(parse_resume_text("Just some words about me " * 12, "w"), None)
    assert weak.score < rep.score


# ---------------------------------------------------------------- interview
def _q(text):
    return next(q for q in QUESTION_BANK if text in q["question"])


def test_answer_evaluation_ordering():
    q = _q("supervised and unsupervised")
    good = evaluate_answer(q, "Supervised learning trains on labeled data with a target, while unsupervised learning finds clusters and patterns without labels, for example k-means clustering.")
    weak = evaluate_answer(q, "It is a type of machine learning used with data and models in many places.")
    short = evaluate_answer(q, "idk")
    assert good.score > weak.score > short.score and short.label == "Too short"
    assert good.score >= 75


def test_keyword_stuffing_is_capped():
    q = _q("supervised and unsupervised")
    e = evaluate_answer(q, "labeled target unlabeled clusters k-means classification regression pattern structure label")
    assert e.score <= 60 and any("keyword" in f for f in e.feedback)


def test_session_is_deterministic_and_filtered():
    a = build_session("AI Engineer", {"Python"}, ["PyTorch"], "Beginner", None, 8)
    b = build_session("AI Engineer", {"Python"}, ["PyTorch"], "Beginner", None, 8)
    assert [q["id"] for q in a] == [q["id"] for q in b] and len(a) == 8
    assert all(q["difficulty"] == "Beginner" for q in a if q["source"] == "bank")
    sec = build_session("Cybersecurity Analyst", set(), [], "Mixed", ["Security"], 5)
    assert sec and all(q["category"] == "Security" for q in sec)


def test_session_uses_resume_and_gaps():
    p = parse_resume_text(AI_TXT, "ai")
    qs = build_session("AI Engineer", p.skill_names, ["PyTorch", "Docker"], "Mixed", None, 10, p)
    sources = {q["source"] for q in qs}
    assert "resume project" in sources and "skill gap" in sources


def test_readiness_needs_enough_data():
    assert readiness_from_attempts([80, 90])[0] is None
    assert readiness_from_attempts([80] * 5)[0] == 80


# ---------------------------------------------------------------- projects
def test_project_recommendations_are_logical_and_stable():
    r1 = recommend_projects("Cybersecurity Analyst", {"Python"}, {"Networking"}, "Beginner")
    r2 = recommend_projects("Cybersecurity Analyst", {"Python"}, {"Networking"}, "Beginner")
    assert r1 == r2
    assert all("Cybersecurity Analyst" in p["careers"] for p in r1["Beginner"])
    assert r1["Beginner"][0]["score"] >= r1["Beginner"][-1]["score"]


# ----------------------------------------------------------------- database
def test_db_roundtrip_and_cascade():
    p = parse_resume_text(AI_TXT, "ai.txt")
    rid = db.save_resume(p)
    row, back = db.get_resume(rid)
    assert back.skills == p.skills and back.raw_text == p.raw_text
    jid = db.save_job(job("AI Engineer"))
    m = match_resume_to_job(p.raw_text, p.skill_names, job("AI Engineer"))
    db.save_match(rid, jid, m); db.save_match(rid, jid, m)
    assert len(db.list_matches(rid)) == 1 and db.get_match(rid, jid).overall == m.overall
    db.delete_resume(rid)
    assert db.list_matches() == []


def test_progress_persists_across_connections():
    rm = generate_roadmap("Data Analyst", set())
    rid = db.save_roadmap(None, rm)
    tid = rm.all_task_ids()[0]
    db.set_task_done(rid, tid, True)
    assert tid in db.done_tasks(rid)
    done, total = db.roadmap_completion(rid)
    assert done == 1 and total == len(rm.all_task_ids())
    db.set_task_done(rid, tid, False)
    assert db.roadmap_completion(rid)[0] == 0


def test_validation_errors():
    with pytest.raises(db.ValidationError):
        db.add_opportunity("", "c")
    with pytest.raises(db.ValidationError):
        db.add_opportunity("Job", "c", status="Hired")
    with pytest.raises(db.ValidationError):
        db.add_opportunity("Job", "c", date_applied="31/12/2026")
    with pytest.raises(db.ValidationError):
        db.add_opportunity("Job", "c", match_score=140)
    with pytest.raises(db.ValidationError):
        db.save_job(analyze_job("", "x" * 50))
    with pytest.raises(db.ValidationError):
        db.save_settings({"weekly_hours": "abc", "skill_level": "Beginner"})
    with pytest.raises(db.ValidationError):
        db.save_settings({"weekly_hours": 500, "skill_level": "Beginner"})


def test_sql_injection_text_is_stored_literally():
    evil = "x'); DROP TABLE saved_opportunities;--"
    oid = db.add_opportunity(evil, evil, notes=evil)
    assert db.list_opportunities()[0]["title"] == evil
    db.update_opportunity(oid, status="Applied", date_applied="2026-11-01")
    assert db.list_opportunities()[0]["status"] == "Applied"


def test_demo_data_lifecycle():
    res = sample_data.load_demo_data()
    assert res["loaded"] and db.counts()["resumes"]["demo"] == 4
    assert not sample_data.load_demo_data()["loaded"]
    p = parse_resume_text(AI_TXT, "mine"); db.save_resume(p)
    db.delete_demo_data()
    c = db.counts()
    assert c["resumes"] == {"total": 1, "demo": 0} and c["jobs"]["total"] == 0 and c["saved_opportunities"]["total"] == 0


def test_reset_database():
    db.save_resume(parse_resume_text(AI_TXT, "x")); db.set_setting("user_name", "Zed")
    db.reset_database()
    assert db.counts()["resumes"]["total"] == 0 and db.get_settings()["user_name"] == ""


def test_export_json_is_valid():
    sample_data.load_demo_data()
    data = json.loads(db.export_all_json())
    assert len(data["resumes"]) == 4


# ------------------------------------------------------------------ reports
def test_reports_pdf_and_csv():
    p = parse_resume_text(AI_TXT.replace("Ayesha", "Ayeşha Ünï 日本"), "ai")
    gap = analyze_gap(p.skill_names, target_skills_for("AI Engineer"), p.raw_text, 10, "Beginner", "AI Engineer", len(p.projects), 2, p.completeness)
    m = match_resume_to_job(p.raw_text, p.skill_names, job("AI Engineer"))
    data = build_report_data(p, "AI Engineer", gap, m, "AI Engineer", generate_roadmap("AI Engineer", p.skill_names), evaluate_resume(p), True)
    pdf, csv_bytes = report_pdf(data), report_csv(data)
    assert pdf.startswith(b"%PDF") and len(pdf) > 3000
    text = csv_bytes.decode("utf-8-sig")
    assert "SKILL GAPS" in text and "JOB MATCH" in text and "ROADMAP" in text and "DEMO" in text
    import pymupdf
    assert "Career Report" in pymupdf.open(stream=pdf, filetype="pdf")[0].get_text()
