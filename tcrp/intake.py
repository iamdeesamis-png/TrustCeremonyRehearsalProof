"""Evidence intake validator aligned to Repo32 production acceptance fields."""
import re
REQUIRED_EVIDENCE=("ceremony_transcript","custody_record","fingerprint_publication",
 "certificate_chain","revocation_evidence","tsa_evidence","monitor_identity_registry",
 "independent_audit","participant_separation_record")
SHA=re.compile(r"^[0-9a-f]{64}$")
def validate_intake(packet,verifications=None):
 errors=[]
 if not isinstance(packet,dict):return {"accepted":False,"decision":"BLOCK","errors":["INTAKE_NOT_OBJECT"]}
 if packet.get("schema")!="ProductionTrustCeremonyIntake/1":errors.append("INTAKE_SCHEMA_INVALID")
 if packet.get("synthetic") is not False:errors.append("SYNTHETIC_OR_UNDECLARED_EVIDENCE")
 if packet.get("ceremony_performed") is not True:errors.append("REAL_CEREMONY_NOT_CONFIRMED")
 if packet.get("source_provenance")!="INDEPENDENTLY_VERIFIABLE":errors.append("SOURCE_PROVENANCE_NOT_VERIFIABLE")
 artifacts=packet.get("artifacts",{})
 if not isinstance(artifacts,dict):artifacts={}
 for name in REQUIRED_EVIDENCE:
  item=artifacts.get(name)
  if not isinstance(item,dict):errors.append("EVIDENCE_MISSING:"+name);continue
  if not isinstance(item.get("reference"),str) or not item["reference"]:errors.append("EVIDENCE_REFERENCE_MISSING:"+name)
  if not isinstance(item.get("sha256"),str) or not SHA.fullmatch(item["sha256"]):errors.append("EVIDENCE_HASH_INVALID:"+name)
  if item.get("independently_sourced") is not True:errors.append("EVIDENCE_SOURCE_NOT_INDEPENDENT:"+name)
 people=packet.get("participants",[])
 if not isinstance(people,list) or len(people)<8:errors.append("PARTICIPANT_ROSTER_INCOMPLETE")
 else:
  roles=[x.get("role") for x in people if isinstance(x,dict)]
  ids=[x.get("identity_reference") for x in people if isinstance(x,dict)]
  if len(set(roles))<8:errors.append("PARTICIPANT_ROLE_COVERAGE_INCOMPLETE")
  if len(ids)!=len(people) or len(set(ids))!=len(ids) or any(not isinstance(x,str) or not x for x in ids):errors.append("PARTICIPANT_IDENTITY_SEPARATION_UNVERIFIED")
 if packet.get("custody_continuous") is not True:errors.append("CUSTODY_CONTINUITY_NOT_VERIFIED")
 if packet.get("fingerprint_channels_agree") is not True:errors.append("FINGERPRINT_PUBLICATION_MISMATCH")
 if packet.get("independent_review") is not True:errors.append("INDEPENDENT_REVIEW_MISSING")
 if packet.get("revocation_fresh") is not True:errors.append("REVOCATION_FRESHNESS_NOT_VERIFIED")
 if packet.get("tsa_fresh") is not True:errors.append("TSA_FRESHNESS_NOT_VERIFIED")
 if packet.get("monitor_independence") is not True:errors.append("MONITOR_INDEPENDENCE_NOT_VERIFIED")
 vr=verifications or []
 if not isinstance(vr,list) or not vr or any(not isinstance(v,dict) or v.get("valid") is not True or not str(v.get("status","")).startswith("PASS") for v in vr):
  errors.append("REPO32_CRYPTOGRAPHIC_VERIFICATION_MISSING_OR_FAILED")
 # Exact Repo32 accept_production_evidence gate mapping.
 repo32={"synthetic":packet.get("synthetic"),"independent_review":packet.get("independent_review"),
  "source_provenance":packet.get("source_provenance"),"custody_record":packet.get("custody_continuous"),
  "fingerprint_crosscheck":packet.get("fingerprint_channels_agree")}
 if repo32["synthetic"] is True:errors.append("REPO32_SYNTHETIC_EVIDENCE_REJECTED")
 return {"accepted":not errors,"decision":"ACCEPT" if not errors else "BLOCK",
  "production_trust_verified":False,"repo32_gate_input":repo32,"errors":list(dict.fromkeys(errors)),
  "note":"Acceptance is a structural precheck only; Repo32 independent cryptographic verification and ReadinessProof owners must separately accept evidence."}
def completeness_checklist(packet=None):
 p=packet or {};art=p.get("artifacts",{}) if isinstance(p,dict) else {}
 return [{"evidence":k,"present":isinstance(art.get(k),dict),"ready":isinstance(art.get(k),dict) and bool(art[k].get("reference")) and bool(art[k].get("sha256"))} for k in REQUIRED_EVIDENCE]
