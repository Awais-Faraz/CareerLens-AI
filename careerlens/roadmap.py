"""Personalised six-phase roadmap generator.

Phases 1-3 contain the skills you are still missing (from the career profile),
sorted into foundations / core / advanced. Phases 4-6 are project,
portfolio and interview work. Duration uses the estimated hours of each skill,
scaled by skill level and divided by your weekly study hours.
Every task gets a stable id so progress can be saved in SQLite.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import asdict, dataclass, field

from . import config
from .careers import get_career
from .projects import projects_for_career
from .skill_extractor import has_skill
from .skills_data import SOFT, category_of, hours_for

PHASE_NAMES = ["Foundations", "Core Technical Skills", "Advanced Skills",
               "Practical Projects", "Portfolio Development", "Interview Preparation"]

PRACTICE = {
    "Python": "Solve 20 beginner problems and write a small script that reads and writes files",
    "Pandas": "Clean a messy CSV and answer five questions with groupby and merge",
    "NumPy": "Re-implement mean, standard deviation and matrix multiplication with arrays",
    "Machine Learning": "Train and compare three models on one dataset using a proper train/test split",
    "Scikit-learn": "Build a Pipeline with preprocessing, cross-validation and a grid search",
    "Deep Learning": "Train a small neural network and plot training versus validation loss",
    "PyTorch": "Write a training loop for an image or text classifier",
    "TensorFlow": "Train a Keras model and save and reload it",
    "NLP": "Build a text classifier with TF-IDF and inspect its most important words",
    "SQL": "Write 20 queries covering joins, GROUP BY, subqueries and window functions",
    "Git": "Create a repository, make branches, open a pull request and resolve a conflict",
    "Docker": "Containerise a small app and run it with a mounted volume",
    "Statistics": "Work through distributions, hypothesis tests and confidence intervals with code",
    "Excel": "Build a report with pivot tables, lookups and charts",
    "Power BI": "Create a three-page dashboard with filters and DAX measures",
    "REST APIs": "Design five endpoints and test them with Postman or curl",
    "HTML": "Hand-code a semantic page without a framework",
    "CSS": "Recreate a layout with Flexbox and Grid",
    "JavaScript": "Build a small interactive app that fetches data from an API",
    "React": "Build a component-based app with state and props",
    "Networking": "Capture traffic in Wireshark and identify the protocols involved",
    "Linux": "Practise file permissions, processes and shell scripting in a virtual machine",
    "Security Fundamentals": "Summarise the CIA triad with one real incident example for each",
    "SIEM": "Ingest sample logs and write two alert rules",
    "Data Structures & Algorithms": "Solve 30 problems on arrays, hash maps, trees and graphs",
    "OOP": "Model a small system with classes, inheritance and interfaces",
    "Testing": "Write unit tests for a module until it reaches 80% coverage",
}
DEFAULT_PRACTICE = "Follow one structured tutorial, then rebuild the example from memory without looking"


@dataclass
class Task:
    id: str
    text: str


@dataclass
class Phase:
    index: int
    name: str
    skills: list = field(default_factory=list)
    objectives: list = field(default_factory=list)
    tasks: list = field(default_factory=list)         # list[Task as dict]
    project: dict = field(default_factory=dict)       # {title, description, skills}
    hours: int = 0
    weeks: float = 0.0
    note: str = ""


@dataclass
class Roadmap:
    career: str
    level: str
    weekly_hours: int
    phases: list = field(default_factory=list)
    total_hours: int = 0
    total_weeks: float = 0.0

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Roadmap":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})

    def all_task_ids(self) -> list[str]:
        return [t["id"] for p in self.phases for t in p["tasks"]]


def _tid(phase_idx: int, text: str) -> str:
    return f"p{phase_idx}-" + hashlib.md5(text.encode("utf-8")).hexdigest()[:8]


def _tasks(phase_idx: int, texts: list[str]) -> list[dict]:
    return [asdict(Task(_tid(phase_idx, t), t)) for t in texts]


def _scaled(skill: str, factor: float) -> int:
    return int(math.ceil(hours_for(skill) * factor))


def generate_roadmap(career: str, user_skills: set[str], level: str = "Beginner", weekly_hours: int = 10,
                     resume_text: str = "") -> Roadmap:
    prof = get_career(career)
    weekly_hours = max(int(weekly_hours or 1), 1)
    factor = config.LEVEL_TIME_FACTOR.get(level, 1.0)
    lower = (resume_text or "").lower()
    core = prof["core"]
    assigned = set()
    phase_skills = {}
    for i, key in enumerate(("foundations", "core", "advanced"), 1):
        wanted = [s for s in prof["phases"][key] if s in core]
        assigned.update(wanted)
        phase_skills[i] = wanted
    # core skills not placed explicitly: technical -> advanced, soft skills -> interview phase
    soft_extra = []
    for s in core:
        if s in assigned:
            continue
        (soft_extra if category_of(s) == SOFT else phase_skills[3]).append(s)

    phases: list[Phase] = []
    titles = {1: "Build the base you need before specialising",
              2: "Learn the tools and methods used every day in this career",
              3: "Go deeper and learn production-level skills"}
    for i in (1, 2, 3):
        missing = [s for s in phase_skills[i] if not has_skill(s, user_skills, lower)]
        have = [s for s in phase_skills[i] if s not in missing]
        ph = Phase(index=i, name=PHASE_NAMES[i - 1], skills=missing)
        if missing:
            ph.objectives = [f"Understand and apply {s} in a small hands-on exercise" for s in missing[:4]]
            texts = [f"Learn {s}: {PRACTICE.get(s, DEFAULT_PRACTICE)}" for s in missing]
            texts.append(f"Write a one-page summary of what you learned in this phase ({titles[i].lower()})")
            ph.tasks = _tasks(i, texts)
            ph.hours = sum(_scaled(s, factor) for s in missing)
        else:
            ph.objectives = ["Review your existing skills and fill small gaps"]
            ph.tasks = _tasks(i, [f"Quick review: revisit {', '.join(have[:4]) or 'this phase'} with one practice exercise"])
            ph.hours = 4
            ph.note = "You already cover this phase. Only a short review is planned."
        ph.weeks = round(ph.hours / weekly_hours, 1)
        phases.append(ph)

    # Phase 4: practical projects
    candidates = projects_for_career(career)
    wanted_level = {"Beginner": "Beginner", "Intermediate": "Intermediate", "Advanced": "Advanced"}.get(level, "Beginner")
    ordered = sorted(candidates, key=lambda p: (0 if p["difficulty"] == wanted_level else 1,
                                                config.LEVELS.index(p["difficulty"]), p["id"]))
    chosen = ordered[0] if ordered else None
    second = next((p for p in ordered if chosen and p["id"] != chosen["id"] and p["difficulty"] != chosen["difficulty"]), None)
    p4 = Phase(index=4, name=PHASE_NAMES[3], skills=chosen["skills"] if chosen else [])
    p4.objectives = ["Apply your new skills in a complete, working project",
                     "Practise debugging, documenting and explaining your decisions"]
    texts = []
    if chosen:
        p4.project = {"title": chosen["title"], "description": chosen["description"], "skills": chosen["skills"]}
        texts.append(f"Build project: {chosen['title']}")
    if second:
        texts.append(f"Stretch project (optional): {second['title']}")
    texts += ["Add automated tests or manual test cases for the main features", "Record a 2-minute demo or capture screenshots"]
    p4.tasks = _tasks(4, texts)
    p4.hours = int(math.ceil(({"Beginner": 40, "Intermediate": 50, "Advanced": 60}[wanted_level]) * (1.0 if second is None else 1.0)))
    p4.weeks = round(p4.hours / weekly_hours, 1)
    phases.append(p4)

    # Phase 5: portfolio
    p5 = Phase(index=5, name=PHASE_NAMES[4])
    p5.objectives = ["Make your work easy for a recruiter to find and understand",
                     "Show results, not just code"]
    p5.tasks = _tasks(5, ["Publish every project on GitHub with a README (problem, approach, results, screenshots)",
                          "Pin your best three repositories on your GitHub profile",
                          "Update your resume with projects, measurable results and a skills section",
                          "Write a LinkedIn headline and summary for your target career",
                          "Ask a friend or mentor to review your portfolio"])
    p5.hours = 12
    p5.weeks = round(p5.hours / weekly_hours, 1)
    phases.append(p5)

    # Phase 6: interviews
    p6 = Phase(index=6, name=PHASE_NAMES[5], skills=[s for s in soft_extra if not has_skill(s, user_skills, lower)])
    p6.objectives = ["Explain your projects clearly using the STAR method",
                     "Be comfortable with core technical questions for this career"]
    topics = prof.get("interview", [])
    texts = [f"Practise 10 interview questions on {t} in the Interview Prep page" for t in topics[:3]]
    texts += ["Prepare three STAR stories (a challenge, teamwork and a mistake you learned from)",
              "Do one timed mock interview with a friend",
              "Prepare questions to ask the interviewer"]
    texts += [f"Practise showing {s.lower()} with a real example" for s in p6.skills[:3]]
    p6.tasks = _tasks(6, texts)
    p6.hours = 16
    p6.weeks = round(p6.hours / weekly_hours, 1)
    phases.append(p6)

    rm = Roadmap(career=career, level=level, weekly_hours=weekly_hours,
                 phases=[asdict(p) for p in phases])
    rm.total_hours = sum(p.hours for p in phases)
    rm.total_weeks = round(rm.total_hours / weekly_hours, 1)
    return rm
