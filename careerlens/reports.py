"""Downloadable reports (PDF and CSV) built with ReportLab and the csv module."""
from __future__ import annotations

import csv
import datetime as dt
import io
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from .config import APP_NAME, ATS_DISCLAIMER


def _latin(text) -> str:
    """The built-in PDF fonts only support Latin-1; replace anything else."""
    return str(text if text is not None else "").encode("latin-1", "replace").decode("latin-1")


def _p(text, style) -> Paragraph:
    return Paragraph(escape(_latin(text)), style)


def build_report_data(profile, career: str, gap=None, match=None, job_title: str = "", roadmap=None,
                      ats=None, demo: bool = False) -> dict:
    return dict(profile=profile, career=career, gap=gap, match=match, job_title=job_title, roadmap=roadmap, ats=ats, demo=demo,
                generated=dt.datetime.now().strftime("%Y-%m-%d %H:%M"))


def report_csv(data: dict) -> bytes:
    """One CSV file with labelled sections (opens fine in Excel)."""
    buf = io.StringIO()
    w = csv.writer(buf)
    p = data["profile"]
    w.writerow(["CareerLens AI report", data["generated"]])
    w.writerow(["Resume", p.filename]); w.writerow(["Target career", data["career"]])
    w.writerow(["Completeness score", p.completeness]); w.writerow(["Quality score", p.quality])
    if data.get("demo"):
        w.writerow(["Note", "This report uses DEMO sample data"])
    w.writerow([])
    w.writerow(["SKILLS"]); w.writerow(["Skill", "Category", "Mentions"])
    for s, i in p.skills.items():
        w.writerow([s, i["category"], i["mentions"]])
    gap = data.get("gap")
    if gap:
        w.writerow([]); w.writerow(["CAREER READINESS", gap.readiness])
        w.writerow(["SKILL GAPS"]); w.writerow(["Order", "Skill", "Priority", "Importance", "Est. hours", "Est. weeks"])
        for g in gap.missing:
            w.writerow([g.order, g.skill, g.priority, g.importance, g.hours, g.weeks])
    m = data.get("match")
    if m:
        w.writerow([]); w.writerow(["JOB MATCH", data.get("job_title", ""), m.overall])
        w.writerow(["Component", "Score %", "Weight %", "Points"])
        for b in m.breakdown:
            w.writerow([b["component"], b["score"], b["weight"], b["points"]])
        w.writerow(["Missing required skills", "; ".join(m.missing_required)])
        w.writerow(["Matching skills", "; ".join(m.matching_skills)])
    rm = data.get("roadmap")
    if rm:
        w.writerow([]); w.writerow(["ROADMAP", rm.career, f"{rm.total_weeks} weeks at {rm.weekly_hours} h/week"])
        w.writerow(["Phase", "Skills", "Hours", "Weeks"])
        for ph in rm.phases:
            w.writerow([f"{ph['index']}. {ph['name']}", "; ".join(ph["skills"]), ph["hours"], ph["weeks"]])
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


def report_pdf(data: dict) -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                            title="CareerLens AI report", author=APP_NAME)
    ss = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=20, textColor=colors.HexColor("#1B2A49"), spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=13, textColor=colors.HexColor("#2D5BFF"), spaceBefore=12, spaceAfter=4)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=13)
    small = ParagraphStyle("s", parent=body, fontSize=8, textColor=colors.HexColor("#555555"))

    def table(rows, widths=None):
        t = Table([[_p(c, body) for c in r] for r in rows], colWidths=widths, repeatRows=1)
        t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8EEFF")),
                               ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#C9D3EA")),
                               ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
        return t

    p = data["profile"]
    s = [_p(f"{APP_NAME} - Career Report", h1), _p(f"Generated {data['generated']}  |  Resume: {p.filename}  |  Target career: {data['career']}", small)]
    if data.get("demo"):
        s.append(_p("DEMO: this report was generated from sample data, not a real person.", small))
    s += [Spacer(1, 6), _p("Resume analysis", h2),
          table([["Metric", "Value"], ["Completeness score", f"{p.completeness:.0f} / 100"], ["Quality score", f"{p.quality:.0f} / 100"],
                 ["Words / pages", f"{p.word_count} / {p.page_count}"], ["Highest degree detected", p.highest_degree or "Not detected"],
                 ["Experience (estimated years)", f"{p.experience_years}"], ["Projects detected", str(len(p.projects))],
                 ["Missing sections", ", ".join(p.missing_sections) or "None"]], [60 * mm, 110 * mm])]
    s += [_p("Skills detected", h2)]
    by_cat: dict[str, list[str]] = {}
    for sk, info in p.skills.items():
        by_cat.setdefault(info["category"], []).append(sk)
    s.append(table([["Category", "Skills"]] + [[c, ", ".join(v)] for c, v in by_cat.items()] if by_cat else [["Category", "Skills"], ["-", "No skills detected"]], [50 * mm, 120 * mm]))
    gap = data.get("gap")
    if gap:
        s += [_p("Career readiness", h2), _p(f"Readiness for {data['career']}: {gap.readiness:.0f} / 100 (skill coverage {gap.coverage:.0f}%). "
                                             f"Estimated learning time for missing skills: about {gap.total_hours} hours ({gap.total_weeks} weeks at {gap.weekly_hours} h/week).", body)]
        s.append(table([["Order", "Missing skill", "Priority", "Est. hours"]] + [[g.order, g.skill, g.priority, g.hours] for g in gap.missing[:25]]
                       if gap.missing else [["Order", "Missing skill", "Priority", "Est. hours"], ["-", "No missing skills", "-", "-"]],
                       [18 * mm, 80 * mm, 32 * mm, 30 * mm]))
    m = data.get("match")
    if m:
        s += [_p(f"Job match: {data.get('job_title') or 'selected job'}", h2), _p(f"Overall match {m.overall:.0f}% ({m.label}). {m.explanation}", body), Spacer(1, 4),
              table([["Component", "Score %", "Weight %", "Points"]] + [[b["component"], b["score"], b["weight"], b["points"]] for b in m.breakdown],
                    [75 * mm, 30 * mm, 30 * mm, 30 * mm]),
              Spacer(1, 4), _p("Missing required skills: " + (", ".join(m.missing_required) or "none"), body),
              _p("Matching skills: " + (", ".join(m.matching_skills) or "none"), body)]
    rm = data.get("roadmap")
    if rm:
        s += [_p("Recommended roadmap", h2), _p(f"{rm.career} ({rm.level}), about {rm.total_weeks} weeks at {rm.weekly_hours} hours per week.", body)]
        s.append(table([["Phase", "Skills / focus", "Weeks"]] + [[f"{ph['index']}. {ph['name']}", ", ".join(ph["skills"]) or (ph["project"].get("title", "") if ph.get("project") else "-"), ph["weeks"]] for ph in rm.phases],
                       [55 * mm, 95 * mm, 20 * mm]))
    ats = data.get("ats")
    if ats:
        s += [_p("ATS-style check", h2), _p(f"Score {ats.score:.0f} / 100. {ATS_DISCLAIMER}", body)]
    s += [Spacer(1, 10), _p("Scores come from transparent rule-based and TF-IDF calculations. They are guidance for learning, not hiring decisions.", small)]
    doc.build(s)
    return buf.getvalue()
