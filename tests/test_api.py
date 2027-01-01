import pytest
from fastapi.testclient import TestClient
import server
from schemas import AnalysisDraft, Candidate
from proof_checker import validate_draft

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY","test-placeholder-not-a-real-key")
    def fake(messages,previous=None):
        if previous is None:
            candidates=[
                Candidate(title="Product display",description="Display 8 products",category="Scope",status="Confirmed",evidence="display 8 products",source_id="M1"),
                Candidate(title="Delivery date",description="Deadline not supplied",category="Timeline",status="Missing",question="Which date?",priority="High"),
                Candidate(title="Fabricated feature",description="Unsupported",category="Scope",status="Confirmed",evidence="online payments",source_id="M1"),
            ]
        else:
            candidates=[]
            for r in previous.requirements:
                d=r.model_dump(include=set(Candidate.model_fields))
                d["previous_id"]=r.id
                if r.title=="Delivery date":
                    d.update(status="Confirmed",evidence=messages[-1].text,source_id=messages[-1].id,question="")
                candidates.append(Candidate(**d))
        return validate_draft(AnalysisDraft(project_name="Integration test",requirements=candidates),messages,previous)
    monkeypatch.setattr(server,"analyze_messages",fake)
    server.sessions.clear()
    yield TestClient(server.app)
    server.sessions.clear()

def test_config_redacts_key(client):
    data=client.get("/api/config").json()
    assert data["live_configured"] is True
    assert "test-placeholder" not in str(data)
    assert "GEMINI_API_KEY" not in data

def test_analyze_reply_and_pdf(client):
    res=client.post("/api/analyze",json={"source":"We need to display 8 products."})
    assert res.status_code==200
    data=res.json()
    assert data["metrics"]["confirmed"]==1
    rows=data["result"]["requirements"]
    assert rows[0]["verified"] and rows[0]["evidence"]=="display 8 products"
    assert rows[2]["status"]=="Unclear" and not rows[2]["verified"]
    res=client.post("/api/reply",json={"session":data["session"],"reply":"Deliver by 20 January."})
    assert res.status_code==200
    revised=res.json()
    assert revised["metrics"]["closed"]==1 and revised["metrics"]["baseline"]==2
    assert revised["messages"][1]["id"]=="M2"
    assert "Deliver by 20 January. [M2]" in revised["brief"]
    pdf=client.post("/api/pdf",json={"brief":revised["brief"]})
    assert pdf.status_code==200 and pdf.content.startswith(b"%PDF")
    assert "attachment" in pdf.headers["content-disposition"]
    assert client.post("/api/reset",json={"session":data["session"]}).status_code==200
    assert client.post("/api/reply",json={"session":data["session"],"reply":"x"}).status_code==404

def test_missing_key(client,monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY",raising=False)
    assert client.post("/api/analyze",json={"source":"test"}).status_code==503
    assert client.get("/api/config").json()["live_configured"] is False

def test_api_errors_and_no_cache(client,monkeypatch):
    assert client.post("/api/analyze",json={"source":" "}).status_code==400
    assert client.post("/api/analyze",json={"source":"x"*15001}).status_code==422
    def fail(*a,**k): raise RuntimeError("PRIVATE_ERROR_SHOULD_NOT_LEAK")
    monkeypatch.setattr(server,"analyze_messages",fail)
    r=client.post("/api/analyze",json={"source":"client request"})
    assert r.status_code==502 and "PRIVATE_ERROR" not in r.text
    assert r.headers["cache-control"]=="no-store"

def test_server_demo_without_key(client,monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY",raising=False)
    data=client.post("/api/demo").json()
    assert data["demo"]
    updated=client.post("/api/reply",json={"session":data["session"],"reply":""})
    assert updated.status_code==200 and updated.json()["metrics"]["closed"]==4

def test_static_frontend(client):
    for path in ["/","/brand.svg","/brand-lockup.png"]:
        assert client.get(path).status_code==200

def test_hosted_live_requires_code_and_preserves_demo(client, monkeypatch):
    monkeypatch.setenv("BRIEFREADY_HOSTED", "1")
    monkeypatch.delenv("BRIEFREADY_ACCESS_CODE", raising=False)
    assert client.get("/api/config").json()["live_configured"] is False
    assert client.post("/api/analyze", json={"source":"display 8 products"}).status_code == 503
    assert client.post("/api/demo").status_code == 200
    code = "test-only-access-code-123456789"
    monkeypatch.setenv("BRIEFREADY_ACCESS_CODE", code)
    server.live_requests.clear()
    try:
        config = client.get("/api/config").json()
        assert config["live_configured"] and config["access_required"]
        assert code not in str(config)
        body = {"source":"display 8 products"}
        assert client.post("/api/analyze", json=body).status_code == 403
        assert client.post("/api/analyze", json=body, headers={"X-BriefReady-Access":"wrong"}).status_code == 403
        assert not server.live_requests
        headers = {"X-BriefReady-Access":code}
        result = client.post("/api/analyze", json=body, headers=headers)
        assert result.status_code == 200
        reply = {"session":result.json()["session"],"reply":"Deliver by 20 January."}
        assert client.post("/api/reply", json=reply).status_code == 403
        assert client.post("/api/reply", json=reply, headers=headers).status_code == 200
        assert len(server.live_requests) == 2
        monkeypatch.setattr(server, "LIVE_PER_HOUR", 2)
        assert client.post("/api/analyze", json=body, headers=headers).status_code == 429
        assert client.post("/api/demo").status_code == 200
        assert client.post("/api/pdf", json={"brief":"Demo"}).status_code == 200
    finally:
        server.live_requests.clear()


def test_live_provider_error_is_safe_and_actionable(client, monkeypatch, caplog):
    class ProviderFailure(Exception):
        code = 503
    def fail(*args, **kwargs):
        raise ProviderFailure('PRIVATE_PROVIDER_PAYLOAD')
    monkeypatch.setattr(server, 'analyze_messages', fail)
    response = client.post('/api/analyze', json={'source': 'PRIVATE_CLIENT_MESSAGE'})
    assert response.status_code == 502
    assert 'temporarily unavailable' in response.json()['detail']
    assert 'provider_code=503' in caplog.text
    assert 'PRIVATE_PROVIDER_PAYLOAD' not in caplog.text + response.text
    assert 'PRIVATE_CLIENT_MESSAGE' not in caplog.text + response.text


def test_reply_failure_preserves_previous_state(client, monkeypatch):
    data = client.post('/api/analyze', json={'source': 'display 8 products'}).json()
    token = data['session']
    def fail(*args, **kwargs):
        raise server.StructuredResponseError('PRIVATE_RESPONSE')
    monkeypatch.setattr(server, 'analyze_messages', fail)
    response = client.post('/api/reply', json={'session': token, 'reply': 'Deliver by 20 January.'})
    assert response.status_code == 502
    assert 'invalid response' in response.json()['detail']
    assert 'PRIVATE_RESPONSE' not in response.text
    assert len(server.sessions[token]['messages']) == 1
    assert server.sessions[token]['busy'] is False
