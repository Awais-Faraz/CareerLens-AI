"""SQLite persistence layer.

* The database file and all tables are created automatically on first run.
* Every query uses parameters (?) so user text can never alter the SQL.
* Records created by the demo-data loader carry is_demo = 1 so they can be
  labelled in the UI and removed without touching real data.
"""
from __future__ import annotations

import datetime as dt
import json
import sqlite3
from contextlib import contextmanager

from . import config
from .matching_engine import JobProfile, MatchResult
from .resume_parser import ResumeProfile
from .roadmap import Roadmap

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS resumes (
    id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT NOT NULL, uploaded_at TEXT NOT NULL,
    raw_text TEXT NOT NULL, word_count INTEGER, page_count INTEGER,
    completeness REAL, quality REAL, profile_json TEXT NOT NULL, is_demo INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS extracted_skills (
    id INTEGER PRIMARY KEY AUTOINCREMENT, resume_id INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    skill TEXT NOT NULL, category TEXT, mentions INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, company TEXT, description TEXT NOT NULL,
    required_skills TEXT, optional_skills TEXT, experience_req TEXT, education_req TEXT,
    extracted_skills TEXT, keywords TEXT, created_at TEXT NOT NULL, is_demo INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS job_matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT, resume_id INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    job_id INTEGER NOT NULL REFERENCES jobs(id) ON DELETE CASCADE, overall REAL, technical REAL, keyword REAL,
    required_cov REAL, optional_cov REAL, tfidf REAL, result_json TEXT, created_at TEXT NOT NULL,
    UNIQUE(resume_id, job_id));
CREATE TABLE IF NOT EXISTS career_roadmaps (
    id INTEGER PRIMARY KEY AUTOINCREMENT, resume_id INTEGER REFERENCES resumes(id) ON DELETE SET NULL,
    career TEXT NOT NULL, level TEXT, weekly_hours INTEGER, roadmap_json TEXT NOT NULL,
    created_at TEXT NOT NULL, is_demo INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS roadmap_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT, roadmap_id INTEGER NOT NULL REFERENCES career_roadmaps(id) ON DELETE CASCADE,
    task_id TEXT NOT NULL, completed INTEGER NOT NULL DEFAULT 0, completed_at TEXT,
    UNIQUE(roadmap_id, task_id));
CREATE TABLE IF NOT EXISTS interview_questions (
    uid TEXT PRIMARY KEY, category TEXT, difficulty TEXT, skill TEXT, question TEXT NOT NULL,
    source TEXT, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS interview_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT, question_uid TEXT NOT NULL, category TEXT, difficulty TEXT, skill TEXT,
    question TEXT, answer TEXT, score REAL, label TEXT, covered TEXT, missing TEXT, answered_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS saved_opportunities (
    id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, company TEXT, description TEXT,
    match_score REAL, status TEXT NOT NULL DEFAULT 'Interested', date_applied TEXT, notes TEXT,
    job_id INTEGER REFERENCES jobs(id) ON DELETE SET NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
    is_demo INTEGER NOT NULL DEFAULT 0);
"""
TABLES = ["extracted_skills", "job_matches", "roadmap_progress", "career_roadmaps", "interview_progress",
          "interview_questions", "saved_opportunities", "jobs", "resumes", "settings"]


class ValidationError(ValueError):
    """Raised when user input is not valid; the message is safe to show in the UI."""


def _now() -> str:
    return dt.datetime.now().isoformat(timespec="seconds")


@contextmanager
def connect():
    path = config.get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path, timeout=15)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def init_db() -> None:
    with connect() as con:
        con.executescript(SCHEMA)


def _rows(rows) -> list[dict]:
    return [dict(r) for r in rows]


# --------------------------------------------------------------- settings
def get_settings() -> dict:
    with connect() as con:
        stored = {r["key"]: r["value"] for r in con.execute("SELECT key, value FROM settings")}
    merged = dict(config.DEFAULT_SETTINGS)
    merged.update({k: v for k, v in stored.items() if k in config.DEFAULT_SETTINGS})
    return merged


def get_setting(key: str, default: str = "") -> str:
    with connect() as con:
        row = con.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else default


def set_setting(key: str, value) -> None:
    with connect() as con:
        con.execute("INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                    (key, str(value)))


def save_settings(values: dict) -> None:
    try:
        hours = int(values.get("weekly_hours", 10))
    except (TypeError, ValueError):
        raise ValidationError("Weekly learning hours must be a whole number.")
    if not 1 <= hours <= 80:
        raise ValidationError("Weekly learning hours must be between 1 and 80.")
    if values.get("skill_level") not in config.LEVELS:
        raise ValidationError("Choose a valid skill level.")
    for k in config.DEFAULT_SETTINGS:
        if k in values:
            set_setting(k, str(values[k])[:80] if k == "user_name" else values[k])


# ---------------------------------------------------------------- resumes
def save_resume(profile: ResumeProfile, is_demo: bool = False) -> int:
    if not profile.raw_text.strip():
        raise ValidationError("Resume text is empty.")
    with connect() as con:
        cur = con.execute(
            "INSERT INTO resumes(filename, uploaded_at, raw_text, word_count, page_count, completeness, quality, profile_json, is_demo) "
            "VALUES(?,?,?,?,?,?,?,?,?)",
            (profile.filename[:200], _now(), profile.raw_text, profile.word_count, profile.page_count,
             profile.completeness, profile.quality, json.dumps(profile.to_dict(include_text=False)), int(is_demo)))
        rid = cur.lastrowid
        con.executemany("INSERT INTO extracted_skills(resume_id, skill, category, mentions) VALUES(?,?,?,?)",
                        [(rid, s, i["category"], i["mentions"]) for s, i in profile.skills.items()])
    return rid


def list_resumes() -> list[dict]:
    with connect() as con:
        return _rows(con.execute(
            "SELECT id, filename, uploaded_at, word_count, page_count, completeness, quality, is_demo FROM resumes ORDER BY id DESC"))


def get_resume(rid: int) -> tuple[dict, ResumeProfile] | None:
    with connect() as con:
        row = con.execute("SELECT * FROM resumes WHERE id = ?", (rid,)).fetchone()
    if not row:
        return None
    data = json.loads(row["profile_json"])
    data["raw_text"] = row["raw_text"]
    return dict(row), ResumeProfile.from_dict(data)


def delete_resume(rid: int) -> None:
    with connect() as con:
        con.execute("DELETE FROM resumes WHERE id = ?", (rid,))


# ------------------------------------------------------------------- jobs
def save_job(job: JobProfile, is_demo: bool = False) -> int:
    if not job.title.strip():
        raise ValidationError("Job title is required.")
    if len(job.description.strip()) < 30:
        raise ValidationError("Please paste a job description (at least 30 characters).")
    with connect() as con:
        cur = con.execute(
            "INSERT INTO jobs(title, company, description, required_skills, optional_skills, experience_req, education_req, "
            "extracted_skills, keywords, created_at, is_demo) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (job.title[:200], job.company[:200], job.description, json.dumps(job.required_skills),
             json.dumps(job.optional_skills), job.experience_req[:100], job.education_req[:150],
             json.dumps(job.extracted_skills), json.dumps(job.keywords), _now(), int(is_demo)))
        return cur.lastrowid


def _job_row(row) -> dict:
    d = dict(row)
    for k in ("required_skills", "optional_skills", "extracted_skills", "keywords"):
        d[k] = json.loads(d[k]) if d.get(k) else []
    return d


def list_jobs() -> list[dict]:
    with connect() as con:
        return [_job_row(r) for r in con.execute("SELECT * FROM jobs ORDER BY id DESC")]


def get_job(jid: int) -> dict | None:
    with connect() as con:
        row = con.execute("SELECT * FROM jobs WHERE id = ?", (jid,)).fetchone()
    return _job_row(row) if row else None


def delete_job(jid: int) -> None:
    with connect() as con:
        con.execute("DELETE FROM jobs WHERE id = ?", (jid,))


# ---------------------------------------------------------------- matches
def save_match(resume_id: int, job_id: int, r: MatchResult) -> None:
    with connect() as con:
        con.execute(
            "INSERT INTO job_matches(resume_id, job_id, overall, technical, keyword, required_cov, optional_cov, tfidf, result_json, created_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?) ON CONFLICT(resume_id, job_id) DO UPDATE SET overall=excluded.overall, "
            "technical=excluded.technical, keyword=excluded.keyword, required_cov=excluded.required_cov, "
            "optional_cov=excluded.optional_cov, tfidf=excluded.tfidf, result_json=excluded.result_json, created_at=excluded.created_at",
            (resume_id, job_id, r.overall, r.technical, r.keyword, r.required_coverage, r.optional_coverage,
             r.tfidf_score, json.dumps(r.to_dict()), _now()))


def get_match(resume_id: int, job_id: int) -> MatchResult | None:
    with connect() as con:
        row = con.execute("SELECT result_json FROM job_matches WHERE resume_id=? AND job_id=?", (resume_id, job_id)).fetchone()
    return MatchResult.from_dict(json.loads(row["result_json"])) if row else None


def list_matches(resume_id: int | None = None) -> list[dict]:
    sql = ("SELECT m.id, m.resume_id, m.job_id, m.overall, m.technical, m.keyword, m.required_cov, m.created_at, "
           "j.title, j.company FROM job_matches m JOIN jobs j ON j.id = m.job_id")
    args: tuple = ()
    if resume_id is not None:
        sql += " WHERE m.resume_id = ?"
        args = (resume_id,)
    with connect() as con:
        return _rows(con.execute(sql + " ORDER BY m.overall DESC, m.id", args))


# --------------------------------------------------------------- roadmaps
def save_roadmap(resume_id: int | None, roadmap: Roadmap, is_demo: bool = False) -> int:
    with connect() as con:
        cur = con.execute(
            "INSERT INTO career_roadmaps(resume_id, career, level, weekly_hours, roadmap_json, created_at, is_demo) VALUES(?,?,?,?,?,?,?)",
            (resume_id, roadmap.career, roadmap.level, roadmap.weekly_hours, json.dumps(roadmap.to_dict()), _now(), int(is_demo)))
        return cur.lastrowid


def list_roadmaps() -> list[dict]:
    with connect() as con:
        return _rows(con.execute("SELECT id, resume_id, career, level, weekly_hours, created_at, is_demo FROM career_roadmaps ORDER BY id DESC"))


def get_roadmap(rid: int) -> Roadmap | None:
    with connect() as con:
        row = con.execute("SELECT roadmap_json FROM career_roadmaps WHERE id = ?", (rid,)).fetchone()
    return Roadmap.from_dict(json.loads(row["roadmap_json"])) if row else None


def delete_roadmap(rid: int) -> None:
    with connect() as con:
        con.execute("DELETE FROM career_roadmaps WHERE id = ?", (rid,))


def set_task_done(roadmap_id: int, task_id: str, done: bool) -> None:
    with connect() as con:
        con.execute(
            "INSERT INTO roadmap_progress(roadmap_id, task_id, completed, completed_at) VALUES(?,?,?,?) "
            "ON CONFLICT(roadmap_id, task_id) DO UPDATE SET completed=excluded.completed, completed_at=excluded.completed_at",
            (roadmap_id, task_id, int(done), _now() if done else None))


def done_tasks(roadmap_id: int) -> set[str]:
    with connect() as con:
        return {r["task_id"] for r in con.execute(
            "SELECT task_id FROM roadmap_progress WHERE roadmap_id=? AND completed=1", (roadmap_id,))}


def roadmap_completion(roadmap_id: int) -> tuple[int, int]:
    rm = get_roadmap(roadmap_id)
    if not rm:
        return 0, 0
    ids = set(rm.all_task_ids())
    return len(ids & done_tasks(roadmap_id)), len(ids)


# -------------------------------------------------------------- interview
def upsert_questions(questions: list[dict]) -> None:
    with connect() as con:
        con.executemany(
            "INSERT OR IGNORE INTO interview_questions(uid, category, difficulty, skill, question, source, created_at) VALUES(?,?,?,?,?,?,?)",
            [(q["id"], q["category"], q["difficulty"], q["skill"], q["question"], q.get("source", ""), _now()) for q in questions])


def save_attempt(q: dict, answer: str, ev) -> None:
    with connect() as con:
        con.execute(
            "INSERT INTO interview_progress(question_uid, category, difficulty, skill, question, answer, score, label, covered, missing, answered_at) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (q["id"], q["category"], q["difficulty"], q["skill"], q["question"], answer, ev.score, ev.label,
             json.dumps(ev.covered), json.dumps(ev.missing), _now()))


def list_attempts() -> list[dict]:
    with connect() as con:
        return _rows(con.execute("SELECT * FROM interview_progress ORDER BY id"))


def latest_scores() -> list[dict]:
    """Latest attempt per question."""
    with connect() as con:
        return _rows(con.execute(
            "SELECT p.* FROM interview_progress p JOIN (SELECT question_uid, MAX(id) mid FROM interview_progress GROUP BY question_uid) l "
            "ON p.id = l.mid ORDER BY p.id"))


# ------------------------------------------------------------ opportunities
def _validate_opportunity(title: str, status: str, date_applied: str | None, match_score) -> None:
    if not title or not title.strip():
        raise ValidationError("Job title is required.")
    if status not in config.APPLICATION_STATUSES:
        raise ValidationError("Choose a valid application status.")
    if date_applied:
        try:
            dt.date.fromisoformat(str(date_applied))
        except ValueError:
            raise ValidationError("Date applied must look like YYYY-MM-DD.")
    if match_score is not None and not 0 <= float(match_score) <= 100:
        raise ValidationError("Match score must be between 0 and 100.")


def add_opportunity(title: str, company: str = "", description: str = "", match_score=None, status: str = "Interested",
                    date_applied: str | None = None, notes: str = "", job_id: int | None = None, is_demo: bool = False) -> int:
    _validate_opportunity(title, status, date_applied, match_score)
    now = _now()
    with connect() as con:
        cur = con.execute(
            "INSERT INTO saved_opportunities(title, company, description, match_score, status, date_applied, notes, job_id, created_at, updated_at, is_demo) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?)",
            (title.strip()[:200], company.strip()[:200], description, match_score, status, date_applied or None, notes[:2000], job_id, now, now, int(is_demo)))
        return cur.lastrowid


def update_opportunity(oid: int, **fields) -> None:
    allowed = {"title", "company", "description", "match_score", "status", "date_applied", "notes"}
    fields = {k: v for k, v in fields.items() if k in allowed}
    if not fields:
        return
    cur = list_opportunities()
    existing = next((o for o in cur if o["id"] == oid), None)
    if not existing:
        raise ValidationError("That opportunity no longer exists.")
    merged = {**existing, **fields}
    _validate_opportunity(merged["title"], merged["status"], merged.get("date_applied"), merged.get("match_score"))
    sets = ", ".join(f"{k} = ?" for k in fields) + ", updated_at = ?"
    with connect() as con:
        con.execute(f"UPDATE saved_opportunities SET {sets} WHERE id = ?", (*fields.values(), _now(), oid))


def delete_opportunity(oid: int) -> None:
    with connect() as con:
        con.execute("DELETE FROM saved_opportunities WHERE id = ?", (oid,))


def list_opportunities() -> list[dict]:
    with connect() as con:
        return _rows(con.execute("SELECT * FROM saved_opportunities ORDER BY id DESC"))


# ------------------------------------------------------ dashboard helpers
def counts() -> dict:
    out = {}
    with connect() as con:
        for t in ("resumes", "jobs", "career_roadmaps", "saved_opportunities"):
            row = con.execute(f"SELECT COUNT(*) n, COALESCE(SUM(is_demo),0) d FROM {t}").fetchone()
            out[t] = {"total": row["n"], "demo": row["d"]}
        out["matches"] = con.execute("SELECT COUNT(*) FROM job_matches").fetchone()[0]
        out["attempts"] = con.execute("SELECT COUNT(*) FROM interview_progress").fetchone()[0]
        out["distinct_skills"] = con.execute("SELECT COUNT(DISTINCT skill) FROM extracted_skills").fetchone()[0]
        avg = con.execute("SELECT AVG(overall) FROM job_matches").fetchone()[0]
        out["avg_match"] = round(avg, 1) if avg is not None else None
    return out


def recent_activity(limit: int = 8) -> list[dict]:
    sql = """
    SELECT 'Resume analysed' kind, filename detail, uploaded_at ts, is_demo FROM resumes
    UNION ALL SELECT 'Job analysed', title || COALESCE(' at ' || NULLIF(company,''), ''), created_at, is_demo FROM jobs
    UNION ALL SELECT 'Job match', j.title || ' - ' || CAST(ROUND(m.overall) AS INT) || '%', m.created_at, 0
        FROM job_matches m JOIN jobs j ON j.id = m.job_id
    UNION ALL SELECT 'Roadmap created', career || ' (' || level || ')', created_at, is_demo FROM career_roadmaps
    UNION ALL SELECT 'Tracker: ' || status, title || COALESCE(' at ' || NULLIF(company,''), ''), updated_at, is_demo FROM saved_opportunities
    UNION ALL SELECT 'Interview answer', category || ' - ' || CAST(ROUND(score) AS INT) || '%', answered_at, 0 FROM interview_progress
    ORDER BY ts DESC LIMIT ?"""
    with connect() as con:
        return _rows(con.execute(sql, (limit,)))


# --------------------------------------------------------------- management
def delete_demo_data() -> int:
    removed = 0
    with connect() as con:
        for t in ("saved_opportunities", "career_roadmaps", "jobs", "resumes"):
            removed += con.execute(f"DELETE FROM {t} WHERE is_demo = 1").rowcount
    return removed


def reset_database() -> None:
    with connect() as con:
        for t in TABLES:
            con.execute(f"DROP TABLE IF EXISTS {t}")
    init_db()


def export_all_json() -> str:
    dump = {}
    with connect() as con:
        for t in TABLES:
            if t == "settings":
                continue
            dump[t] = _rows(con.execute(f"SELECT * FROM {t}"))
    return json.dumps(dump, indent=2, default=str)
