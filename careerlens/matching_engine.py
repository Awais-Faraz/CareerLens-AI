"""Resume <-> job matching engine.

Overall match (0-100) = weighted sum of five transparent components:

    35% required-skill coverage   (skills the employer requires that you have)
    10% optional-skill coverage   (nice-to-have skills you have)
    15% technical-skill coverage  (all technical skills found in the job text)
    20% TF-IDF text similarity    (cosine similarity, rescaled)
    20% keyword coverage          (the job's top keywords present in the resume)

If a job lists no optional skills, that 10% is shared proportionally by the
other components. The function is fully deterministic: the same resume and
job always give the same result.

TF-IDF (term frequency - inverse document frequency) turns each text into a
vector where common words weigh little and distinctive words weigh a lot.
Cosine similarity then measures the angle between the two vectors
(1 = same direction, 0 = nothing in common). The vectoriser is fitted on the
resume, the job AND a fixed background corpus (the sample job descriptions)
so that IDF values are meaningful and stable.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from functools import lru_cache

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from . import config
from .nlp_utils import content_tokens, stem, stem_set, top_keywords
from .skill_extractor import extract_skills, has_skill, split_job_requirements
from .skills_data import SOFT, category_of


# ----------------------------------------------------------------- jobs
@dataclass
class JobProfile:
    title: str = ""
    company: str = ""
    description: str = ""
    required_skills: list = field(default_factory=list)
    optional_skills: list = field(default_factory=list)
    experience_req: str = ""
    education_req: str = ""
    extracted_skills: list = field(default_factory=list)
    keywords: list = field(default_factory=list)

    @property
    def all_skills(self) -> list[str]:
        return list(dict.fromkeys(self.required_skills + self.optional_skills))


def analyze_job(title: str, description: str, company: str = "", required_extra: list[str] | None = None,
                optional_extra: list[str] | None = None, experience_req: str = "",
                education_req: str = "") -> JobProfile:
    """Extract skills/keywords from a job description and merge user-entered skills.

    * Technical skills found in the text become *required* (or *optional* when they
      appear under a 'Preferred / Nice to have' heading).
    * Soft skills found in the text are treated as optional.
    * Skills typed by the user are added on top.
    """
    text = f"{title}\n{description}"
    req_text, opt_text = split_job_requirements(text)
    extracted = list(extract_skills(text))
    required = [s for s in req_text if category_of(s) != SOFT]
    optional = [s for s in opt_text if category_of(s) != SOFT] + [s for s in extracted if category_of(s) == SOFT]
    for s in (required_extra or []):
        if s not in required:
            required.append(s)
    for s in (optional_extra or []):
        if s not in required and s not in optional:
            optional.append(s)
    optional = [s for s in dict.fromkeys(optional) if s not in required]
    if not required and optional:  # nothing marked as required: treat technical mentions as required
        tech_opt = [s for s in optional if category_of(s) != SOFT]
        required, optional = tech_opt, [s for s in optional if s not in tech_opt]
    skill_words = {w for s in extracted for w in s.lower().split()}
    keywords = top_keywords(text, n=config.JOB_KEYWORD_COUNT, exclude=skill_words)
    if not experience_req:
        import re
        m = re.search(r"(\d{1,2})\s*(?:\+|-|to)?\s*(\d{1,2})?\s*years?", description, re.I)
        experience_req = m.group(0) if m else ""
    if not education_req:
        import re
        m = re.search(r"(Bachelor'?s?|Master'?s?|PhD|BS|MS|degree)[^\n.;]{0,60}", description, re.I)
        education_req = m.group(0).strip() if m else ""
    return JobProfile(title=title.strip(), company=company.strip(), description=description.strip(),
                      required_skills=sorted(required), optional_skills=sorted(optional),
                      experience_req=experience_req, education_req=education_req,
                      extracted_skills=extracted, keywords=keywords)


def job_from_dict(d: dict) -> JobProfile:
    return JobProfile(title=d.get("title", ""), company=d.get("company", ""), description=d.get("description", ""),
                      required_skills=list(d.get("required_skills", [])), optional_skills=list(d.get("optional_skills", [])),
                      experience_req=d.get("experience_req", "") or "", education_req=d.get("education_req", "") or "",
                      extracted_skills=list(d.get("extracted_skills", [])), keywords=list(d.get("keywords", [])))


# --------------------------------------------------------------- TF-IDF
@lru_cache(maxsize=1024)
def _analyze(text: str) -> tuple[str, ...]:
    """Tokens used by TF-IDF: stemmed unigrams + bigrams + one token per detected skill."""
    stems = [stem(t) for t in content_tokens(text)]
    bigrams = [f"{a}_{b}" for a, b in zip(stems, stems[1:])]
    skill_tokens = ["SKILL::" + s for s in extract_skills(text)]
    return tuple(stems + bigrams + skill_tokens)


@lru_cache(maxsize=1)
def _background_corpus() -> tuple[str, ...]:
    try:
        with open(config.SAMPLE_JOBS_FILE, encoding="utf-8") as f:
            return tuple(j["description"] for j in json.load(f))
    except (OSError, ValueError, KeyError):
        return tuple()


def tfidf_cosine(resume_text: str, job_text: str) -> float:
    """Raw TF-IDF cosine similarity (0-1) between resume and job text."""
    if not resume_text.strip() or not job_text.strip():
        return 0.0
    corpus = list(_background_corpus()) + [resume_text, job_text]
    vec = TfidfVectorizer(analyzer=_analyze, sublinear_tf=True)
    try:
        matrix = vec.fit_transform(corpus)
    except ValueError:  # empty vocabulary
        return 0.0
    n = matrix.shape[0]
    return float(cosine_similarity(matrix[n - 2], matrix[n - 1])[0, 0])


# ---------------------------------------------------------------- result
@dataclass
class MatchResult:
    overall: float = 0.0
    label: str = ""
    required_coverage: float = 0.0
    optional_coverage: float = 0.0
    technical: float = 0.0
    keyword: float = 0.0
    tfidf_cosine: float = 0.0
    tfidf_score: float = 0.0
    matching_skills: list = field(default_factory=list)
    missing_required: list = field(default_factory=list)
    missing_optional: list = field(default_factory=list)
    matching_optional: list = field(default_factory=list)
    additional_skills: list = field(default_factory=list)
    matched_keywords: list = field(default_factory=list)
    missing_keywords: list = field(default_factory=list)
    strengths: list = field(default_factory=list)
    weaknesses: list = field(default_factory=list)
    explanation: str = ""
    breakdown: list = field(default_factory=list)  # rows: component, score, weight, points

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "MatchResult":
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})


def label_for(score: float) -> str:
    for threshold, label in config.MATCH_LABELS:
        if score >= threshold:
            return label
    return config.MATCH_LABELS[-1][1]


def _pct(have: int, total: int) -> float:
    return 100.0 * have / total if total else 0.0


def match_resume_to_job(resume_text: str, resume_skills: set[str], job: JobProfile) -> MatchResult:
    """Score one resume against one job (see module docstring for the formula)."""
    resume_lower = resume_text.lower()
    resume_skills = set(resume_skills)

    required = list(job.required_skills)
    optional = list(job.optional_skills)
    req_have = [s for s in required if has_skill(s, resume_skills, resume_lower)]
    opt_have = [s for s in optional if has_skill(s, resume_skills, resume_lower)]
    req_missing = [s for s in required if s not in req_have]
    opt_missing = [s for s in optional if s not in opt_have]

    technical_all = [s for s in dict.fromkeys(required + optional + job.extracted_skills) if category_of(s) != SOFT]
    tech_have = [s for s in technical_all if has_skill(s, resume_skills, resume_lower)]

    job_text = f"{job.title}\n{job.description}\n" + " ".join(required + optional)
    cosine = tfidf_cosine(resume_text, job_text)
    tfidf_score = min(cosine / config.TFIDF_FULL_SCORE_COSINE, 1.0) * 100

    resume_stems = stem_set(resume_text)
    keywords = job.keywords or top_keywords(job_text, n=config.JOB_KEYWORD_COUNT)
    matched_kw = [k for k in keywords if stem(k) in resume_stems]
    missing_kw = [k for k in keywords if stem(k) not in resume_stems]

    comps = {
        "required": _pct(len(req_have), len(required)) if required else None,
        "optional": _pct(len(opt_have), len(optional)) if optional else None,
        "technical": _pct(len(tech_have), len(technical_all)) if technical_all else None,
        "tfidf": tfidf_score,
        "keyword": _pct(len(matched_kw), len(keywords)) if keywords else None,
    }
    active = {k: v for k, v in comps.items() if v is not None}
    weight_sum = sum(config.MATCH_WEIGHTS[k] for k in active)
    breakdown = []
    overall = 0.0
    names = {"required": "Required skill coverage", "optional": "Optional skill coverage",
             "technical": "Technical skill coverage", "tfidf": "TF-IDF text similarity",
             "keyword": "Keyword coverage"}
    for k, label in names.items():
        if k in active:
            w = config.MATCH_WEIGHTS[k] / weight_sum
            pts = active[k] * w
            overall += pts
            breakdown.append({"component": label, "score": round(active[k], 1),
                              "weight": round(w * 100, 1), "points": round(pts, 1)})
        else:
            breakdown.append({"component": label + " (not applicable)", "score": 0.0, "weight": 0.0, "points": 0.0})
    overall = round(overall, 1)

    job_all = set(technical_all) | set(required) | set(optional)
    additional = sorted(s for s in resume_skills if s not in job_all and category_of(s) != SOFT)

    res = MatchResult(
        overall=overall, label=label_for(overall),
        required_coverage=round(comps["required"] or 0.0, 1), optional_coverage=round(comps["optional"] or 0.0, 1),
        technical=round(comps["technical"] or 0.0, 1), keyword=round(comps["keyword"] or 0.0, 1),
        tfidf_cosine=round(cosine, 3), tfidf_score=round(tfidf_score, 1),
        matching_skills=sorted(req_have), missing_required=sorted(req_missing),
        matching_optional=sorted(opt_have), missing_optional=sorted(opt_missing),
        additional_skills=additional, matched_keywords=matched_kw, missing_keywords=missing_kw,
        breakdown=breakdown)
    res.strengths, res.weaknesses = _strengths_weaknesses(res, required, optional)
    res.explanation = _explain(res, job, len(required), len(optional))
    return res


def _strengths_weaknesses(r: MatchResult, required, optional) -> tuple[list[str], list[str]]:
    s, w = [], []
    if required and r.required_coverage >= 70:
        s.append(f"You cover {len(r.matching_skills)} of {len(required)} required skills ({r.required_coverage:.0f}%).")
    if r.matching_skills:
        s.append("Strongest matching skills: " + ", ".join(r.matching_skills[:6]) + ".")
    if r.matching_optional:
        s.append("You also have nice-to-have skills: " + ", ".join(r.matching_optional[:5]) + ".")
    if r.tfidf_score >= 60:
        s.append("Your resume wording is close to the language used in the job post.")
    if r.additional_skills:
        s.append("Extra skills that could set you apart: " + ", ".join(r.additional_skills[:5]) + ".")
    if r.missing_required:
        w.append("Missing required skills: " + ", ".join(r.missing_required[:8]) + ".")
    if optional and r.optional_coverage < 40:
        w.append("Few of the preferred skills appear on your resume.")
    if r.tfidf_score < 40:
        w.append("Your resume text is not very similar to the job description; mirror its key terms where they are true for you.")
    if r.keyword < 40 and r.missing_keywords:
        w.append("Important job keywords are absent: " + ", ".join(r.missing_keywords[:6]) + ".")
    if not s:
        s.append("No strong areas yet. Adding the required skills below is the quickest way to improve.")
    if not w:
        w.append("No major weaknesses detected by this analysis.")
    return s, w


def _explain(r: MatchResult, job: JobProfile, n_req: int, n_opt: int) -> str:
    title = job.title or "this job"
    parts = [f"Your resume is a {r.label.lower()} for {title} with an overall score of {r.overall:.0f}%."]
    if n_req:
        parts.append(f"You have {len(r.matching_skills)} of {n_req} required skills.")
    if n_opt:
        parts.append(f"You have {len(r.matching_optional)} of {n_opt} optional skills.")
    parts.append(f"The TF-IDF cosine similarity between the texts is {r.tfidf_cosine:.2f}, which scores {r.tfidf_score:.0f}% after rescaling.")
    if r.missing_required:
        parts.append("The biggest gain comes from learning: " + ", ".join(r.missing_required[:4]) + ".")
    return " ".join(parts)


def rank_jobs(resume_text: str, resume_skills: set[str], jobs: list[tuple[int, JobProfile]]) -> list[tuple[int, JobProfile, MatchResult]]:
    """Match one resume against many jobs, best first (ties broken by job id)."""
    results = [(jid, job, match_resume_to_job(resume_text, resume_skills, job)) for jid, job in jobs]
    return sorted(results, key=lambda t: (-t[2].overall, t[0]))
