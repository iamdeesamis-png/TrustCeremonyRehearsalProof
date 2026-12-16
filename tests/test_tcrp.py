import copy,json,unittest,tempfile
from pathlib import Path
from tcrp.spec import REQUIRED_DISTINCT_ROLES,validate_participants,REQUIREMENTS,READINESS_GAPS
from tcrp.simulator import Rehearsal,synthetic_participants,validate_rehearsal_artifact
from tcrp.intake import validate_intake,completeness_checklist,REQUIRED_EVIDENCE
from tcrp.checklist import generate
from tcrp.report import build_report
from tcrp.audit import Audit
ROOT=Path(__file__).resolve().parents[1];FX=ROOT/"fixtures/synthetic"
class TCRPTests(unittest.TestCase):
 def test_role_spec_has_all_roles(self):
  self.assertEqual(len(REQUIRED_DISTINCT_ROLES),9);self.assertIn("root_custodian",REQUIRED_DISTINCT_ROLES)
 def test_nominal_rehearsal_completes_only_as_rehearsal(self):
  r=Rehearsal().run();self.assertEqual(r["decision"],"PASS_REHEARSAL_ONLY")
  self.assertTrue(r["synthetic"]);self.assertFalse(r["production_performed"]);self.assertFalse(r["production_trust_verified"])
  self.assertTrue(validate_rehearsal_artifact(r)["valid"])
 def test_missing_participant_aborts(self):
  r=Rehearsal("missing_participant").run();self.assertEqual(r["state"],"ABORTED")
  self.assertIn("PARTICIPANT_PREFLIGHT_FAILED",r["abort_reason"])
 def test_duty_conflation_rejected(self):
  p=synthetic_participants();p[1]["person_id"]=p[0]["person_id"]
  self.assertTrue(any(x.startswith("DUTY_CONFLATION") for x in validate_participants(p)))
  r=Rehearsal(participants=p).run();self.assertEqual(r["state"],"ABORTED")
 def test_simulator_uses_noncryptographic_synthetic_credential_labels(self):
  p=synthetic_participants()
  self.assertTrue(all(x["credential_kind"]=="NON_CRYPTOGRAPHIC_REHEARSAL_LABEL" for x in p))
  self.assertTrue(all(x["credential_ref"].startswith("SYNTH-CRED-") for x in p))
  self.assertFalse(any("private_key" in x or "secret" in x for x in p))
 def test_real_or_unlabeled_credential_rejected_by_rehearsal(self):
  p=synthetic_participants();p[0]["credential_kind"]="REAL_CREDENTIAL"
  self.assertIn("PARTICIPANT_SYNTHETIC_CREDENTIAL_INVALID",validate_participants(p))
 def test_missing_role_detected(self):
  p=synthetic_participants()[:-1];self.assertTrue(any(x.startswith("PARTICIPANT_MISSING") for x in validate_participants(p)))
 def test_fingerprint_mismatch_aborts(self):
  r=Rehearsal("fingerprint_mismatch").run();self.assertEqual(r["abort_reason"],"FINGERPRINT_MISMATCH")
  self.assertIn("rollback_drill",[e["step"] for e in r["events"]])
 def test_custody_break_aborts(self):
  r=Rehearsal("custody_break").run();self.assertEqual(r["abort_reason"],"CUSTODY_CHAIN_BREAK")
 def test_timestamp_failure_aborts(self):
  r=Rehearsal("timestamp_failure").run();self.assertEqual(r["abort_reason"],"TSA_UNAVAILABLE_OR_STALE")
 def test_abort_never_claims_production(self):
  for scenario in ("missing_participant","fingerprint_mismatch","custody_break","timestamp_failure"):
   r=Rehearsal(scenario).run();self.assertFalse(r["production_performed"]);self.assertFalse(r["production_trust_verified"])
   self.assertTrue(validate_rehearsal_artifact(r)["valid"])
 def test_forged_rehearsal_claiming_production_blocked(self):
  r=Rehearsal().run();r["production_performed"]=True
  self.assertIn("REHEARSAL_CLAIMS_PRODUCTION_PERFORMED",validate_rehearsal_artifact(r)["errors"])
 def test_forged_event_provenance_blocked(self):
  r=Rehearsal().run();r["events"][0]["production_performed"]=True
  self.assertIn("REHEARSAL_EVENT_CHAIN_INVALID",validate_rehearsal_artifact(r)["errors"])
  self.assertIn("REHEARSAL_EVENT_PROVENANCE_INVALID",validate_rehearsal_artifact(r)["errors"])
 def test_transcript_tampering_blocked(self):
  r=Rehearsal().run();r["events"][0]["detail"]="tampered"
  self.assertFalse(validate_rehearsal_artifact(r)["valid"])
 def test_all_required_production_intake_artifacts_listed(self):
  self.assertEqual(len(REQUIRED_EVIDENCE),9)
 def test_empty_real_intake_template_blocks(self):
  p=json.loads((FX/"empty-production-intake-template.json").read_text())
  r=validate_intake(p,[])
  self.assertFalse(r["accepted"]);self.assertIn("REAL_CEREMONY_NOT_CONFIRMED",r["errors"])
  self.assertIn("REPO32_CRYPTOGRAPHIC_VERIFICATION_MISSING_OR_FAILED",r["errors"])
 def test_synthetic_evidence_cannot_enter_production(self):
  p=json.loads((FX/"empty-production-intake-template.json").read_text());p["synthetic"]=True
  self.assertIn("SYNTHETIC_OR_UNDECLARED_EVIDENCE",validate_intake(p,[])["errors"])
 def test_missing_evidence_fails_closed(self):
  p=json.loads((FX/"empty-production-intake-template.json").read_text())
  errors=validate_intake(p,[])["errors"]
  self.assertTrue(any(x.startswith("EVIDENCE_MISSING") for x in errors))
 def test_checklist_has_two_independent_channels(self):
  c=generate();self.assertEqual(len(c["fingerprint_publication_channels"]),2)
  self.assertEqual(c["status"],"PREPARATION_ONLY")
 def test_checklist_never_requests_secrets(self):
  c=generate();self.assertTrue(c["never_collect"]);self.assertTrue(any("Private keys" in x for x in c["never_collect"]))
 def test_report_separates_rehearsal_and_human_proof(self):
  r=build_report();self.assertGreaterEqual(len(r["what_only_real_ceremony_can_prove"]),7)
  self.assertEqual(r["live_evaluation"]["real_ceremony"],"NOT_PERFORMED")
 def test_repo32_gate_mapping_present(self):
  r=build_report();self.assertIn("fingerprint_crosscheck",r["repo32_gate_mapping"])
 def test_readiness_l1_l3_mapping_present(self):
  self.assertIn("L1_FOUNDATION",READINESS_GAPS);self.assertIn("L3_TECHNICAL_ASSURANCE",READINESS_GAPS)
 def test_audit_hash_chain(self):
  with tempfile.TemporaryDirectory() as d:
   a=Audit(Path(d)/"audit.jsonl");a.append({"event":"x","scenario":"nominal","decision":"PASS","reason":"test","secret":"DO_NOT_LOG"})
   self.assertTrue(a.verify()["valid"]);self.assertNotIn("DO_NOT_LOG",(Path(d)/"audit.jsonl").read_text())
 def test_audit_tamper_detected(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"audit.jsonl";a=Audit(p);a.append({"event":"x"});p.write_text(p.read_text().replace('"x"','"y"'))
   with self.assertRaises(ValueError):a.verify()
 def test_fuzz_participant_inputs_fail_closed(self):
  for x in (None,True,{},[],0,"x"):
   self.assertTrue(validate_participants(x))
 def test_fuzz_intake_inputs_fail_closed(self):
  for x in (None,True,{},[],0,"x"):
   self.assertFalse(validate_intake(x)["accepted"])
 def test_fuzz_rehearsal_report_inputs_fail_closed(self):
  for x in (None,True,{},[],0,"x"):
   self.assertFalse(validate_rehearsal_artifact(x)["valid"])
 def test_four_person_core_is_explicit_and_distinct(self):
  from tcrp.spec import FOUR_PERSON_CORE
  self.assertEqual(len(FOUR_PERSON_CORE),4)
  p=synthetic_participants();self.assertFalse(validate_participants(p))
 def test_four_person_core_conflation_has_specific_error(self):
  p=synthetic_participants()
  by={x["role"]:x for x in p}
  by["ca_operator"]["person_id"]=by["root_custodian"]["person_id"]
  self.assertIn("FOUR_PERSON_CORE_NOT_DISTINCT",validate_participants(p))
 def test_integration_rehearsal_event_order_and_terminal_state(self):
  r=Rehearsal().run()
  steps=[x["step"] for x in r["events"]]
  self.assertLess(steps.index("fingerprint_compared"),steps.index("ca_chain_rehearsed"))
  self.assertEqual(steps[-1],"rehearsal_closed")
 def test_fuzz_unknown_role_blocked(self):
  p=synthetic_participants();p[0]["role"]="root_admin_unbounded"
  self.assertIn("PARTICIPANT_ROLE_UNKNOWN",validate_participants(p))
 def test_duplicate_role_blocked(self):
  p=synthetic_participants();p[1]["role"]=p[0]["role"]
  self.assertIn("PARTICIPANT_ROLE_DUPLICATED",validate_participants(p))
 def test_rollback_is_simulation_only(self):
  r=Rehearsal("custody_break").run();e=next(x for x in r["events"] if x["step"]=="rollback_drill")
  self.assertIn("Simulation reset only",e["detail"])
 def test_readiness_checklist_contains_stop_conditions(self):
  self.assertGreaterEqual(len(generate()["stop_conditions"]),8)
if __name__=="__main__":unittest.main(verbosity=2)
