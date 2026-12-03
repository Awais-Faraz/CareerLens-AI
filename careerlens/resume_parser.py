"""Resume processing: PDF text extraction, section detection, entity extraction
and the two resume scores (completeness and quality).

All logic is rule-based and deterministic, so the same resume always gives the
same result.
"""
from __future__ import annotations

import datetime as _dt
import re
from dataclasses import asdict, dataclass, field

from . import config
from .nlp_utils import (avg_sentence_length, clean_text, tokenize, top_keywords,
                        word_count)
from .skill_extractor import extract_skills
from .skills_data import SOFT, TECHNICAL_CATEGORIES

# ------------------------------------------------------------------ PDF


class ResumeReadError(Exception):
    """Raised with a user-friendly message when a resume cannot be read."""


def extract_text_from_pdf(data: bytes) -> tuple[str, int]:
    """Return (text, page_count) from PDF bytes, or raise ResumeReadError."""
    if not data:
        raise ResumeReadError("The uploaded file is empty.")
    if len(data) > config.MAX_UPLOAD_MB * 1024 * 1024:
        raise ResumeReadError(f"The file is larger than {config.MAX_UPLOAD_MB} MB. Please upload a smaller PDF.")
    if not data[:1024].lstrip().startswith(b"%PDF"):
        raise ResumeReadError("This file is not a valid PDF (missing PDF header). Please export your resume as a PDF.")
    try:
        try:
            import pymupdf as fitz  # newer PyMuPDF name
        except ImportError:  # pragma: no cover
            import fitz  # type: ignore
    except ImportError as exc:  # pragma: no cover
        raise ResumeReadError("PyMuPDF is not installed. Run setup.bat (or: pip install pymupdf).") from exc

    try:
        doc = fitz.open(stream=data, filetype="pdf")
    except Exception as exc:
        raise ResumeReadError("The PDF is corrupted or could not be opened.") from exc
    try:
        if getattr(doc, "needs_pass", False) or getattr(doc, "is_encrypted", False):
            if getattr(doc, "needs_pass", False):
                raise ResumeReadError("The PDF is password protected. Remove the password and upload it again.")
        pages = doc.page_count
        if pages == 0:
            raise ResumeReadError("The PDF has no pages.")
        chunks = []
        for i in range(min(pages, config.MAX_PDF_PAGES)):
            try:
                chunks.append(doc[i].get_text("text") or "")
            except Exception:
                chunks.append("")  # unusual page: skip it instead of crashing
        text = clean_text("\n".join(chunks))
    except ResumeReadError:
        raise
    except Exception as exc:
        raise ResumeReadError("Something went wrong while reading the PDF.") from exc
    finally:
        try:
            doc.close()
        except Exception:
            pass

    if len(text) < config.MIN_RESUME_CHARS:
        raise ResumeReadError(
            "No readable text was found. The PDF may be a scanned image. "
            "Export a text-based PDF from Word/Google Docs, or paste the text instead (OCR is not included).")
    return text, pages


# ------------------------------------------------------------ constants
SECTION_ALIASES = {
    "summary": ["summary", "professional summary", "objective", "career objective", "profile", "about me",
                "personal statement", "career summary", "professional profile"],
    "education": ["education", "academic background", "academic qualifications", "qualifications",
                  "educational background", "academics", "education and training"],
    "experience": ["experience", "work experience", "professional experience", "employment",
                   "employment history", "internships", "internship experience", "work history",
                   "internship", "experience and internships", "relevant experience"],
    "skills": ["skills", "technical skills", "core competencies", "key skills", "skills and tools",
               "technologies", "technical proficiencies", "skills summary", "tools and technologies",
               "technical expertise", "skills and technologies"],
    "projects": ["projects", "academic projects", "personal projects", "key projects", "selected projects",
                 "project experience", "notable projects", "projects and research"],
    "certifications": ["certifications", "certificates", "licenses and certifications", "courses",
                       "training", "certifications and courses", "online courses", "licenses",
                       "courses and certifications", "professional development"],
    "achievements": ["achievements", "awards", "honors", "honours", "awards and achievements",
                     "accomplishments", "extracurricular activities", "extracurricular", "leadership",
                     "activities", "honors and awards", "volunteering", "volunteer experience"],
    "other": ["references", "languages", "interests", "hobbies", "publications", "personal details",
              "personal information"],
}
SECTION_LABELS = {
    "summary": "Summary / Objective", "education": "Education", "experience": "Experience / Internships",
    "skills": "Skills", "projects": "Projects", "certifications": "Certifications / Courses",
    "achievements": "Achievements / Activities",
}
RECOMMENDED_SECTIONS = ["summary", "education", "skills", "experience", "projects", "certifications", "achievements"]

COMPLETENESS_WEIGHTS = {
    "contact": 15, "summary": 5, "education": 20, "skills": 20,
    "experience": 15, "projects": 15, "certifications": 5, "achievements": 5,
}

DEGREE_RE = re.compile(
    r"\b(Ph\.?D\.?|Doctorate|Master(?:'s|s)?|M\.?Sc\.?|MBA|M\.?Phil\.?|MS(?!\s?(?:Office|Excel|Word|Power))|"
    r"Bachelor(?:'s|s)?|B\.?Sc\.?|BS(?!\s?(?:Office|Excel|Word))|BSCS|BSAI|BSSE|BSIT|B\.?Tech\.?|B\.?E\.?|BBA|BCA|"
    r"MCA|Associate Degree|FSc|F\.Sc\.?|Intermediate|HSSC|A-Levels?|O-Levels?|Matric(?:ulation)?|SSC|Diploma)\b")
INSTITUTION_RE = re.compile(r"\b(University|College|Institute|School|Academy|FAST|NUST|COMSATS|LUMS|UET|GIKI|NED)\b", re.I)
DEGREE_RANK = [("phd", 6, "PhD"), ("doctorate", 6, "PhD"), ("master", 5, "Master's"), ("msc", 5, "Master's"),
               ("mba", 5, "Master's"), ("mphil", 5, "Master's"), ("ms", 5, "Master's"), ("mca", 5, "Master's"),
               ("bachelor", 4, "Bachelor's"), ("bsc", 4, "Bachelor's"), ("bs", 4, "Bachelor's"),
               ("bscs", 4, "Bachelor's"), ("bsai", 4, "Bachelor's"), ("bssse", 4, "Bachelor's"),
               ("bsse", 4, "Bachelor's"), ("bsit", 4, "Bachelor's"), ("btech", 4, "Bachelor's"),
               ("be", 4, "Bachelor's"), ("bba", 4, "Bachelor's"), ("bca", 4, "Bachelor's"),
               ("associate", 3, "Associate"), ("diploma", 3, "Diploma"), ("fsc", 2, "Intermediate"),
               ("intermediate", 2, "Intermediate"), ("hssc", 2, "Intermediate"), ("alevel", 2, "Intermediate"),
               ("matric", 1, "Matric"), ("ssc", 1, "Matric"), ("olevel", 1, "Matric")]

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"(?<!\d)(\+?\d{1,3}[\s\-]?)?(\(?\d{2,4}\)?[\s\-]?)\d{3,4}[\s\-]?\d{3,4}(?!\d)")
LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w\-%]+", re.I)
GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[\w\-]+", re.I)

CERT_PATTERNS = [
    r"aws certified[\w\s\-]*", r"azure (?:fundamentals|ai|data|administrator)[\w\s\-]*", r"google (?:data analytics|cloud|it support|ai)[\w\s]*certificate",
    r"tensorflow developer", r"comptia (?:security\+|network\+|a\+)", r"security\+", r"\bCEH\b", r"\bCISSP\b", r"\bOSCP\b",
    r"deeplearning\.ai", r"ibm (?:data science|ai|cybersecurity)[\w\s]*", r"coursera", r"udemy", r"edx", r"datacamp",
    r"kaggle (?:learn|certificate)", r"hackerrank certificate", r"meta (?:front-end|back-end)[\w\s\-]*", r"cisco (?:ccna|cybersecurity)[\w\s]*",
    r"\bCCNA\b", r"scrum master", r"pmp\b", r"microsoft certified[\w\s\-]*", r"oracle certified[\w\s\-]*",
]
CERT_RE = re.compile("|".join(CERT_PATTERNS), re.I)

ACTION_VERBS = set("""
built developed designed implemented created led managed analyzed analysed improved reduced increased optimized
optimised automated deployed trained evaluated engineered launched delivered collaborated conducted researched
presented organized organised wrote maintained integrated tested debugged achieved established coordinated
mentored resolved migrated scraped visualized visualised achieved cleaned processed architected refactored
""".split())

ROLE_RE = re.compile(r"\b(intern|internship|engineer|developer|analyst|assistant|manager|trainee|freelanc\w*|researcher|"
                     r"research assistant|teaching assistant|consultant|executive|officer|associate|volunteer|lead)\b", re.I)
MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}
DATE_RANGE_RE = re.compile(
    r"(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s+)?((?:19|20)\d{2})\s*(?:-|\u2013|\u2014|to)\s*"
    r"(?:(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s+)?((?:19|20)\d{2}|present|current|now|ongoing)", re.I)
YEARS_RE = re.compile(r"(\d{1,2})\+?\s*(?:\+\s*)?years?(?:\s+of)?\s+(?:professional\s+|hands-on\s+|work\s+)?experience", re.I)

# ------------------------------------------------------------- dataclass


@dataclass
class ResumeProfile:
    filename: str = ""
    raw_text: str = ""
    page_count: int = 1
    word_count: int = 0
    contact: dict = field(default_factory=dict)
    sections_found: list = field(default_factory=list)       # by heading
    sections_present: list = field(default_factory=list)     # heading OR content evidence
    section_text: dict = field(default_factory=dict)
    skills: dict = field(default_factory=dict)               # name -> {category, mentions}
    education: list = field(default_factory=list)
    highest_degree: str = ""
    gpa: str = ""
    experience_entries: list = field(default_factory=list)
    experience_years: float = 0.0
    projects: list = field(default_factory=list)
    certifications: list = field(default_factory=list)
    keywords: list = field(default_factory=list)
    missing_sections: list = field(default_factory=list)
    completeness: float = 0.0
    completeness_breakdown: dict = field(default_factory=dict)
    quality: float = 0.0
    quality_breakdown: dict = field(default_factory=dict)

    def to_dict(self, include_text: bool = True) -> dict:
        d = asdict(self)
        if not include_text:
            d.pop("raw_text", None)
        return d

    @classmethod
    def from_dict(cls, d: dict) -> "ResumeProfile":
        known = {k: v for k, v in d.items() if k in cls.__dataclass_fields__}
        return cls(**known)

    @property
    def skill_names(self) -> set[str]:
        return set(self.skills)

    @property
    def technical_skills(self) -> list[str]:
        return [s for s, i in self.skills.items() if i["category"] != SOFT]

    @property
    def soft_skills(self) -> list[str]:
        return [s for s, i in self.skills.items() if i["category"] == SOFT]


# ------------------------------------------------------------- sections
def _norm_heading(line: str) -> str:
    s = line.lower().replace("&", " and ")
    s = re.sub(r"[^a-z ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


_HEADING_LOOKUP = {_norm_heading(a): sec for sec, al in SECTION_ALIASES.items() for a in al}


def split_sections(text: str) -> tuple[list[str], dict[str, str]]:
    """Split resume text on recognised headings. Returns (header_lines, {section: text})."""
    header: list[str] = []
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.split("\n"):
        stripped = line.strip()
        norm = _norm_heading(stripped)
        if stripped and len(stripped) <= 45 and norm in _HEADING_LOOKUP:
            current = _HEADING_LOOKUP[norm]
            sections.setdefault(current, [])
            continue
        if current is None:
            header.append(stripped)
        else:
            sections[current].append(stripped)
    return header, {k: "\n".join(v).strip() for k, v in sections.items()}


# --------------------------------------------------------------- entities
def extract_contact(text: str, header_lines: list[str]) -> dict:
    email = EMAIL_RE.search(text)
    phone = None
    for m in PHONE_RE.finditer(text):
        digits = re.sub(r"\D", "", m.group(0))
        if 9 <= len(digits) <= 15 and not re.fullmatch(r"(19|20)\d{2}(19|20)\d{2}", digits):
            phone = m.group(0).strip()
            break
    linkedin = LINKEDIN_RE.search(text)
    github = GITHUB_RE.search(text)
    name = ""
    for line in header_lines[:5]:
        if line and 1 < len(line.split()) <= 5 and not re.search(r"[@\d]|http|www\.", line) and len(line) < 50:
            name = line.title() if line.isupper() else line
            break
    return {"name": name, "email": email.group(0) if email else "", "phone": phone or "",
            "linkedin": linkedin.group(0) if linkedin else "", "github": github.group(0) if github else ""}


def extract_education(section: str, full_text: str) -> tuple[list[str], str, str]:
    source = section or full_text
    entries = []
    for line in source.split("\n"):
        line = line.strip(" -")
        if line and (DEGREE_RE.search(line) or INSTITUTION_RE.search(line)):
            entries.append(line[:140])
    entries = list(dict.fromkeys(entries))[:6]
    best_rank, best_label = 0, ""
    for m in DEGREE_RE.finditer(source):
        key = re.sub(r"[^a-z]", "", m.group(0).lower())
        for k, rank, label in DEGREE_RANK:
            if key == k or (len(k) > 3 and key.startswith(k)):
                if rank > best_rank:
                    best_rank, best_label = rank, label
                break
    gpa = ""
    gm = re.search(r"(?:CGPA|GPA)\s*[:\-]?\s*([0-4](?:\.\d{1,2})?)(?:\s*/\s*([0-9.]+))?", source, re.I)
    if gm:
        gpa = gm.group(1) + (f"/{gm.group(2)}" if gm.group(2) else "")
    return entries, best_label, gpa


def _months_between(sm, sy, em, ey, today=None) -> int:
    today = today or _dt.date.today()
    s_month = MONTHS.get((sm or "")[:3].lower(), 1)
    if str(ey).lower() in ("present", "current", "now", "ongoing"):
        e_year, e_month = today.year, today.month
    else:
        e_year = int(ey)
        e_month = MONTHS.get((em or "")[:3].lower(), 12 if not sm and not em else 6)
    months = (e_year * 12 + e_month) - (int(sy) * 12 + s_month)
    return max(months, 1)


def extract_experience(section: str, full_text: str) -> tuple[list[str], float]:
    entries = []
    for line in section.split("\n"):
        clean = line.strip(" -")
        if clean and len(clean) < 160 and (DATE_RANGE_RE.search(clean) or ROLE_RE.search(clean)) \
                and not clean.lower().startswith(("responsible", "worked on")):
            entries.append(clean)
    entries = list(dict.fromkeys(entries))[:8]
    total_months = 0
    for m in DATE_RANGE_RE.finditer(section):
        try:
            total_months += _months_between(m.group(1), m.group(2), m.group(3), m.group(4))
        except ValueError:
            continue
    years = round(min(total_months, 480) / 12, 1)
    explicit = [int(x) for x in YEARS_RE.findall(full_text)]
    if explicit:
        years = max(years, float(min(max(explicit), 40)))
    return entries, years


def extract_projects(section: str) -> list[str]:
    """Project titles from the Projects section.

    Titles are short non-bullet lines (bullets describe the project). If every
    line is a bullet, the bullets themselves are used as titles.
    """
    lines = [l.strip() for l in (section or "").split("\n") if l.strip()]
    if not lines:
        return []
    non_bullets = [l for l in lines if not l.startswith("- ")]
    candidates = non_bullets or [l[2:].strip() for l in lines]
    titles = [c for c in candidates if len(c) <= 110 and not (len(c) > 60 and c.endswith("."))]
    if not titles:
        titles = [c[:80] for c in candidates[:3]]
    return list(dict.fromkeys(titles))[:8]


def extract_certifications(section: str, full_text: str) -> list[str]:
    certs = []
    for line in section.split("\n"):
        line = line.strip(" -")
        if 4 < len(line) < 140:
            certs.append(line)
    for m in CERT_RE.finditer(full_text):
        piece = m.group(0).strip()
        if piece and not any(piece.lower() in c.lower() for c in certs):
            certs.append(piece[:80])
    return list(dict.fromkeys(certs))[:8]


# ----------------------------------------------------------------- scores
def completeness_score(p: ResumeProfile) -> tuple[float, dict]:
    """Transparent completeness: sum of weighted checks (max 100)."""
    c = p.contact
    present = set(p.sections_present)
    b = {}
    contact_pts = (7 if c.get("email") else 0) + (5 if c.get("phone") else 0) + (3 if (c.get("linkedin") or c.get("github")) else 0)
    b["contact"] = contact_pts / 15 * COMPLETENESS_WEIGHTS["contact"]
    b["summary"] = COMPLETENESS_WEIGHTS["summary"] if "summary" in present else 0
    b["education"] = COMPLETENESS_WEIGHTS["education"] if ("education" in present) else 0
    n_sk = len(p.skills)
    b["skills"] = COMPLETENESS_WEIGHTS["skills"] * min(n_sk, 5) / 5 if n_sk else 0
    b["experience"] = COMPLETENESS_WEIGHTS["experience"] if ("experience" in present) else 0
    b["projects"] = COMPLETENESS_WEIGHTS["projects"] if p.projects else 0
    b["certifications"] = COMPLETENESS_WEIGHTS["certifications"] if p.certifications else 0
    b["achievements"] = COMPLETENESS_WEIGHTS["achievements"] if "achievements" in present else 0
    b = {k: round(v, 1) for k, v in b.items()}
    return round(sum(b.values()), 1), b


def quality_score(p: ResumeProfile) -> tuple[float, dict]:
    """Transparent quality score (max 100) made of eight small checks."""
    text = p.raw_text
    wc = p.word_count
    b = {}
    # 1. length (15)
    if 250 <= wc <= 800:
        b["Length"] = 15
    elif 150 <= wc < 250 or 800 < wc <= 1100:
        b["Length"] = 10
    elif 80 <= wc < 150:
        b["Length"] = 5
    else:
        b["Length"] = 2 if wc else 0
    # 2. skill richness (20)
    n_tech = len(p.technical_skills)
    b["Skill richness"] = 20 * min(n_tech, 12) / 12
    # 3. skill breadth (10)
    cats = {i["category"] for s, i in p.skills.items() if i["category"] in TECHNICAL_CATEGORIES}
    b["Skill breadth"] = 10 * min(len(cats), 4) / 4
    # 4. action verbs (15)
    verbs = {t for t in tokenize(text) if t in ACTION_VERBS}
    b["Action verbs"] = 15 * min(len(verbs), 8) / 8
    # 5. quantified impact (15)
    metrics = re.findall(
        r"\b\d+(?:[.,]\d+)?\s?(?:%|percent|x\b|k\b|\+|users|records|models|projects|samples|rows|students|requests|ms\b|"
        r"hours|accuracy|datasets|features|clients|customers)", text, re.I)
    b["Quantified results"] = 15 * min(len(metrics), 5) / 5
    # 6. readability (10)
    avg = avg_sentence_length(text)
    if 6 <= avg <= 22:
        b["Readability"] = 10
    elif 3 <= avg < 6 or 22 < avg <= 30:
        b["Readability"] = 6
    else:
        b["Readability"] = 2 if avg else 0
    # 7. contact & links (10)
    c = p.contact
    b["Contact & links"] = (4 if c.get("email") else 0) + (3 if c.get("phone") else 0) + (3 if (c.get("linkedin") or c.get("github")) else 0)
    # 8. completeness (5)
    b["Completeness"] = 5 * p.completeness / 100
    b = {k: round(v, 1) for k, v in b.items()}
    return round(sum(b.values()), 1), b


# ------------------------------------------------------------------ main
def parse_resume_text(text: str, filename: str = "pasted_text", page_count: int = 1) -> ResumeProfile:
    """Turn resume text into a fully analysed ResumeProfile."""
    text = clean_text(text)
    header, sections = split_sections(text)
    p = ResumeProfile(filename=filename, raw_text=text, page_count=page_count, word_count=word_count(text))
    p.contact = extract_contact(text, header)
    p.sections_found = list(sections)
    p.skills = extract_skills(text)

    p.education, p.highest_degree, p.gpa = extract_education(sections.get("education", ""), text)
    exp_section = sections.get("experience", "")
    p.experience_entries, p.experience_years = extract_experience(exp_section, text)
    p.projects = extract_projects(sections.get("projects", ""))
    p.certifications = extract_certifications(sections.get("certifications", ""), text)
    p.section_text = {k: v[:1500] for k, v in sections.items()}

    present = set(p.sections_found)
    if p.education and DEGREE_RE.search(text):
        present.add("education")
    if p.experience_entries and (exp_section or p.experience_years):
        present.add("experience")
    if p.projects:
        present.add("projects")
    if p.certifications:
        present.add("certifications")
    p.sections_present = [s for s in RECOMMENDED_SECTIONS if s in present]
    p.missing_sections = [s for s in RECOMMENDED_SECTIONS if s not in present]

    skill_words = {w for s in p.skills for w in tokenize(s)}
    p.keywords = top_keywords(text, n=15, exclude=skill_words)
    p.completeness, p.completeness_breakdown = completeness_score(p)
    p.quality, p.quality_breakdown = quality_score(p)
    return p


def parse_resume_pdf(data: bytes, filename: str = "resume.pdf") -> ResumeProfile:
    text, pages = extract_text_from_pdf(data)
    return parse_resume_text(text, filename=filename, page_count=pages)
