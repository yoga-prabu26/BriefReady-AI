"""Single-origin React + FastAPI service. Session data is memory-only."""
from pathlib import Path
import os
from secrets import token_urlsafe
from threading import RLock, BoundedSemaphore
from time import monotonic
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from agents import analyze_messages, MODEL
from schemas import Message
from proof_checker import readiness
from demos import SCENARIOS, example, demo_update
from brief_builder import build_brief, build_questions, checklist_rows, export_pdf

app = FastAPI(title="BriefReady AI", version="3.0", docs_url=None, redoc_url=None)
lock=RLock()
live_slots=BoundedSemaphore(3)
sessions={}
TTL=3600
LIMIT=120

class AnalyzeBody(BaseModel):
    source: str = Field(min_length=1,max_length=15000)

class ReplyBody(BaseModel):
    session: str = Field(min_length=16,max_length=100)
    reply: str = Field(default="",max_length=15000)

class ExportBody(BaseModel):
    brief: str = Field(min_length=1,max_length=50000)

class ResetBody(BaseModel):
    session: str = Field(min_length=16,max_length=100)

def prune():
    now=monotonic()
    for key in list(sessions):
        if now-sessions[key]["touched"]>TTL and not sessions[key]["busy"]:
            sessions.pop(key,None)

def present(token,state):
    result=state["result"]
    return {"session":token,"demo":state["demo"],
        "messages":[m.model_dump() for m in state["messages"]],
        "result":result.model_dump(),"metrics":readiness(result),
        "history":state["history"],"brief":build_brief(result),
        "questions":build_questions(result),
        "checklist":[r.model_dump() for r in checklist_rows(result)]}

def create(messages,result,demo):
    with lock:
        prune()
        if len(sessions)>=LIMIT:
            raise HTTPException(503,"Workspace capacity reached. Try again later.")
        token=token_urlsafe(32)
        state={"messages":messages,"result":result,"demo":demo,"history":[readiness(result)],"touched":monotonic(),"busy":False}
        sessions[token]=state
        return present(token,state)

def run_live(messages,previous=None):
    if not live_slots.acquire(blocking=False):
        raise HTTPException(429,"Analysis queue is busy. Try again shortly.")
    try:
        return analyze_messages(messages,previous)
    except Exception as e:
        code=getattr(e,"code",None)
        if code in (429,"429"):
            raise HTTPException(429,"Gemini quota or rate limit reached. Try again later.") from None
        if code in (401,403,404,"401","403","404"):
            raise HTTPException(503,"Gemini configuration or model unavailable. Check server settings privately.") from None
        raise HTTPException(502,"Analysis failed. Check the model, configuration, connection or quota and retry.") from None
    finally:
        live_slots.release()

@app.get("/api/config")
def config():
    return {"model":MODEL,"examples":SCENARIOS,"version":"3.1","live_configured":bool(os.getenv("GEMINI_API_KEY"))}

@app.get("/api/health")
def health():
    return {"status":"ok"}

@app.post("/api/analyze")
def analyze(body:AnalyzeBody):
    if not os.getenv("GEMINI_API_KEY"):
        raise HTTPException(503,"Live mode is not configured. Set GEMINI_API_KEY in the server .env privately.")
    if not body.source.strip():
        raise HTTPException(400,"Enter a client request.")
    messages=[Message(id="M1",text=body.source)]
    return create(messages,run_live(messages),False)

@app.post("/api/demo")
def demo():
    messages,result=example()
    return create(messages,result,True)

@app.post("/api/reply")
def reply(body:ReplyBody):
    with lock:
        prune()
        state=sessions.get(body.session)
        if state is None: raise HTTPException(404,"Workspace expired. Start a new analysis.")
        if state["busy"]: raise HTTPException(409,"Another update is running.")
        if state["demo"] and len(state["messages"])!=1:
            raise HTTPException(400,"The guided demo reply has already been applied.")
        if not state["demo"] and not body.reply.strip():
            raise HTTPException(400,"Enter the client's reply.")
        if sum(len(m.text) for m in state["messages"])+len(body.reply)>15000:
            raise HTTPException(400,"Conversation exceeds 15,000 characters.")
        state["busy"]=True
    try:
        if state["demo"]:
            messages,result=demo_update(state["messages"],state["result"])
        else:
            messages=[*state["messages"],Message(id=f"M{len(state['messages'])+1}",text=body.reply)]
            result=run_live(messages,state["result"])
        with lock:
            state.update(messages=messages,result=result,touched=monotonic())
            state["history"].append(readiness(result))
            return present(body.session,state)
    finally:
        with lock: state["busy"]=False

@app.post("/api/reset")
def reset(body:ResetBody):
    with lock:
        state=sessions.get(body.session)
        if state and not state["busy"]: sessions.pop(body.session,None)
    return {"ok":True}

@app.post("/api/pdf")
def pdf(body:ExportBody):
    try: content=export_pdf(body.brief)
    except Exception: raise HTTPException(400,"Unable to render this brief.") from None
    return Response(content,media_type="application/pdf",headers={"Content-Disposition":"attachment; filename=BriefReady_Project_Brief.pdf","Cache-Control":"no-store"})

@app.middleware("http")
async def no_cache(request,call_next):
    response=await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"]="no-store"
    response.headers["X-Content-Type-Options"]="nosniff"
    return response

dist=Path(__file__).parent/"frontend"/"dist"
if (dist/"index.html").exists():
    app.mount("/assets",StaticFiles(directory=dist/"assets"),name="assets")
    @app.get("/brand.svg")
    def brand(): return FileResponse(dist/"brand.svg",media_type="image/svg+xml")
    @app.get("/brand-lockup.png")
    def brand_lockup(): return FileResponse(dist/"brand-lockup.png",media_type="image/png")
    @app.get("/")
    def root(): return FileResponse(dist/"index.html",headers={"Cache-Control":"no-cache"})
else:
    @app.get("/")
    def root(): return {"status":"Frontend not built. Run npm ci and npm run build in frontend."}
