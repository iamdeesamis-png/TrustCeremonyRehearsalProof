# Security and non-production boundary

- Python standard library only. No network, installs, external services, phone, accounts or permissions.
- No real keys, certificates, identities, credentials, HSM actions or production connections are created.
- Synthetic participant IDs are test labels, not people or identity claims.
- Simulator events use local SHA-256 hash chaining for tamper detection, not digital signatures, attestation or proof of physical events.
- Rollback only resets simulated state; it never attempts to roll back a real key ceremony or custody record.
- Production intake requires synthetic=false, ceremony_performed=true, independent provenance, complete artifact references/hashes, custody continuity, two-channel fingerprint agreement, fresh revocation/TSA, monitor independence, independent review and successful Repo32 cryptographic verification.
- Structural intake validation is not proof of authenticity. Repo32 must independently verify real artifacts; ReadinessProof owners must separately accept their evidence.
- Audit uses a strict allowlist and excludes participant names, identity references, documents, secrets and key material.
- The rehearsal bundle contains only synthetic reports, schema templates, checklists and redacted audit metadata.
- Live evaluation remains NOT PERFORMED / NOT VERIFIED / L0_BLOCKED / L1 BLOCKED / L3 NOT REACHED.
- Deployment, execution, release, GitHub, commits, pushes, publication, spend and external sends are out of scope and disabled.
