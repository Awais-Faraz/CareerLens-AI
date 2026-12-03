"""Rule-based skill extraction using the taxonomy in skills_data.py.

How it works (simple and explainable):
  1. Every alias is turned into a regular expression with word boundaries,
     so "SQL" does not match inside "MySQL".
  2. Spaces and hyphens inside aliases match flexible whitespace, which
     handles PDF line-wrapping ("machine\\nlearning").
  3. We count mentions per canonical skill.
"""
from __future__ import annotations

import re
from collections import defaultdict
from functools import lru_cache

from .skills_data import CATEGORY_ORDER, SKILLS, SOFT, category_of

_BOUND_L = r"(?<![A-Za-z0-9+#])"
_BOUND_R = r"(?![A-Za-z0-9+#])"


def _alias_pattern(alias: str) -> str:
    parts = re.split(r"([ \-])", alias)
    out = []
    for p in parts:
        if p == " ":
            out.append(r"[\s\-]+")
        elif p == "-":
            out.append(r"[\s\-]*")
        else:
            out.append(re.escape(p))
    return "".join(out)


@lru_cache(maxsize=1)
def _compiled():
    insensitive: dict[str, str] = {}
    sensitive: dict[str, str] = {}
    norm_map: dict[str, str] = {}
    for name, info in SKILLS.items():
        for alias in info["aliases"]:
            if alias.startswith("="):
                sensitive[alias[1:]] = name
            else:
                insensitive[alias.lower()] = name
                norm_map[_norm(alias)] = name

    def build(mapping, flags):
        if not mapping:
            return None
        ordered = sorted(mapping, key=len, reverse=True)
        pattern = _BOUND_L + "(" + "|".join(_alias_pattern(a) for a in ordered) + ")" + _BOUND_R
        return re.compile(pattern, flags)

    return (build(insensitive, re.IGNORECASE), norm_map,
            build(sensitive, 0), sensitive)


def _norm(alias: str) -> str:
    """Key used to map a matched string back to its skill (ignores spaces/hyphens/case)."""
    return re.sub(r"[\s\-]+", "", alias.lower())


def _lookup(mapping: dict[str, str], found: str) -> str | None:
    return mapping.get(_norm(found))


def count_skill_mentions(text: str) -> dict[str, int]:
    """Return {canonical skill: number of mentions} found in text."""
    if not text:
        return {}
    ci_re, ci_map, cs_re, cs_map = _compiled()
    counts: dict[str, int] = defaultdict(int)
    if ci_re:
        for m in ci_re.finditer(text):
            name = _lookup(ci_map, m.group(1))
            if name:
                counts[name] += 1
    if cs_re:
        for m in cs_re.finditer(text):
            name = cs_map.get(m.group(1))
            if name:
                counts[name] += 1
    return dict(counts)


def extract_skills(text: str) -> dict[str, dict]:
    """{skill: {"category": str, "mentions": int}} sorted by category then name."""
    counts = count_skill_mentions(text)
    result = {s: {"category": category_of(s), "mentions": n} for s, n in counts.items()}
    order = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    return dict(sorted(result.items(), key=lambda kv: (order.get(kv[1]["category"], 99), kv[0])))


def skill_names(text: str) -> list[str]:
    return list(extract_skills(text))


def group_by_category(skills) -> dict[str, list[str]]:
    """Group an iterable of skill names by category (taxonomy order)."""
    groups: dict[str, list[str]] = defaultdict(list)
    for s in skills:
        groups[category_of(s)].append(s)
    ordered = {c: sorted(groups[c]) for c in CATEGORY_ORDER if c in groups}
    if "Other Skills" in groups:
        ordered["Other Skills"] = sorted(groups["Other Skills"])
    return ordered


def technical_only(skills) -> list[str]:
    return [s for s in skills if category_of(s) != SOFT]


def normalize_skill_name(raw: str) -> str:
    """Map free text such as 'sklearn' to its canonical name; unknown stays as typed."""
    raw = (raw or "").strip()
    if not raw:
        return ""
    found = count_skill_mentions(raw)
    if found:
        # when the whole input is one skill, return it; otherwise the top mention
        return sorted(found.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    return raw[:60]


def parse_skill_list(text: str) -> list[str]:
    """Parse 'python, sql; pandas' (commas, semicolons, new lines) into canonical skills."""
    seen, out = set(), []
    for piece in re.split(r"[,;\n|]+", text or ""):
        name = normalize_skill_name(piece)
        if name and name.lower() not in seen:
            seen.add(name.lower())
            out.append(name)
    return out


def has_skill(skill: str, resume_skills: set[str], resume_text_lower: str = "") -> bool:
    """True if the resume has the skill (taxonomy skill, or custom skill found in text)."""
    if skill in resume_skills:
        return True
    if skill in SKILLS:
        return False
    if not resume_text_lower:
        return False
    return re.search(_BOUND_L + re.escape(skill.lower()) + _BOUND_R, resume_text_lower) is not None


# ---------------------------------------------------------------- job text
_OPTIONAL_HEAD = re.compile(
    r"^\W*(preferred|nice to have|nice-to-have|bonus|good to have|desirable|optional|plus points?|"
    r"additional skills|it is a plus|a plus|extra credit)\b", re.I)
_REQUIRED_HEAD = re.compile(
    r"^\W*(requirements?|required|must have|must-have|qualifications?|minimum qualifications|"
    r"responsibilities|what you.?ll (need|do)|what we.?re looking for|key skills|you have|about you|"
    r"your responsibilities|essential)\b", re.I)
_OPTIONAL_INLINE = re.compile(r"\b(preferred|nice to have|a plus|is a plus|bonus|good to have|desirable|advantage)\b", re.I)


def split_job_requirements(text: str) -> tuple[list[str], list[str]]:
    """Split skills of a job description into (required, optional).

    Heuristic: headings such as 'Preferred' / 'Nice to have' switch to optional
    mode, and a line containing 'a plus' / 'bonus' is optional on its own.
    Skills that appear in a required context are always required.
    """
    required: dict[str, int] = defaultdict(int)
    optional: dict[str, int] = defaultdict(int)
    mode = "required"
    for line in (text or "").split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        short_heading = len(stripped) < 60
        if short_heading and _OPTIONAL_HEAD.match(stripped):
            mode = "optional"
        elif short_heading and _REQUIRED_HEAD.match(stripped):
            mode = "required"
        line_mode = "optional" if (mode == "optional" or _OPTIONAL_INLINE.search(stripped)) else "required"
        for skill, n in count_skill_mentions(stripped).items():
            (optional if line_mode == "optional" else required)[skill] += n
    req = sorted(required)
    opt = sorted(s for s in optional if s not in required)
    return req, opt
