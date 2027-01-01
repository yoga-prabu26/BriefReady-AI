from uuid import uuid4
from schemas import AnalysisDraft, AnalysisResult, Message, Requirement

def verify_evidence(source: str, quote: str) -> bool:
    return bool(quote and quote.strip() and quote in source)

def locate_evidence(source: str, quote: str) -> dict:
    start = source.find(quote) if verify_evidence(source, quote) else -1
    return {"verified": start >= 0, "start": start,
            "end": start + len(quote) if start >= 0 else -1}

def validate_draft(draft: AnalysisDraft, messages: list[Message],
                   previous: AnalysisResult | None = None) -> AnalysisResult:
    sources = {m.id: m.text for m in messages}
    prior = {r.id: r for r in previous.requirements} if previous else {}
    seen, rows, warnings = set(), [], []
    signatures = set()
    for c in draft.requirements:
        old = prior.get(c.previous_id)
        if old and old.id in seen:
            warnings.append("A duplicate revision was ignored.")
            continue
        data = c.model_dump()
        if c.status == "Missing":
            data.update(evidence="", source_id="")
        proof = locate_evidence(sources.get(data["source_id"], ""), data["evidence"])
        r = Requirement(**data, **proof, id=old.id if old else uuid4().hex[:12])
        if r.conflict:
            r.status = "Unclear"
        if r.status == "Confirmed" and not r.verified:
            r.status = "Unclear"
            r.description = "The proposed requirement has no matching source quotation."
            r.validation_note = "Unsupported claim rejected."
        if r.status == "Unclear" and not r.verified:
            r.evidence, r.source_id = "", ""
            r.validation_note = r.validation_note or "No exact quotation available; review manually."
        if old and old.status != "Confirmed" and r.status == "Confirmed":
            if not r.verified or r.source_id != messages[-1].id:
                r = old.model_copy(deep=True)
                r.validation_note = "Still open: no matching evidence from the latest reply."
        if r.status != "Confirmed" and not r.question.strip():
            r.question = f"Could you clarify {r.title}?"
        if r.status == "Confirmed":
            r.question = ""
        sig = (r.title.strip().casefold(), r.status, r.source_id, r.evidence)
        if not old and sig in signatures:
            continue
        signatures.add(sig)
        if old:
            seen.add(old.id)
        rows.append(r)
    # Never silently discard unresolved decisions or prior requirements.
    for key, old in prior.items():
        if key not in seen:
            if old.status == "Confirmed":
                # The revised model did not re-review this requirement.
                retained = old.model_copy(update={"status": "Unclear",
                    "question": f"Does the previous requirement still apply: {old.title}?",
                    "validation_note": "Not reviewed in latest revision; reconfirm."})
            else:
                retained = old.model_copy(deep=True)
            rows.append(retained)
            warnings.append("A prior requirement was retained for review.")
    if not rows:
        raise ValueError("No requirements were returned. Try a more specific request.")
    baseline = previous.baseline_open if previous else [r.id for r in rows if r.status != "Confirmed"]
    return AnalysisResult(project_name=draft.project_name or "Project brief",
        requirements=rows, baseline_open=baseline, warnings=list(dict.fromkeys(warnings)))

def readiness(result: AnalysisResult) -> dict:
    rows = result.requirements
    confirmed = sum(r.status == "Confirmed" and r.verified for r in rows)
    open_items = [r for r in rows if r.status != "Confirmed" or not r.verified]
    closed = sum(r.id in result.baseline_open and r.status == "Confirmed" and r.verified for r in rows)
    return {"confirmed": confirmed, "unclear":sum(r.status=="Unclear" for r in rows),
            "missing":sum(r.status=="Missing" for r in rows),
            "conflicts":sum(r.conflict for r in open_items),
            "blockers":sum(r.priority=="High" for r in open_items),
            "ratio":round(100*confirmed/len(rows)) if rows else 0,
            "closed":closed, "baseline":len(result.baseline_open)}
