"""Deterministic dry-run state machine. No real-world operations or credentials."""
from __future__ import annotations
import hashlib,json
from .spec import REQUIRED_DISTINCT_ROLES,validate_participants
STEPS=("scope_approved","participants_verified","separation_checked","hsm_custody_rehearsed",
 "fingerprint_compared","fingerprint_published","ca_chain_rehearsed","tsa_token_rehearsed",
 "monitor_independence_checked","witnesses_confirmed","auditor_reviewed")
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def h(x):return hashlib.sha256(canon(x)).hexdigest()
def synthetic_participants():
 return [{"role":r,"person_id":"SYNTH-P-"+r.upper(),"credential_ref":"SYNTH-CRED-"+r.upper(),
  "credential_kind":"NON_CRYPTOGRAPHIC_REHEARSAL_LABEL","synthetic":True} for r in REQUIRED_DISTINCT_ROLES]
class Rehearsal:
 def __init__(self,scenario="nominal",participants=None):
  self.scenario=scenario;self.participants=participants if participants is not None else synthetic_participants()
  self.state="INITIALIZED";self.events=[];self.completed=[];self.abort_reason=None
  self.synthetic=True;self.production_performed=False
 def _event(self,name,result,detail):
  prev=self.events[-1]["hash"] if self.events else "0"*64
  e={"seq":len(self.events)+1,"step":name,"result":result,"detail":detail,
     "synthetic":True,"production_performed":False,"previous_hash":prev}
  e["hash"]=h(e);self.events.append(e)
 def abort(self,reason):
  self.state="ABORTED";self.abort_reason=reason
  self._event("abort","BLOCK",reason)
  self._event("rollback_drill","PASS","Simulation reset only; no real-world key, credential or custody action was performed.")
 def run(self):
  p_errors=validate_participants(self.participants)
  if self.scenario=="missing_participant" and self.participants:self.participants=self.participants[:-1];p_errors=validate_participants(self.participants)
  if p_errors:self._event("participants_verified","BLOCK",p_errors);self.abort("PARTICIPANT_PREFLIGHT_FAILED");return self.report()
  self.state="PREFLIGHT_PASS";self._event("participants_verified","PASS","Synthetic role roster complete.")
  self._event("separation_checked","PASS","All required roles assigned to distinct synthetic participant IDs.")
  for step in STEPS:
   if step=="participants_verified" or step=="separation_checked":continue
   if self.scenario=="fingerprint_mismatch" and step=="fingerprint_compared":
    self._event(step,"BLOCK","Two synthetic channel fingerprints differ.");self.abort("FINGERPRINT_MISMATCH");break
   if self.scenario=="custody_break" and step=="hsm_custody_rehearsed":
    self._event(step,"BLOCK","Simulated custody handoff has an unlogged gap.");self.abort("CUSTODY_CHAIN_BREAK");break
   if self.scenario=="timestamp_failure" and step=="tsa_token_rehearsed":
    self._event(step,"BLOCK","Synthetic TSA unavailable or stale; no timestamp accepted.");self.abort("TSA_UNAVAILABLE_OR_STALE");break
   self._event(step,"PASS","Scripted synthetic rehearsal checkpoint; not production evidence.")
   self.completed.append(step)
  if self.state!="ABORTED":
   self.state="REHEARSAL_COMPLETE";self._event("rehearsal_closed","PASS","Dry-run completed; production ceremony remains unperformed.")
  return self.report()
 def report(self):
  return {"schema":"TrustCeremonyRehearsalReport/1","scenario":self.scenario,"state":self.state,
   "synthetic":True,"production_performed":False,"production_trust_verified":False,
   "completed_steps":self.completed,"events":self.events,"abort_reason":self.abort_reason,
   "rollback":"SIMULATION_STATE_ONLY","decision":"PASS_REHEARSAL_ONLY" if self.state=="REHEARSAL_COMPLETE" else "BLOCK_ABORTED"}

def validate_rehearsal_artifact(report):
 errors=[]
 if not isinstance(report,dict):return {"valid":False,"errors":["REPORT_NOT_OBJECT"]}
 if report.get("schema")!="TrustCeremonyRehearsalReport/1":errors.append("REHEARSAL_SCHEMA_INVALID")
 if report.get("synthetic") is not True:errors.append("REHEARSAL_SYNTHETIC_FLAG_MISSING")
 if report.get("production_performed") is not False:errors.append("REHEARSAL_CLAIMS_PRODUCTION_PERFORMED")
 if report.get("production_trust_verified") is not False:errors.append("REHEARSAL_CLAIMS_PRODUCTION_TRUST")
 events=report.get("events",[])
 if not isinstance(events,list) or not events:errors.append("REHEARSAL_EVENTS_MISSING");events=[]
 prev="0"*64
 for i,e in enumerate(events,1):
  if not isinstance(e,dict):errors.append("REHEARSAL_EVENT_INVALID");continue
  claimed=e.get("hash");body={k:v for k,v in e.items() if k!="hash"}
  if e.get("seq")!=i or e.get("previous_hash")!=prev or h(body)!=claimed:errors.append("REHEARSAL_EVENT_CHAIN_INVALID")
  if e.get("synthetic") is not True or e.get("production_performed") is not False:errors.append("REHEARSAL_EVENT_PROVENANCE_INVALID")
  prev=claimed
 return {"valid":not errors,"status":"PASS_REHEARSAL_ARTIFACT_ONLY" if not errors else "BLOCK","production_trust_verified":False,"errors":list(dict.fromkeys(errors))}
