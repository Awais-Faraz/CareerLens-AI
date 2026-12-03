"""Central configuration for CareerLens AI.

Every tunable number (score weights, thresholds, limits) lives here so the
scoring system stays transparent and easy to explain in a report or viva.
"""
from __future__ import annotations

import os
from pathlib import Path

APP_NAME = "CareerLens AI"
APP_TAGLINE = "Career intelligence and skill gap analyzer"
VERSION = "1.0.0"

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SAMPLE_RESUME_DIR = DATA_DIR / "sample_resumes"
SAMPLE_JOBS_FILE = DATA_DIR / "sample_jobs.json"
SAMPLE_PROFILES_FILE = DATA_DIR / "sample_profiles.json"


def get_db_path() -> Path:
    """Database location. Can be overridden with the CAREERLENS_DB env variable
    (the automated tests use this to work on a throw-away database)."""
    override = os.environ.get("CAREERLENS_DB")
    return Path(override) if override else DATA_DIR / "careerlens.db"


# ---------------------------------------------------------------- uploads
MAX_UPLOAD_MB = 10
MAX_PDF_PAGES = 15
MIN_RESUME_CHARS = 80

# ------------------------------------------------------------ user options
LEVELS = ["Beginner", "Intermediate", "Advanced"]
DEFAULT_SETTINGS = {
    "user_name": "",
    "preferred_career": "AI Engineer",
    "weekly_hours": "10",
    "skill_level": "Beginner",
}

# ------------------------------------------------------- job match scoring
# Overall match = weighted sum of five components (each 0-100).
MATCH_WEIGHTS = {
    "required": 0.35,   # coverage of the skills the employer requires
    "optional": 0.10,   # coverage of "nice to have" skills
    "technical": 0.15,  # coverage of ALL technical skills found in the job text
    "tfidf": 0.20,      # TF-IDF cosine similarity of resume text vs job text
    "keyword": 0.20,    # coverage of the job's most important keywords
}
# Raw cosine similarity between a resume and a job post is rarely above ~0.45
# even for a very good fit, so we rescale: score = min(cosine / 0.45, 1).
TFIDF_FULL_SCORE_COSINE = 0.45
JOB_KEYWORD_COUNT = 25
MATCH_LABELS = [(75, "Strong match"), (60, "Good match"), (40, "Partial match"), (0, "Low match")]

# ------------------------------------------------------ career readiness
READINESS_WEIGHTS = {
    "skills": 0.70,         # importance-weighted coverage of the career's skills
    "projects": 0.15,       # evidence: number of projects on the resume (cap 3)
    "completeness": 0.10,   # resume completeness score
    "certifications": 0.05, # evidence: certifications / courses (cap 2)
}

# Learning speed multiplier per level (advanced learners need less time)
LEVEL_TIME_FACTOR = {"Beginner": 1.0, "Intermediate": 0.8, "Advanced": 0.65}

# ------------------------------------------------------------- job tracker
APPLICATION_STATUSES = ["Interested", "Preparing", "Applied", "Interview", "Rejected", "Offer"]

# --------------------------------------------------------------- interview
DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"]
ANSWER_WORDS_EXPECTED = {"Beginner": 25, "Intermediate": 40, "Advanced": 60}

ATS_DISCLAIMER = (
    "This is an ATS-style educational analyzer. It is not an official applicant "
    "tracking system and cannot guarantee that your resume will pass any "
    "company's recruitment software."
)
