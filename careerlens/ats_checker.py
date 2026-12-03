"""ATS-style resume checker (educational, rule-based).

Score (max 100):
    structure/headings 20 | contact 10 | education 10 | skills 15 | experience 10
    projects 10 | certifications 5 | keywords 15 | readability & length 5
This is NOT an official ATS and cannot guarantee passing any real system.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .careers import get_career
from .config import ATS_DISCLAIMER
from .nlp_utils import avg_sentence_length, stem, stem_set
from .resume_parser import ResumeProfile, SECTION_LABELS

CORE_HEADINGS = ["education", "skills", "experience", "projects"]


@dataclass
class CheckItem:
    name: str
    status: str            # pass | warn | fail
    points: float
    max_points: float
    detail: str
    advice: str = ""


@dataclass
class ATSReport:
    score: float = 0.0
    items: list = field(default_factory=list)
    missing_sections: list = field(default_factory=list)
    recommendations: list = field(default_factory=list)
    keyword_matched: list = field(default_factory=list)
    keyword_missing: list = field(default_factory=list)
    keyword_source: str = ""
    disclaimer: str = ATS_DISCLAIMER


def evaluate_resume(p: ResumeProfile, target_keywords: list[str] | None = None, keyword_source: str = "") -> ATSReport:
    rep = ATSReport(keyword_source=keyword_source)
    items: list[CheckItem] = []
    c = p.contact

    # 1. structure / headings (20)
    found = set(p.sections_found)
    n_core = sum(1 for s in CORE_HEADINGS if s in found)
    pts = 20 * n_core / len(CORE_HEADINGS)
    missing_h = [SECTION_LABELS[s] for s in CORE_HEADINGS if s not in found]
    items.append(CheckItem("Standard section headings", "pass" if n_core == 4 else "warn" if n_core >= 2 else "fail", pts, 20,
                           f"{n_core} of 4 core headings recognised (Education, Skills, Experience, Projects).",
                           "Use plain headings such as 'Education' and 'Skills'. ATS parsers look for these exact words." if missing_h else ""))

    # 2. contact (10)
    got = [k for k in ("email", "phone") if c.get(k)]
    pts = 4 * bool(c.get("email")) + 3 * bool(c.get("phone")) + 3 * bool(c.get("linkedin") or c.get("github"))
    items.append(CheckItem("Contact information", "pass" if pts == 10 else "warn" if pts >= 7 else "fail", pts, 10,
                           f"Found: {', '.join(got) or 'nothing'}{'; profile link' if (c.get('linkedin') or c.get('github')) else ''}.",
                           "Add a professional email, phone number and a LinkedIn or GitHub link near the top." if pts < 10 else ""))

    # 3. education (10)
    has_edu = "education" in p.sections_present and bool(p.education)
    items.append(CheckItem("Education section", "pass" if has_edu else "fail", 10 if has_edu else 0, 10,
                           (f"Detected: {p.highest_degree or 'education entries'}" + (f", GPA {p.gpa}" if p.gpa else "") + ".") if has_edu else "No education details detected.",
                           "" if has_edu else "List your degree, university and years (expected graduation is fine)."))

    # 4. skills (15)
    n = len(p.technical_skills)
    pts = 15 * min(n, 10) / 10
    items.append(CheckItem("Skills section", "pass" if n >= 8 else "warn" if n >= 4 else "fail", pts, 15,
                           f"{n} technical and {len(p.soft_skills)} soft skills detected.",
                           "List at least 8 relevant technical skills using the exact names used in job posts." if n < 8 else ""))

    # 5. experience (10)
    has_exp = "experience" in p.sections_present
    items.append(CheckItem("Experience section", "pass" if has_exp else "warn", 10 if has_exp else 3, 10,
                           f"{len(p.experience_entries)} experience entries detected." if has_exp else "No work or internship experience detected.",
                           "" if has_exp else "Add internships, freelance work, volunteering or research. Students can also use strong projects."))

    # 6. projects (10)
    k = len(p.projects)
    items.append(CheckItem("Projects section", "pass" if k >= 2 else "warn" if k == 1 else "fail", 10 * min(k, 2) / 2, 10,
                           f"{k} projects detected.", "Add 2-3 projects with the tools you used and a measurable result." if k < 2 else ""))

    # 7. certifications (5)
    has_c = bool(p.certifications)
    items.append(CheckItem("Certifications / courses", "pass" if has_c else "warn", 5 if has_c else 0, 5,
                           f"{len(p.certifications)} entries detected." if has_c else "None detected.",
                           "" if has_c else "Add relevant courses or certificates (name and provider)."))

    # 8. keywords (15)
    kws = [k.strip() for k in (target_keywords or []) if k.strip()]
    if kws:
        rs = stem_set(p.raw_text)
        skill_lower = {s.lower() for s in p.skills}
        matched = [k for k in kws if k.lower() in skill_lower or all(stem(t) in rs for t in k.lower().split())]
        missing = [k for k in kws if k not in matched]
        pct = len(matched) / len(kws)
        rep.keyword_matched, rep.keyword_missing = matched, missing
        items.append(CheckItem("Relevant keywords", "pass" if pct >= 0.7 else "warn" if pct >= 0.4 else "fail", 15 * pct, 15,
                               f"{len(matched)} of {len(kws)} target keywords found ({keyword_source or 'target keywords'}).",
                               ("Naturally include missing keywords where they are true for you: " + ", ".join(missing[:8])) if missing else ""))
    else:
        items.append(CheckItem("Relevant keywords", "warn", 7.5, 15,
                               "No target job or career selected, so keywords were not compared.",
                               "Choose a target career or job to get keyword suggestions."))

    # 9. readability & length (5)
    avg = avg_sentence_length(p.raw_text)
    ok_len = 250 <= p.word_count <= 900
    pts = (2.5 if ok_len else 1) + (2.5 if 6 <= avg <= 24 else 1)
    items.append(CheckItem("Readability and length", "pass" if pts >= 5 else "warn", pts, 5,
                           f"{p.word_count} words, {p.page_count} page(s), average line length {avg:.0f} words.",
                           "" if pts >= 5 else "Aim for 300-800 words, one page for students, with short bullet points."))

    rep.items = items
    rep.score = round(sum(i.points for i in items), 1)
    rep.missing_sections = [SECTION_LABELS[s] for s in p.missing_sections]
    recs = [i.advice for i in items if i.advice]
    if p.page_count > 2:
        recs.append("Your resume is longer than two pages. Recruiters usually prefer one page for students.")
    if p.quality < 60:
        recs.append("Use action verbs (built, implemented, optimised) and add numbers such as accuracy, users or time saved.")
    rep.recommendations = recs
    return rep


def keywords_for_career(career: str, limit: int = 20) -> list[str]:
    prof = get_career(career)
    ranked = sorted(prof["core"].items(), key=lambda kv: (-kv[1], kv[0]))
    return [s for s, _ in ranked][:limit]
