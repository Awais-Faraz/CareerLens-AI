"""Skill gap analysis and career readiness score.

Target skills come from a career profile (skill -> importance 1-5), from a
specific job (required = 5, optional = 3), or both (highest importance wins).

Priority:  importance 4-5 = High, 3 = Medium, 1-2 = Low.

Career readiness (0-100) =
    70% importance-weighted share of target skills you already have
  + 15% project evidence        (projects on resume, capped at 3)
  + 10% resume completeness
  +  5% certification evidence  (certifications, capped at 2)
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from . import config
from .careers import get_career, importance_priority
from .matching_engine import JobProfile
from .skill_extractor import has_skill
from .skills_data import PREREQUISITES, category_of, hours_for

PRIORITY_RANK = {"High": 0, "Medium": 1, "Low": 2}


@dataclass
class GapItem:
    skill: str
    category: str
    importance: int
    priority: str
    hours: int
    weeks: float = 0.0
    order: int = 0


@dataclass
class GapReport:
    target_label: str = ""
    have: list = field(default_factory=list)        # list[GapItem] (skills already possessed)
    missing: list = field(default_factory=list)     # list[GapItem] in recommended learning order
    coverage: float = 0.0                           # importance-weighted %
    readiness: float = 0.0
    readiness_breakdown: dict = field(default_factory=dict)
    total_hours: int = 0
    total_weeks: float = 0.0
    weekly_hours: int = 10

    def by_priority(self, priority: str) -> list[GapItem]:
        return [g for g in self.missing if g.priority == priority]


def target_skills_for(career: str | None = None, job: JobProfile | None = None) -> dict[str, int]:
    """Merge career importance map and/or job skills into {skill: importance}."""
    target: dict[str, int] = {}
    if career:
        target.update(get_career(career)["core"])
    if job is not None:
        for s in job.required_skills:
            target[s] = max(target.get(s, 0), 5)
        for s in job.optional_skills:
            target[s] = max(target.get(s, 0), 3)
    return target


def order_for_learning(missing: dict[str, int]) -> list[str]:
    """Order skills so prerequisites come first, then higher importance, then fewer hours.

    Kahn-style topological ordering restricted to the missing skills: a skill
    is 'available' once every missing prerequisite has been scheduled.
    """
    remaining = dict(missing)
    scheduled: list[str] = []
    while remaining:
        available = [s for s in remaining
                     if all(p not in remaining for p in PREREQUISITES.get(s, []))]
        if not available:  # cycle safety (should not happen with our graph)
            available = list(remaining)
        available.sort(key=lambda s: (-remaining[s], hours_for(s), s))
        pick = available[0]
        scheduled.append(pick)
        del remaining[pick]
    return scheduled


def analyze_gap(resume_skills: set[str], target: dict[str, int], resume_text: str = "",
                weekly_hours: int = 10, level: str = "Beginner", target_label: str = "",
                projects_count: int = 0, certs_count: int = 0, completeness: float = 0.0) -> GapReport:
    lower = (resume_text or "").lower()
    report = GapReport(target_label=target_label, weekly_hours=max(int(weekly_hours or 1), 1))
    factor = config.LEVEL_TIME_FACTOR.get(level, 1.0)
    have_items, missing_map = [], {}
    total_w = sum(target.values())
    have_w = 0
    for skill, imp in target.items():
        item = GapItem(skill, category_of(skill), imp, importance_priority(imp), hours_for(skill))
        if has_skill(skill, resume_skills, lower):
            have_items.append(item)
            have_w += imp
        else:
            missing_map[skill] = imp
    items = {g.skill: GapItem(g.skill, g.category, g.importance, g.priority, g.hours)
             for g in (GapItem(s, category_of(s), i, importance_priority(i), hours_for(s)) for s, i in missing_map.items())}
    # Priority groups first (High, Medium, Low) but respecting prerequisites inside each pass.
    order = order_for_learning(missing_map)
    ordered = []
    for pr in ("High", "Medium", "Low"):
        subset = {s: missing_map[s] for s in order if items[s].priority == pr}
        ordered.extend(order_for_learning(subset))
    # Prerequisite fix-up: a lower-priority prerequisite must still precede its dependent.
    final: list[str] = []
    def place(s: str):
        if s in final:
            return
        for p in PREREQUISITES.get(s, []):
            if p in items:
                place(p)
        final.append(s)
    for s in ordered:
        place(s)
    for idx, s in enumerate(final, 1):
        g = items[s]
        g.order = idx
        g.hours = int(math.ceil(g.hours * factor))
        g.weeks = round(g.hours / report.weekly_hours, 1)
        report.missing.append(g)
    report.have = sorted(have_items, key=lambda g: (-g.importance, g.skill))
    report.total_hours = sum(g.hours for g in report.missing)
    report.total_weeks = round(report.total_hours / report.weekly_hours, 1)
    report.coverage = round(100 * have_w / total_w, 1) if total_w else 0.0

    w = config.READINESS_WEIGHTS
    parts = {
        "Skill coverage": report.coverage * w["skills"],
        "Project evidence": 100 * min(projects_count, 3) / 3 * w["projects"],
        "Resume completeness": completeness * w["completeness"],
        "Certifications": 100 * min(certs_count, 2) / 2 * w["certifications"],
    }
    report.readiness_breakdown = {k: round(v, 1) for k, v in parts.items()}
    report.readiness = round(sum(parts.values()), 1)
    return report


def readiness_label(score: float) -> str:
    if score >= 75:
        return "Ready to apply"
    if score >= 55:
        return "Almost ready"
    if score >= 35:
        return "Building momentum"
    return "Early stage"
