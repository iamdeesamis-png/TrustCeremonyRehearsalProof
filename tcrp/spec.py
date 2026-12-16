"""Formal, non-production trust ceremony specification."""
from dataclasses import dataclass
ROLE_RULES = {
 "owner": "Approves scope and observes; cannot create or custody the root key.",
 "root_custodian": "Controls the HSM ceremony and custody log; cannot act as CA/TSA operator or witness.",
 "ca_operator": "Operates the certificate authority under approved policy; cannot be root custodian or witness.",
 "tsa_operator": "Operates the timestamp authority; cannot be root custodian, CA operator or witness.",
 "monitor_operator_a": "Operates monitor A in independent infrastructure/control domain.",
 "monitor_operator_b": "Operates monitor B in separately administered infrastructure/control domain.",
 "witness_a": "Independently witnesses identity, fingerprint comparison and custody steps.",
 "witness_b": "Second independent witness; no shared employer/control domain with witness A.",
 "auditor": "Independently audits transcript, evidence, roles and chain; cannot produce the evidence audited.",
}
FOUR_PERSON_CORE = {"root_custodian", "ca_operator", "tsa_operator", "auditor"}
CRITICAL_SEPARATION = {
 "root_custodian", "ca_operator", "tsa_operator", "witness_a", "witness_b", "auditor"
}
REQUIRED_DISTINCT_ROLES = tuple(ROLE_RULES)
THREAT_MODEL = [
 "participant absence or substitution", "role conflation or collusion",
 "root fingerprint mismatch or substitution", "custody interruption or undocumented access",
 "stale, unavailable or forged timestamp evidence", "monitor common-mode/control-domain failure",
 "witness self-attestation or conflicted auditor", "transcript alteration, replay or backdating",
 "publication channel compromise", "synthetic rehearsal evidence misrepresented as production",
 "lost, incomplete or contradictory evidence intake",
]
REPO32_GATE = {
 "synthetic": "must be false for production intake",
 "independent_review": "auditor's independent review receipt",
 "source_provenance": "INDEPENDENTLY_VERIFIABLE",
 "custody_record": "signed custody chain and HSM custody record",
 "fingerprint_crosscheck": "two separately administered publication channels agree",
 "verifications": "Repo32 verifies signatures, X.509 path, revocation and TSA evidence",
}
READINESS_GAPS = {
 "L1_FOUNDATION": ["trust-anchors", "production-identity"],
 "L2_OWNER_AUTHORITY": ["Muse checkpoint", "David approval", "AuthorityProof 3/3"],
 "L3_TECHNICAL_ASSURANCE": ["independent-witnesses", "authenticated-attestation",
  "transparency-checkpoint", "signer-binding", "dependency-policy"],
}
@dataclass(frozen=True)
class CeremonyRequirement:
    identifier: str
    evidence: str
    owner_role: str
    verifier_role: str
    repo32_gate_field: str
    readiness_mapping: str
REQUIREMENTS = (
 CeremonyRequirement("TR-01","HSM root-key ceremony and custody log","root_custodian","witness_a","custody_record","L1 trust-anchors"),
 CeremonyRequirement("TR-02","CA chain and certificate policy validation","ca_operator","auditor","verifications","L1 trust-anchors"),
 CeremonyRequirement("TR-03","Authenticated TSA token, freshness and nonce","tsa_operator","auditor","verifications","L3 authenticated-attestation"),
 CeremonyRequirement("TR-04","Two independently published root fingerprints","owner","witness_b","fingerprint_crosscheck","L1 trust-anchors"),
 CeremonyRequirement("TR-05","Two independent monitor identities and domains","monitor_operator_a","auditor","verifications","L3 independent-witnesses"),
 CeremonyRequirement("TR-06","Distinct real participant identities and approvals","owner","auditor","independent_review","L2 owner authority"),
 CeremonyRequirement("TR-07","Signed, complete, independently reviewed transcript","witness_a","auditor","independent_review","L3 transparency-checkpoint"),
 CeremonyRequirement("TR-08","Signer identity/certificate binding","ca_operator","auditor","verifications","L3 signer-binding"),
)
def validate_participants(participants):
 errors=[]
 if not isinstance(participants,list): return ["PARTICIPANTS_NOT_LIST"]
 byrole={};people={}
 for p in participants:
  if not isinstance(p,dict): errors.append("PARTICIPANT_RECORD_INVALID");continue
  role=p.get("role");person=p.get("person_id")
  if role not in ROLE_RULES: errors.append("PARTICIPANT_ROLE_UNKNOWN");continue
  if role in byrole: errors.append("PARTICIPANT_ROLE_DUPLICATED")
  byrole[role]=person
  if not isinstance(person,str) or not person: errors.append("PARTICIPANT_ID_MISSING")
  if p.get("synthetic") is not True or p.get("credential_kind")!="NON_CRYPTOGRAPHIC_REHEARSAL_LABEL" or not str(p.get("credential_ref","")).startswith("SYNTH-CRED-"):
   errors.append("PARTICIPANT_SYNTHETIC_CREDENTIAL_INVALID")
  else: people.setdefault(person,[]).append(role)
 for role in REQUIRED_DISTINCT_ROLES:
  if role not in byrole: errors.append("PARTICIPANT_MISSING:"+role)
 if not FOUR_PERSON_CORE.issubset(byrole):errors.append("FOUR_PERSON_CORE_SEPARATION_INCOMPLETE")
 core_people=[byrole[r] for r in FOUR_PERSON_CORE if r in byrole]
 if len(core_people)!=len(set(core_people)):errors.append("FOUR_PERSON_CORE_NOT_DISTINCT")
 for person,roles in people.items():
  if len(roles)>1: errors.append("DUTY_CONFLATION:"+person+":"+",".join(sorted(roles)))
 return errors
