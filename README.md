# TrustCeremonyRehearsalProof — Repo33

## Purpose

Solve the software-solvable preparation problem before a real in-person production trust ceremony. Repo33 formalizes roles, separation of duties, ceremony sequence, stop conditions, evidence intake, participant preparation and rehearsal drills. It cannot create or prove real-world identity, custody, authority, independent witnesses or a production trust root.

**Live truth:** real ceremony NOT PERFORMED; production trust NOT VERIFIED; Readiness L0_BLOCKED; L1 BLOCKED; L3 NOT REACHED. Synthetic rehearsal never counts as production evidence.

## Offline commands

    python3 -m tcrp spec
    python3 -m tcrp rehearse
    python3 -m tcrp report
    python3 -m tcrp checklist
    python3 -m tcrp live-evaluate
    python3 -m tcrp validate-intake
    python3 -m tcrp verify-audit
    python3 -m tcrp build-bundle
    python3 -m tcrp verify-bundle
    python3 -m unittest discover -s tests -v
    ./ci.sh

Python standard library only. No package installs, network, production credentials, real keys/certificates/identities, device access or external connections.

## Formal participant model

Nine seats are specified: owner, root custodian, CA operator, TSA operator, monitor operator A, monitor operator B, witness A, witness B and auditor. Each seat has a distinct identity in the rehearsal model. The four-person critical separation floor is root custodian, CA operator, TSA operator and independent auditor; witness and monitor roles add separate independent controls. The simulator enforces all nine seats as distinct, a deliberately stricter rehearsal policy. No producer audits their own evidence; no witness witnesses their own action; monitor operators must have distinct operators, infrastructure and control domains.

The owner approves scope and attends; the root custodian controls HSM custody; CA and TSA operators control their respective services; monitor operators operate independent monitors; witnesses observe identity, fingerprint and custody; auditor independently verifies the complete record. Muse is a checkpoint recorder, not a physical witness or identity authority.

## Threat model

Participant absence/substitution; role conflation/collusion; root fingerprint substitution; custody break; stale/unavailable/forged TSA; monitor common-mode failure; witness conflict; auditor conflict; transcript alteration/replay/backdating; publication-channel compromise; evidence gaps; and synthetic-to-production misrepresentation.

## Rehearsal simulator

The command python3 -m tcrp rehearse runs nominal dry-run, missing participant, fingerprint mismatch, custody break and timestamp failure scenarios.

Each run is a deterministic state machine with hash-chained synthetic events. Failure injections stop the simulated ceremony and run a simulation-only rollback drill. No hardware is operated, no real custody is changed, no key material is generated, and no evidence is signed by real people.

## Evidence intake and Repo32

The production intake schema and validator define the future real evidence intake. Required records: signed ceremony transcript, custody log, two-channel fingerprint publication, CA certificate chain, authenticated revocation evidence, TSA token, monitor identity registry, independent audit and participant separation record.

The intake validator mirrors Repo32 accept_production_evidence fields: synthetic=false, independent review, INDEPENDENTLY_VERIFIABLE provenance, custody record, fingerprint cross-check and successful cryptographic verifications. It is a structural precheck only; Repo32 must independently verify the real signatures/certificates/revocation/TSA and ReadinessProof owners must accept their mapped evidence. Empty intake is intentionally BLOCKED.

## ReadinessProof mapping

- L1 Foundation: trust anchors and production identity remain BLOCKED until real root custody/fingerprint and independently verified production identity are evidenced.
- L2 Owner Authority: Muse checkpoint, David approval and AuthorityProof 3/3 are separate required owner-authority evidence; rehearsal does not create them.
- L3 Technical Assurance: independent witnesses, authenticated attestation, transparency checkpoint, signer binding and dependency policy remain NOT REACHED until evidence owners accept real artifacts.

## What rehearsal proves

It proves software control flow, role completeness checks, separation checks, stop behavior, abort/rollback behavior, transcript tamper detection, intake completeness rules and report generation under synthetic test cases.

## What only the real ceremony can prove

Actual participant legal identity and authority; physical presence; HSM authenticity and security boundary; real root key generation and custody; independently published fingerprints; real CA/TSA service identities and signed evidence; revocation status; independent monitor operators/domains; actual witness independence; auditor independence; and signed real ceremony records.

## Exact in-person sequence (not performed)

1. Schedule an approved secure facility; appoint the named role holders and independent observers.
2. Verify each participant's identity and authority in person; record role and conflict declarations without putting identity documents/secrets in this software.
3. Confirm four-person critical separation: root custodian, CA operator, TSA operator and independent auditor are different people. Keep witnesses and monitor operators independent of producers and each other.
4. Inspect approved HSM model/firmware/security boundary, tamper evidence, dual-control access, backup/recovery/destruction procedure and secure workstation/toolchain.
5. Conduct the approved root-key generation/custody ceremony inside the HSM boundary. Never export private key material into Repo33 or chat.
6. Independently derive and compare the root public-key fingerprint. Publish it via two separately administered authenticated channels and retrieve both receipts independently.
7. CA operator presents the real certificate chain and policy; auditor verifies signatures, path constraints, EKU, validity, algorithms and fingerprint binding using the approved production verifier.
8. Verify authenticated CRL/OCSP status, serial, freshness and revoked/suspended fail-closed behavior.
9. TSA operator presents signed timestamp tokens; auditor checks TSA identity, certificate chain, signature, policy, nonce, evidence digest, time source and freshness.
10. Enroll two independent monitors; verify operator, infrastructure and control-domain independence in person; record pinned public-key fingerprints and rotation/revocation procedures.
11. Witnesses and auditor independently review custody continuity, transcript, channel receipts, certificates, revocation, TSA and monitor evidence.
12. Collect signed evidence references and hashes into the production intake packet. Keep raw secrets and identity documents out of the bundle.
13. Submit to Repo32 cryptographic verification and each ReadinessProof evidence owner. L1/L2/L3 remain closed until owners accept independently verifiable evidence.

## Output

- examples/rehearsal-scenarios.json
- examples/rehearsal-gap-report.json
- examples/participant-readiness-checklist.json
- examples/live-ceremony-evaluation.json
- examples/empty-intake-decision.json
- examples/rehearsal-audit.jsonl
- examples/offline-rehearsal-bundle.json

All synthetic fixtures are visibly labeled and cannot satisfy production intake.
