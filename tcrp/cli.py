import argparse,json,hashlib
from pathlib import Path
from .simulator import Rehearsal
from .spec import ROLE_RULES,REQUIREMENTS,THREAT_MODEL,READINESS_GAPS
from .checklist import generate
from .intake import validate_intake,completeness_checklist
from .report import build_report
from .audit import Audit
def dump(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True)+"\n")
def main():
 ap=argparse.ArgumentParser(prog="tcrp");sp=ap.add_subparsers(dest="cmd",required=True)
 for n in ("spec","rehearse","report","checklist","live-evaluate","verify-audit","verify-bundle","validate-intake","build-bundle"):sp.add_parser(n)
 a=ap.parse_args();root=Path(__file__).resolve().parent.parent;out=root/"examples";fx=root/"fixtures/synthetic"
 if a.cmd=="spec":
  print(json.dumps({"roles":ROLE_RULES,"requirements":[r.__dict__ for r in REQUIREMENTS],"threat_model":THREAT_MODEL,"readiness_gaps":READINESS_GAPS},indent=2));return
 if a.cmd=="checklist":
  x=generate();dump(out/"participant-readiness-checklist.json",x);print(json.dumps(x,indent=2));return
 if a.cmd=="validate-intake":
  p=json.loads((fx/"empty-production-intake-template.json").read_text())
  x=validate_intake(p,[]);dump(out/"empty-intake-decision.json",x);print(json.dumps(x,indent=2));return
 if a.cmd=="verify-audit":print(json.dumps(Audit(out/"rehearsal-audit.jsonl").verify(),indent=2));return
 if a.cmd=="verify-bundle":
  b=json.loads((out/"offline-rehearsal-bundle.json").read_text());v=b.pop("bundle_sha256","")
  print(json.dumps({"valid":hashlib.sha256(json.dumps(b,sort_keys=True,separators=(",",":")).encode()).hexdigest()==v,"bundle_sha256":v},indent=2));return
 if a.cmd=="build-bundle":
  files=("ceremony-specification.json","rehearsal-scenarios.json","rehearsal-gap-report.json","participant-readiness-checklist.json","live-ceremony-evaluation.json","empty-intake-decision.json")
  content={}
  for name in files:
   f=out/name
   if f.exists():content[name]=json.loads(f.read_text())
  b={"schema":"TrustCeremonyOfflineRehearsalBundle/1","contents":content,
   "audit_verification":Audit(out/"rehearsal-audit.jsonl").verify(),
   "production_trust_verified":False,"real_ceremony":"NOT_PERFORMED","execution_disabled":True}
  b["bundle_sha256"]=hashlib.sha256(json.dumps(b,sort_keys=True,separators=(",",":")).encode()).hexdigest()
  dump(out/"offline-rehearsal-bundle.json",b)
  print(json.dumps({"created":True,"bundle_sha256":b["bundle_sha256"],"contents":list(content)},indent=2));return
 if a.cmd=="live-evaluate":
  x={"schema":"TrustCeremonyLiveEvaluation/1","real_ceremony":"NOT_PERFORMED","production_trust":"NOT_VERIFIED",
   "readiness":"L0_BLOCKED","l1":"BLOCKED","l3":"NOT_REACHED","production_evidence_acceptance":"BLOCK",
   "production_credentials_or_connections":"CLOSED","deployment_execution_release":False,
   "reason":"Software rehearsal cannot establish real participant identity, HSM custody, fingerprint publication or independent in-person witness evidence."}
  dump(out/"live-ceremony-evaluation.json",x);print(json.dumps(x,indent=2));return
 if a.cmd=="rehearse":
  scenarios={}
  for s in ("nominal","missing_participant","fingerprint_mismatch","custody_break","timestamp_failure"):
   result=Rehearsal(s).run();scenarios[s]=result
   Audit(out/"rehearsal-audit.jsonl").append({"event":"REHEARSAL_SCENARIO","scenario":s,"decision":result["decision"],"status":result["state"],"reason":result["abort_reason"] or "scripted dry-run","completed_steps":result["completed_steps"]})
  dump(out/"rehearsal-scenarios.json",scenarios);print(json.dumps({k:{"state":v["state"],"decision":v["decision"],"abort_reason":v["abort_reason"]} for k,v in scenarios.items()},indent=2));return
 if a.cmd=="report":
  x=build_report();dump(out/"rehearsal-gap-report.json",x);print(json.dumps({"decision":x["decision"],"scenarios":{k:v["decision"] for k,v in x["rehearsal_runs"].items()},"proved":len(x["what_rehearsal_proves"]),"human_only":len(x["what_only_real_ceremony_can_prove"])},indent=2));return
if __name__=="__main__":main()
