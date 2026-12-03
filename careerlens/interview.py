"""Interview preparation engine.

Question selection is rule-based (relevance to your target career, skills,
missing skills and job). Answer feedback is HONEST rule-based keyword analysis:
no language model is used, so feedback shows which key points your answer
mentions and which it seems to miss. It cannot judge correctness in depth.

Answer score (0-100) = 80% key-point coverage + 20% answer depth (word count
compared with an expected length for the difficulty).
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass, field

from . import config
from .careers import get_career
from .interview_data import QUESTION_BANK
from .nlp_utils import STOPWORDS, tokenize
from .resume_parser import ResumeProfile

DIFF_ORDER = {d: i for i, d in enumerate(config.DIFFICULTIES)}
# Phrases that suggest a learning plan (for questions about skills the user lacks).
LEARNING_POINTS = [
    dict(label="Honest about current level", keywords=["not yet", "haven't", "have not", "basic", "beginner", "limited", "currently learning", "familiar with the basics"]),
    dict(label="Concrete learning plan", keywords=["course", "tutorial", "documentation", "practice", "build", "project", "plan", "schedule", "weeks"]),
    dict(label="Related skills you can transfer", keywords=["similar", "related", "transfer", "already", "experience with", "background", "foundation"]),
    dict(label="Evidence you learn quickly", keywords=["quickly", "learned", "picked up", "self-taught", "fast learner", "previously"]),
]
PROJECT_POINTS = [
    dict(label="Problem and goal", keywords=["problem", "goal", "aim", "objective", "purpose", "needed", "wanted"]),
    dict(label="Tools and technologies used", keywords=["python", "used", "using", "library", "framework", "tool", "technology", "sql", "react", "pandas"]),
    dict(label="Your own contribution", keywords=["i built", "i implemented", "i designed", "i wrote", "my role", "i was responsible", "i created", "i developed", "i did"]),
    dict(label="Challenge and how you solved it", keywords=["challenge", "problem was", "difficult", "bug", "solved", "fixed", "overcame", "issue"]),
    dict(label="Result or what you learned", keywords=["result", "accuracy", "learned", "outcome", "improved", "%", "achieved", "next time", "lesson"]),
]


@dataclass
class Evaluation:
    score: float = 0.0
    label: str = ""
    covered: list = field(default_factory=list)
    missing: list = field(default_factory=list)
    words: int = 0
    feedback: list = field(default_factory=list)
    method: str = "Rule-based keyword analysis (no AI model)"

    def to_dict(self) -> dict:
        return asdict(self)


def _kw_found(keyword: str, text: str) -> bool:
    kw = keyword.lower().strip()
    if not kw:
        return False
    pattern = kw if "[" in kw else re.escape(kw)
    if len(kw) <= 3 and re.fullmatch(r"[a-z0-9]+", kw):
        pattern += r"(?![a-z0-9])"
    return re.search(r"(?<![a-z0-9])" + pattern, text) is not None


def evaluate_answer(question: dict, answer: str) -> Evaluation:
    """Score an answer against the question's key points."""
    answer = (answer or "").strip()
    text = answer.lower()
    words = len(answer.split())
    ev = Evaluation(words=words)
    points = question.get("points", [])
    if words < 5:
        ev.score = 0.0
        ev.label = "Too short"
        ev.missing = [p["label"] for p in points]
        ev.feedback = ["Write at least a couple of sentences. A strong answer explains the idea in your own words."]
        return ev
    for p in points:
        (ev.covered if any(_kw_found(k, text) for k in p["keywords"]) else ev.missing).append(p["label"])
    coverage = len(ev.covered) / len(points) if points else 0.0
    expected = config.ANSWER_WORDS_EXPECTED.get(question.get("difficulty", "Beginner"), 30)
    depth = min(words / expected, 1.0)
    score = 100 * (0.8 * coverage + 0.2 * depth)

    stop_hits = sum(1 for t in tokenize(answer) if t in STOPWORDS)
    if words >= 6 and stop_hits / words < 0.12:
        score = min(score, 60.0)
        ev.feedback.append("Your answer reads like a list of keywords. Explain the ideas in full sentences; keywords alone do not show understanding.")
    ev.score = round(score, 1)
    ev.label = "Strong" if ev.score >= 75 else "Partial" if ev.score >= 50 else "Needs work"
    if ev.covered:
        ev.feedback.append("Covered: " + "; ".join(ev.covered) + ".")
    if ev.missing:
        ev.feedback.append("Consider adding: " + "; ".join(ev.missing) + ".")
    if depth < 1.0:
        ev.feedback.append(f"Your answer is short ({words} words). Aim for about {expected} words with a concrete example.")
    if question.get("category") == "Behavioral" and not re.search(r"\b\d+|%", answer):
        ev.feedback.append("Add a measurable result or concrete detail (a number, a time saved, a grade).")
    return ev


def _uid(prefix: str, text: str) -> str:
    return f"{prefix}-" + hashlib.md5(text.encode("utf-8")).hexdigest()[:10]


def dynamic_questions(profile: ResumeProfile | None, missing: list[str], job: dict | None, career: str) -> list[dict]:
    """Questions generated from the resume, the skill gap and the job (interleaved by type)."""
    projects, skills, gaps, fit = [], [], [], []
    if profile:
        for title in profile.projects[:2]:
            q = f"Walk me through your project \"{title[:80]}\". What problem did it solve, and what was your part?"
            projects.append(dict(id=_uid("proj", q), category="Project", difficulty="Intermediate", skill="Projects",
                                 question=q, source="resume project", points=PROJECT_POINTS))
        top = sorted(profile.technical_skills, key=lambda s: -profile.skills[s]["mentions"])[:1]
        for s in top:
            q = f"Your resume lists {s}. Describe a situation where you used it and what you would improve next time."
            skills.append(dict(id=_uid("skill", q), category="Project", difficulty="Beginner", skill=s,
                               question=q, source="resume skill", points=PROJECT_POINTS))
    for s in missing[:2]:
        q = f"This role needs {s}, which is not on your resume. How would you get up to speed on it?"
        gaps.append(dict(id=_uid("gap", q), category="Skill gap", difficulty="Beginner", skill=s,
                         question=q, source="skill gap", points=LEARNING_POINTS))
    if job and job.get("title"):
        q = f"Why are you a good fit for the {job['title']} role" + (f" at {job['company']}" if job.get("company") else "") + "?"
        fit.append(dict(id=_uid("fit", q), category="Behavioral", difficulty="Intermediate", skill="Communication",
                        question=q, source="job",
                        points=[dict(label="Relevant skills", keywords=["python", "sql", "skills", "experience", "project", "built", "used"]),
                                dict(label="Evidence from projects", keywords=["project", "built", "implemented", "internship", "result", "%"]),
                                dict(label="Motivation for the role/company", keywords=["interest", "excited", "passion", "motivat", "mission", "product", "learn", "grow"]),
                                dict(label="Willingness to learn gaps", keywords=["learn", "quickly", "improve", "grow", "plan", "course"])]))
    out = []
    groups = [fit, gaps, projects, skills]
    for i in range(max(len(g) for g in groups)):
        for g in groups:
            if i < len(g):
                out.append(g[i])
    return out


def build_session(career: str, user_skills: set[str], missing: list[str], difficulty: str = "Mixed",
                  categories: list[str] | None = None, n: int = 10, profile: ResumeProfile | None = None,
                  job: dict | None = None) -> list[dict]:
    """Choose n questions. Deterministic: same inputs give the same questions."""
    prof = get_career(career)
    core = prof["core"]
    missing_set = set(missing)
    pool = [q for q in QUESTION_BANK
            if (difficulty == "Mixed" or q["difficulty"] == difficulty)
            and (not categories or q["category"] in categories)]

    def relevance(q: dict) -> float:
        sk = q["skill"]
        s = 0.0
        if sk in missing_set:
            s += 3
        if sk in core:
            s += 1 + core[sk] / 5
        if sk in user_skills:
            s += 1
        if q["category"] == "Behavioral":
            s += 0.5
        return s

    ranked = sorted(pool, key=lambda q: (-relevance(q), DIFF_ORDER[q["difficulty"]], q["id"]))
    dyn = []
    if not categories or any(c in categories for c in ("Project", "Skill gap", "Behavioral")):
        dyn = dynamic_questions(profile, missing, job, career)
        if categories:
            dyn = [q for q in dyn if q["category"] in categories]
        if difficulty != "Mixed":
            dyn = [q for q in dyn if q["difficulty"] == difficulty] or dyn[:1]
    n_dyn = min(len(dyn), max(1, n // 3)) if dyn else 0
    chosen = dyn[:n_dyn]
    # keep at least 1-2 behavioural questions when available and no category filter
    behavioural = [q for q in ranked if q["category"] == "Behavioral"]
    if not categories and n >= 6:
        chosen += behavioural[:2]
    seen = {q["id"] for q in chosen}
    for q in ranked:
        if len(chosen) >= n:
            break
        if q["id"] not in seen:
            chosen.append(q)
            seen.add(q["id"])
    chosen = chosen[:n]
    return sorted(chosen, key=lambda q: (DIFF_ORDER[q["difficulty"]], q["category"], q["id"]))


def readiness_from_attempts(latest_scores: list[float]) -> tuple[float | None, str]:
    """Interview readiness = mean of the latest score per question (needs >= 5 questions)."""
    if len(latest_scores) < 5:
        return None, f"Answer at least 5 questions to see a readiness score ({len(latest_scores)} so far)."
    mean = sum(latest_scores) / len(latest_scores)
    label = "Interview ready" if mean >= 75 else "Getting there" if mean >= 55 else "Keep practising"
    return round(mean, 1), label
