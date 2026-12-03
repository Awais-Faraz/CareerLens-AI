"""Create PDF versions of the sample resumes (run once; PDFs are already included).

    python scripts/generate_sample_pdfs.py
"""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

SECTIONS = {"Summary", "Professional Summary", "Objective", "Education", "Skills", "Technical Skills", "Experience",
            "Projects", "Certifications", "Achievements"}
folder = Path(__file__).resolve().parent.parent / "data" / "sample_resumes"
ss = getSampleStyleSheet()
name_style = ParagraphStyle("n", parent=ss["Title"], fontSize=20, alignment=0)
head = ParagraphStyle("h", parent=ss["Heading2"], fontSize=12, spaceBefore=10, spaceAfter=3)
body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=10, leading=13)

for txt in sorted(folder.glob("*.txt")):
    lines = txt.read_text(encoding="utf-8").splitlines()
    story = [Paragraph(escape(lines[0]), name_style)]
    for line in lines[1:]:
        if not line.strip():
            story.append(Spacer(1, 3))
        elif line.strip() in SECTIONS:
            story.append(Paragraph(escape(line.strip()), head))
        elif line.startswith("- "):
            story.append(Paragraph("&bull; " + escape(line[2:]), body))
        else:
            story.append(Paragraph(escape(line), body))
    out = txt.with_suffix(".pdf")
    SimpleDocTemplate(str(out), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=14 * mm, bottomMargin=14 * mm).build(story)
    print("created", out.name)
