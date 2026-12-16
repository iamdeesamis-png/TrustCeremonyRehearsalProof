from .simulator import Rehearsal
from .spec import REQUIREMENTS,THREAT_MODEL,READINESS_GAPS,REPO32_GATE
from .checklist import generate
from .intake import completeness_checklist
SCENARIOS=("nominal","missing_participant","fingerprint_mismatch","custody_break","timestamp_failure")
def build_report():
 runs={s:Rehearsal(s).run() for s in SCENARIOS}
 proved=[
  "The scripted order and required role roster can be exercised offline.",
  "The simulator detects missing participants and duty conflation.",
  "Fingerprint disagreement, custody interruption and TSA failure stop the simulated flow.",
  "Abort and rollback drill leave the simulator in an explicit ABORTED state.",
  "Transcript event ordering and local hash-chain tampering can be tested.",
  "Evidence intake can fail closed when real-world records or independent verification receipts are absent.",
 ]
 human=[
  "Actual legal identity, authority, consent and physical presence of each participant.",
  "HSM authenticity, firmware, security boundary, dual control and real root-key generation/custody.",
  "Real root fingerprint independently retrieved and published by two distinct channel operators.",
  "Real CA policy, certificate chain, key custody and revocation responder identity/status.",
  "Real TSA identity, signature, time source, freshness, nonce and policy.",
  "Real monitor operators, infrastructure and control-domain independence.",
  "Actual witness independence, auditor independence and signed in-person transcript.",
  "Real evidence signatures and Repo32 production crypto validation; ReadinessProof owner acceptance.",
 ]
 return {"schema":"TrustCeremonyRehearsalGapReport/1","rehearsal_runs":runs,
  "what_rehearsal_proves":proved,"what_only_real_ceremony_can_prove":human,
  "threat_model":THREAT_MODEL,"repo32_gate_mapping":REPO32_GATE,
  "requirements":[r.__dict__ for r in REQUIREMENTS],"readiness_gap_mapping":READINESS_GAPS,
  "intake_completeness_template":completeness_checklist(),
  "live_evaluation":{"real_ceremony":"NOT_PERFORMED","production_trust":"NOT_VERIFIED",
   "readiness":"L0_BLOCKED","l1":"BLOCKED","l3":"NOT_REACHED","production_evidence_acceptance":"BLOCK"},
  "decision":"PASS_REHEARSAL_DESIGN_ONLY; PRODUCTION_TRUST_BLOCKED"}
