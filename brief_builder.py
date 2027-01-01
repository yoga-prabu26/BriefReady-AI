from io import BytesIO
from xml.sax.saxutils import escape
from schemas import AnalysisResult
from proof_checker import readiness

def ordered_questions(result):
    priority = {"High":0, "Medium":1, "Low":2}
    return sorted((r for r in result.requirements if r.status != "Confirmed"),
                  key=lambda r: (priority[r.priority], not r.conflict))

def build_questions(result):
    return "\n".join(f"{i}. {r.question}" for i,r in enumerate(ordered_questions(result),1))

def confirmed_rows(result):
    return [r for r in result.requirements if r.status == "Confirmed" and r.verified]

def section_of(r):
    import re
    label=(r.title+" "+r.category).casefold()
    if re.search(r"budget|price|cost|payment terms",label): return "BUDGET & COMMERCIAL TERMS"
    if re.search(r"deadline|timeline|launch date|schedule|delivery date",label): return "TIMELINE"
    if re.search(r"ownership|responsibility|assets|asset provision|content provision",label): return "CLIENT RESPONSIBILITIES"
    if re.search(r"exclusion|excluded|constraint|restriction",label) or re.search(r"\b(do not|no customer login|must not)\b",r.evidence,re.I): return "CONSTRAINTS & EXCLUSIONS"
    if re.search(r"acceptance|quality|performance|usability|responsive|design",label): return "DESIGN & ACCEPTANCE"
    return "SCOPE & DELIVERABLES"

def checklist_rows(result):
    return [r for r in confirmed_rows(result) if section_of(r) == "SCOPE & DELIVERABLES"]

def build_checklist(result):
    return "\n".join(f"[ ] {r.title} (review against {r.source_id})" for r in checklist_rows(result)) or "No confirmed deliverable candidates yet."

def build_brief(result: AnalysisResult) -> str:
    lines = ["PROJECT BRIEF", "Draft for human review | Proof or Ask",
             f"Working label: {result.project_name}"]
    sections = ["SCOPE & DELIVERABLES", "DESIGN & ACCEPTANCE", "CLIENT RESPONSIBILITIES",
                "BUDGET & COMMERCIAL TERMS", "TIMELINE", "CONSTRAINTS & EXCLUSIONS"]
    seen=set()
    for section in sections:
        rows=[]
        for r in confirmed_rows(result):
            key=(r.source_id,r.evidence)
            if section_of(r)==section and key not in seen:
                seen.add(key)
                rows.append(f"- {r.evidence} [{r.source_id}]")
        if rows:
            lines += ["", section, *rows]
    if not seen:
        lines += ["", "CONFIRMED SCOPE", "To be confirmed"]
    lines += ["", "OPEN DECISIONS & CLIENT QUESTIONS"]
    lines.extend([f"- [{r.priority}] {r.title}: To be confirmed. {r.question}" for r in ordered_questions(result)] or ["No open items detected; verify with client."])
    lines += ["", "DELIVERABLES CHECKLIST (review labels)", build_checklist(result),
              "", "Exact quotation matching does not prove semantic accuracy. Review all items before approval."]
    return "\n".join(lines)

def export_pdf(brief: str) -> bytes:
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from pathlib import Path
    import reportlab
    # Bundled Vera supports common Latin text. Missing scripts may render poorly.
    font_path = next((p for p in [
        Path("C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
        Path(reportlab.__file__).parent / "fonts" / "Vera.ttf"] if p.exists()),
        Path(reportlab.__file__).parent / "fonts" / "Vera.ttf")
    font = "Helvetica"
    if font_path.exists():
        pdfmetrics.registerFont(TTFont("BriefReadyVera", str(font_path)))
        font = "BriefReadyVera"
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=48, rightMargin=48,
                             topMargin=82, bottomMargin=54, title="BriefReady | Project brief")
    styles = getSampleStyleSheet()
    body = ParagraphStyle("BRBody", parent=styles["BodyText"], fontName=font,
                          fontSize=10, leading=13.5, textColor=colors.HexColor("#202522"),
                          spaceAfter=3, splitLongWords=True)
    heading = ParagraphStyle("BRHeading", parent=body, fontSize=12, leading=16,
                             textColor=colors.HexColor("#435B35"), spaceBefore=7,
                             spaceAfter=6, keepWithNext=True)
    title_style = ParagraphStyle("BRTitle", parent=body, fontSize=19, leading=24,
                               textColor=colors.HexColor("#202522"), spaceAfter=7, keepWithNext=True)
    bullet_style = ParagraphStyle("BRBullet", parent=body, leftIndent=9, firstLineIndent=-9, spaceAfter=4)
    story = []
    for index,line in enumerate(brief.splitlines()):
        if not line.strip():
            story.append(Spacer(1, 3))
        else:
            is_heading = (line.isupper() or line.startswith("DELIVERABLES CHECKLIST")) and len(line) < 110 and not line.startswith(("-","["))
            style=title_style if index==0 else heading if is_heading else bullet_style if line.startswith(("-", "[ ]")) else body
            story.append(Paragraph(escape(line),style))
    def page(canvas, doc):
        w,h = A4
        from reportlab.lib.utils import ImageReader
        logo = Path(__file__).parent / "frontend" / "public" / "brand-lockup.png"
        canvas.setFillColor(colors.HexColor("#F5F7F1"))
        canvas.rect(0,h-60,w,60,fill=1,stroke=0)
        if logo.exists():
            canvas.drawImage(ImageReader(str(logo)),40,h-59,width=162,height=54,mask="auto")
        else:
            canvas.setFillColor(colors.HexColor("#202522"))
            canvas.setFont("Helvetica-Bold",12)
            canvas.drawString(48,h-34,"BriefReady AI")
        canvas.setFillColor(colors.HexColor("#202522"))
        canvas.setFont("Helvetica-Bold",10)
        canvas.drawRightString(w-48,h-33,"CLIENT REVIEW")
        canvas.setFillColor(colors.HexColor("#D5F84C"))
        canvas.rect(48,h-63,w-96,3,fill=1,stroke=0)
        canvas.setFillColor(colors.HexColor("#64748b"))
        canvas.setFont("Helvetica",9)
        canvas.drawString(48,30,"Draft for client review")
        canvas.drawRightString(w-48,30,f"Page {doc.page}")
    doc.build(story or [Paragraph("Project brief",body)], onFirstPage=page, onLaterPages=page)
    return buf.getvalue()
