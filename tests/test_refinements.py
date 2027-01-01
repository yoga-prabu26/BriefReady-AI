from gap_guard import augment_review
from schemas import AnalysisDraft, Candidate, Message
from proof_checker import validate_draft
from brief_builder import build_brief, checklist_rows, export_pdf

def test_gap_guard_and_ambiguity():
    messages=[Message(id="M1",text="Build a modern website. Make it fast and user-friendly.")]
    draft=AnalysisDraft(project_name="Website",requirements=[
        Candidate(title="Performance",description="Fast site",category="Quality",status="Confirmed",
                  evidence="Make it fast and user-friendly.",source_id="M1")])
    result=validate_draft(augment_review(draft,messages),messages)
    assert any(r.title=="Acceptance criteria" and r.status=="Missing" for r in result.requirements)
    assert any(r.title=="Performance" and r.status=="Unclear" for r in result.requirements)
    assert any(r.title=="Page scope" and r.status=="Missing" for r in result.requirements)

def test_gap_guard_no_website_no_change():
    d=AnalysisDraft(project_name="Budget",requirements=[])
    assert augment_review(d,[Message(id="M1",text="Create a video")])==d

def test_deduplicated_brief_and_excluded_budget_from_checklist():
    msg=Message(id="M1",text="Build a site and a contact form. Budget ₹25000.")
    candidates=[Candidate(title=t,description=t,category=c,status="Confirmed",evidence=q,source_id="M1")
       for t,c,q in [("Website","Scope","Build a site and a contact form."),("Contact form","Features","Build a site and a contact form."),("Budget","Budget","Budget ₹25000.")]]
    result=validate_draft(AnalysisDraft(project_name="Website",requirements=candidates),[msg])
    brief=build_brief(result)
    assert brief.count("Build a site and a contact form.")==1
    assert "BUDGET & COMMERCIAL TERMS" in brief
    assert all(r.title!="Budget" for r in checklist_rows(result))
    assert export_pdf(brief).startswith(b"%PDF")

def test_explicit_palette_reply_suppresses_redundant_design_heuristic():
    messages=[Message(id="M1",text="Build a modern website. Make it fast."),
              Message(id="M2",text="Use a minimal cream-and-dark-green design. Pages should load within 3 seconds.")]
    candidates=[Candidate(title="Design quality",description="Approved palette",category="Design",
                  status="Confirmed",evidence="Use a minimal cream-and-dark-green design.",source_id="M2")]
    revised=augment_review(AnalysisDraft(project_name="Website",requirements=candidates),messages)
    assert not any(r.title=="Design direction" for r in revised.requirements)
    assert not any(r.title=="Performance target" for r in revised.requirements)

def test_vague_timing_and_simple_scope_prompt_without_confirming():
    messages=[Message(id="M1",text="Build a simple website ASAP.")]
    revised=augment_review(AnalysisDraft(project_name="Website"),messages)
    assert any(r.title=="Delivery timing" and r.status=="Unclear" for r in revised.requirements)
    assert any(r.title=="Simple scope" and r.status=="Unclear" for r in revised.requirements)

def test_no_repeat_when_model_asks_about_timing():
    messages=[Message(id="M1",text="Build a website quickly.")]
    candidates=[Candidate(title="Deadline",description="Vague delivery timing",category="Timeline",status="Unclear",evidence="quickly",source_id="M1",question="When is the launch date?")]
    revised=augment_review(AnalysisDraft(project_name="Website",requirements=candidates),messages)
    assert not any(r.title=="Delivery timing" for r in revised.requirements)
