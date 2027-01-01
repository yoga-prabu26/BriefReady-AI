import json
import re
from pathlib import Path
from evaluate_live import cue_results
from schemas import AnalysisResult, Requirement

def test_fifteen_unique_evaluation_fixtures():
    data=json.loads((Path(__file__).parents[1]/"evaluation_cases.json").read_text(encoding="utf-8"))
    assert len(data)==len({c["id"] for c in data})==15
    for c in data:
        assert c["source"] and c["review"] and c["checks"]
        for stat,pattern in c["checks"]:
            assert stat in ("Confirmed","Unclear","Missing","Conflict")
            re.compile(pattern)

def test_cue_match_respects_conflict_status():
    row=Requirement(id="x",title="Launch date",description="Conflicting dates",category="Timeline",status="Unclear",conflict=True)
    result=AnalysisResult(requirements=[row])
    checks=cue_results({"checks":[["Conflict","launch"],["Confirmed","launch"]]},result)
    assert checks[0]["matched"] and not checks[1]["matched"]
