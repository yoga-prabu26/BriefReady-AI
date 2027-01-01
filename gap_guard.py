"""Conservative website-specific review prompts. These are heuristics, not claims."""
import re
from schemas import AnalysisDraft, Candidate, Message, AnalysisResult

# Only check for unmentioned decisions; a keyword is not proof that a decision is resolved.
FIELDS = [
    ("Page scope", "Scope", r"\b(pages?|home\s*,|checkout|landing page)\b", r"\b(page|pages|sitemap)\b", "Which pages and sections are in scope?", "High"),
    ("Content ownership", "Responsibility", r"\b(content|photos?|images?|copywriting|text|assets|logo)\b", r"\b(content|photos?|images?|assets|copywriting)\b", "Who will provide the text, images and other content?", "High"),
    ("Acceptance criteria", "Quality", r"\b(acceptance criteria|definition of done|before (?:final )?approval|before sign[- ]?off|before delivery)\b", r"\b(acceptance|definition of done|sign[- ]?off)\b", "What must work before the client approves the project?", "High"),
    ("Budget", "Budget", r"\b(budget|price|cost|rupees|inr|usd)\b|[₹$€£]", r"\b(budget|price|cost)\b", "What budget or price range has the client approved?", "Medium"),
    ("Delivery date", "Timeline", r"\b(deadline|launch|delivery date|within \d+|by \d+|by (?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)|asap|quickly)\b", r"\b(deadline|timeline|launch|delivery date)\b", "What is the expected delivery or launch date?", "High"),
]
VAGUE = [
    ("Performance target", r"\b(fast|quick loading|high performance)\b", r"\b(?:\d+(?:\.\d+)?\s*(?:seconds?|ms|milliseconds?)|lighthouse|web vitals)\b", "What measurable page speed or performance target should we meet?"),
    ("Usability criteria", r"\b(user[- ]friendly|easy to use|intuitive)\b", r"\b(usability test|task completion|accessibility standard|wcag)\b", "Which tasks or usability checks define an easy-to-use site?"),
    ("Design direction", r"\b(modern|sleek|beautiful)\b", r"\b(reference design|design reference|color palette|colour palette|blue-and-white|minimal cream-and-brown|brand guidelines)\b", "Which visual style or reference designs should we follow?"),
]

def augment_review(draft: AnalysisDraft, messages: list[Message], previous: AnalysisResult | None = None) -> AnalysisDraft:
    if not messages:
        return draft
    original = messages[0].text
    if not re.search(r"\b(website|web site|online store|e-commerce|ecommerce|landing page|web app)\b", original, re.I):
        return draft
    result = draft.model_copy(deep=True)
    all_text = "\n".join(m.text for m in messages)
    old_rows = previous.requirements if previous else []
    def match(pattern, rows):
        return next((r for r in rows if re.search(pattern, r.title+" "+r.category, re.I)), None)
    for title, category, cue, name, question, priority in FIELDS:
        if re.search(cue, all_text,re.I) or match(name,result.requirements):
            continue
        prior = match(name,old_rows)
        result.requirements.append(Candidate(title=title,category=category,status="Missing",
            description="A common website decision was not detected in the supplied messages. Review whether it applies.",
            question=question,priority=priority,previous_id=prior.id if prior else ""))
    for title, vague, resolved, question in VAGUE:
        if re.search(resolved,all_text,re.I):
            continue
        found = next(((m,re.search(vague,m.text,re.I)) for m in reversed(messages) if re.search(vague,m.text,re.I)),None)
        if not found:
            continue
        msg,hit=found
        # Avoid duplicates when the AI itself already asked about the same vague phrase.
        if any(r.status=="Unclear" and re.search(vague,r.evidence,re.I) for r in result.requirements):
            continue
        existing=next((r for r in result.requirements if r.status=="Confirmed" and
            re.search(vague,r.evidence,re.I) and re.search(r"\b(performance|speed|usability|design|style)\b",r.title,re.I)),None)
        if existing:
            existing.status="Unclear"
            existing.question=question
            existing.description="The desired quality is stated, but the target or definition remains vague."
            continue
        prior=next((r for r in old_rows if r.title==title),None)
        result.requirements.append(Candidate(title=title,category="Quality",status="Unclear",
           description="A vague quality term was detected; confirm the intended meaning.",
           evidence=hit.group(0),source_id=msg.id,question=question,priority="Medium",
           previous_id=prior.id if prior else ""))
    return result
