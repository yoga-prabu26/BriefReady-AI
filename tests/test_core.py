import json
from types import SimpleNamespace
import pytest
from schemas import Message, Candidate, AnalysisDraft
from proof_checker import locate_evidence, validate_draft, readiness
from brief_builder import build_brief, build_questions, export_pdf
from demos import example, demo_update
from agents import analyze_messages

def candidate(**kw):
    data=dict(title="Deadline",description="Expected deadline",category="Timeline",
              status="Confirmed",evidence="within 10 days",source_id="M1")
    data.update(kw)
    return Candidate(**data)

def draft(*items):
    return AnalysisDraft(project_name="Test project",requirements=list(items))

def test_exact_offsets():
    source="Build within 10 days."
    p=locate_evidence(source,"within 10 days")
    assert p["verified"] and source[p["start"]:p["end"]]=="within 10 days"

@pytest.mark.parametrize("quote",[""," ","Within 10 days","within 11 days","budget $500"])
def test_wrong_evidence(quote):
    assert not locate_evidence("within 10 days",quote)["verified"]

def test_wrong_source_rejects_claim():
    r=validate_draft(draft(candidate(source_id="M2")),[Message(id="M1",text="within 10 days")])
    assert r.requirements[0].status=="Unclear"
    assert not r.requirements[0].verified

def test_missing_clears_evidence():
    r=validate_draft(draft(candidate(status="Missing")),[Message(id="M1",text="within 10 days")])
    assert r.requirements[0].evidence=="" and r.requirements[0].question

def test_conflict_cannot_be_confirmed():
    r=validate_draft(draft(candidate(conflict=True)),[Message(id="M1",text="within 10 days")])
    assert r.requirements[0].status=="Unclear" and readiness(r)["conflicts"]==1

def test_brief_does_not_use_ai_paraphrase():
    r=validate_draft(draft(candidate(description="Budget is $50,000")), [Message(id="M1",text="within 10 days")])
    brief=build_brief(r)
    assert "$50,000" not in brief and "within 10 days" in brief

def test_demo_progress_and_retained_gap():
    messages,r=example()
    assert readiness(r)["baseline"]==5
    msgs,new=demo_update(messages,r)
    assert readiness(new)["closed"]==4
    assert readiness(new)["baseline"]==5
    assert len(msgs)==2 and len(new.requirements)==len(r.requirements)
    assert any(x.title=="Acceptance criteria" and x.status=="Missing" for x in new.requirements)

def test_no_resolution_from_old_quote():
    msgs=[Message(id="M1",text="Build within 10 days")]
    old=validate_draft(draft(candidate(status="Unclear")),msgs)
    msgs.append(Message(id="M2",text="Thanks"))
    new=validate_draft(draft(candidate(previous_id=old.requirements[0].id)),msgs,old)
    assert new.requirements[0].status=="Unclear" and readiness(new)["closed"]==0

def test_unmatched_old_items_preserved():
    msgs,old=example()
    msgs.append(Message(id="M2",text="Thanks"))
    r=validate_draft(draft(candidate(status="Missing")),msgs,old)
    assert {x.id for x in old.requirements}.issubset({x.id for x in r.requirements})

def test_pdf():
    _,r=example()
    pdf=export_pdf(build_brief(r))
    assert pdf.startswith(b"%PDF") and b"%%EOF" in pdf
    assert len(pdf)>1000

def test_prioritized_questions():
    _,r=example()
    assert build_questions(r).startswith("1. Which pages")

class MockModels:
    def __init__(self,responses):
        self.responses=iter(responses)
        self.calls=[]
    def generate_content(self,**kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(text=next(self.responses))

def test_two_real_stage_calls_with_mock_provider():
    data=draft(candidate()).model_dump_json()
    model=MockModels([data,data])
    stages=[]
    result=analyze_messages([Message(id="M1",text="within 10 days")],client=SimpleNamespace(models=model),on_stage=stages.append)
    assert len(model.calls)==2 and len(stages)==3
    assert model.calls[0]["config"].system_instruction != model.calls[1]["config"].system_instruction
    assert result.requirements[0].verified

def test_invalid_json_retry():
    data=draft(candidate()).model_dump_json()
    model=MockModels(["not json",data,data])
    result=analyze_messages([Message(id="M1",text="within 10 days")],client=SimpleNamespace(models=model))
    assert len(model.calls)==3 and result.requirements[0].verified

def test_invalid_input():
    with pytest.raises(ValueError):
        analyze_messages([Message(id="M1",text=" ")])
