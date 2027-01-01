from schemas import AnalysisDraft, Candidate, Message
from proof_checker import validate_draft

SCENARIOS = {
    "Bakery website": "Build a modern website for my bakery within 10 days. Customers should be able to view our products and contact us.",
    "Online store": "We need a simple online store with 50 products and UPI payments. Launch by 20 January. We can provide product photos. No customer login is needed. Keep the budget reasonable.",
    "Conflicting launch dates": "Build an appointment booking site. Launch by 10 January. Actually the launch date must be 25 January. Please do not add online payments. A modern design is preferred.",
    "Mobile app scope": "Create a fitness tracking app for Android. Users must log workouts. Maybe add social sharing later. We will supply the logo. Make it quick and easy to use."
}
DEMO_REPLY = "Use a minimal cream-and-brown design. Include Home, Products and Contact pages. We will provide product photos and text. Customers should contact us by WhatsApp."

def example():
    source = SCENARIOS["Bakery website"]
    items = [
        Candidate(title="Website",description="A website for the bakery.",category="Scope",status="Confirmed",evidence="Build a modern website for my bakery",source_id="M1"),
        Candidate(title="Deadline",description="Ten-day delivery window.",category="Timeline",status="Confirmed",evidence="within 10 days",source_id="M1",priority="High"),
        Candidate(title="Product display",description="Customers can view products.",category="Features",status="Confirmed",evidence="Customers should be able to view our products",source_id="M1"),
        Candidate(title="Customer contact",description="Customers can contact the bakery.",category="Features",status="Confirmed",evidence="and contact us",source_id="M1"),
        Candidate(title="Design direction",description="Modern is subjective.",category="Design",status="Unclear",evidence="modern",source_id="M1",question="Which style or reference designs do you prefer?"),
        Candidate(title="Page scope",description="Pages not specified.",category="Scope",status="Missing",question="Which pages should be included?",priority="High"),
        Candidate(title="Content ownership",description="No content owner specified.",category="Responsibility",status="Missing",question="Who provides product photos and text?",priority="High"),
        Candidate(title="Contact channel",description="The contact method is unspecified.",category="Features",status="Unclear",evidence="and contact us",source_id="M1",question="How should customers contact you?"),
        Candidate(title="Acceptance criteria",description="Definition of done not provided.",category="Quality",status="Missing",question="What must work before you approve delivery?",priority="High"),
    ]
    messages = [Message(id="M1",text=source)]
    return messages, validate_draft(AnalysisDraft(project_name="Bakery website",requirements=items),messages)

def demo_update(messages, previous):
    messages = [*messages, Message(id="M2",text=DEMO_REPLY)]
    quotes = {"Design direction":"Use a minimal cream-and-brown design.",
              "Page scope":"Include Home, Products and Contact pages.",
              "Content ownership":"We will provide product photos and text.",
              "Contact channel":"Customers should contact us by WhatsApp."}
    rows = []
    for old in previous.requirements:
        data = old.model_dump(include=set(Candidate.model_fields))
        data["previous_id"] = old.id
        if old.title in quotes:
            data.update(status="Confirmed", evidence=quotes[old.title],source_id="M2",question="",description=quotes[old.title])
        rows.append(Candidate(**data))
    return messages, validate_draft(AnalysisDraft(project_name=previous.project_name,requirements=rows),messages,previous)
