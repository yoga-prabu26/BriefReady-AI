"""Opt-in, synthetic-only live evaluation. Makes no calls unless explicitly executed."""
import argparse
import csv
import json
import os
import re
from pathlib import Path
from time import monotonic, sleep
from agents import analyze_messages, MODEL
from schemas import Message
from proof_checker import readiness

ROOT = Path(__file__).parent
def cue_results(case,result):
    signals=[]
    for status,pattern in case["checks"]:
        matches=[r.title for r in result.requirements
                 if ("Conflict" if r.conflict else r.status)==status
                 and re.search(pattern," ".join([r.title,r.category,r.evidence,r.question,r.description]),re.I)]
        signals.append({"status":status,"pattern":pattern,"matched":bool(matches),"items":matches})
    return signals

def main():
    p=argparse.ArgumentParser(description="Synthetic live Gemini evaluation; two or more calls per case.")
    p.add_argument("--start",type=int,default=1)
    p.add_argument("--count",type=int,default=3)
    p.add_argument("--yes",action="store_true",help="Confirm you want live calls using the configured private key.")
    args=p.parse_args()
    cases=json.loads((ROOT/"evaluation_cases.json").read_text(encoding="utf-8"))
    if not 1<=args.start<=len(cases) or not 1<=args.count<=len(cases)-args.start+1:
        p.error("Choose a valid start/count within the 15 cases.")
    if not args.yes:
        p.error("This consumes Gemini quota. Re-run with --yes when ready.")
    if not os.getenv("GEMINI_API_KEY"):
        p.error("Live mode not configured. Keep the server .env private.")
    out=ROOT/"evaluation_results";out.mkdir(exist_ok=True)
    data=[];name=f"cases_{args.start:02}_{args.start+args.count-1:02}"
    for case in cases[args.start-1:args.start-1+args.count]:
        print(f"Case {case['id']}: {case['name']} — analyzing...",flush=True)
        start=monotonic()
        try:
            result=analyze_messages([Message(id="M1",text=case["source"])])
            secs=round(monotonic()-start,2)
            confirmed=[r for r in result.requirements if r.status=="Confirmed"]
            matched=sum(r.verified and r.source_id=="M1" and bool(r.evidence) and r.evidence in case["source"] for r in confirmed)
            signals=cue_results(case,result)
            entry={"id":case["id"],"name":case["name"],"seconds":secs,"model":MODEL,"status":"completed","confirmed":len(confirmed),
                   "literal_matches":matched,"cue_hits":sum(s["matched"] for s in signals),"cue_total":len(signals),"metrics":readiness(result),
                   "signals":signals,"manual_review":case["review"],"source":case["source"],"result":result.model_dump()}
            data.append(entry)
            print(f"  {secs}s; exact confirmed quotes {matched}/{len(confirmed)}; heuristic cue hits {entry['cue_hits']}/{entry['cue_total']}",flush=True)
        except Exception as e:
            data.append({"id":case["id"],"name":case["name"],"status":"error","seconds":round(monotonic()-start,2),"error_type":type(e).__name__})
            print("  Analysis failed; stopping to preserve quota. Check your server configuration privately.",flush=True)
            break
        sleep(1)
    (out/f"{name}.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    columns=["id","name","status","seconds","confirmed","literal_matches","cue_hits","cue_total","manual_review"]
    with (out/f"{name}.csv").open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.DictWriter(f,fieldnames=columns,extrasaction="ignore");writer.writeheader()
        for row in data:
            writer.writerow(row)
    print(f"Saved synthetic case records to evaluation_results/{name}.json and .csv. Cue matching is approximate, not semantic accuracy. Review manually.")
if __name__=="__main__":
    main()
