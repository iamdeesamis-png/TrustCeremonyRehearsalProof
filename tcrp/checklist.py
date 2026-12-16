"""Generate printable participant preparation checklist; no real identities or secrets."""
from .spec import ROLE_RULES
COMMON=[
 "Bring government/organization-issued identity for in-person verification; do not send scans to rehearsal software.",
 "Confirm appointment, role authority, conflict disclosures and independent reporting line.",
 "Bring approved secure-facility access authorization and contact details for the ceremony coordinator.",
 "Do not disclose passwords, private keys, recovery shares or secret material to this checklist or chat.",
 "Review stop conditions: missing person, identity mismatch, role conflict, custody gap, fingerprint mismatch, stale TSA or unavailable verifier means STOP.",
]
HARDWARE=[
 "Approved HSM and documented model/firmware/security boundary; vendor documentation and tamper-evidence record.",
 "Dedicated trusted workstation, clean boot/media provenance, verified toolchain and offline evidence capture.",
 "Dual-control access devices and approved key ceremony procedures; no key export or key material in rehearsal files.",
 "Independent clock/time-source evidence and approved TSA certificate/policy validation procedure.",
 "Two independently administered publication channels, separate operator credentials and separately verifiable receipts.",
 "Two independent monitor deployments with distinct operators, infrastructure and control domains.",
 "Secure custody log, tamper-evident seals, evidence storage and approved backup/recovery/destruction procedures.",
]
CHANNELS=[
 {"channel":"Channel A","requirement":"Independently administered authenticated publication system; receipt and retrieval witnessed."},
 {"channel":"Channel B","requirement":"Different administrator, credentials, infrastructure and control plane; independently retrieve and compare."},
]
def generate():
 roles=[]
 for role,desc in ROLE_RULES.items():
  roles.append({"role":role,"responsibility":desc,"checklist":COMMON.copy()})
 return {"schema":"ParticipantReadinessChecklist/1","status":"PREPARATION_ONLY",
 "named_seats":{"David":"Owner/approver: attend in person, verify scope and final evidence packet; no remote simulation counts as approval.",
 "Muse":"Checkpoint recorder: preserve receipt references and stop-state; does not attest physical identity or custody.",
 "Independent witnesses":"Attend physically, verify participant separation, fingerprint comparison and custody continuity; do not witness own actions."},
 "role_checklists":roles,"hardware":HARDWARE,"fingerprint_publication_channels":CHANNELS,
 "stop_conditions":["Any required participant absent or substituted","Any role overlap or undisclosed conflict",
 "HSM/custody access not under dual control","Fingerprint mismatch or either publication channel unavailable",
 "CA path/policy validation failure","Revocation unavailable, stale or revoked","TSA identity/signature/time/nonce failure",
 "Monitor operator, infrastructure or control-domain independence unproven","Auditor cannot independently reproduce checks"],
 "never_collect":["Passwords","Private keys","Recovery shares","Authentication codes","Unredacted identity documents","Personal secrets"]}
