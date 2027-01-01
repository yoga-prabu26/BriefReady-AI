from typing import Literal
from pydantic import BaseModel, Field

Status = Literal["Confirmed", "Unclear", "Missing"]
Priority = Literal["High", "Medium", "Low"]

class Message(BaseModel):
    id: str
    text: str

class Candidate(BaseModel):
    title: str
    description: str
    category: str
    status: Status
    evidence: str = ""
    source_id: str = ""
    question: str = ""
    priority: Priority = "Medium"
    conflict: bool = False
    previous_id: str = ""

class AnalysisDraft(BaseModel):
    project_name: str
    requirements: list[Candidate] = Field(default_factory=list)

class Requirement(Candidate):
    id: str
    verified: bool = False
    start: int = -1
    end: int = -1
    validation_note: str = ""

class AnalysisResult(BaseModel):
    project_name: str = "Project brief"
    requirements: list[Requirement] = Field(default_factory=list)
    baseline_open: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
