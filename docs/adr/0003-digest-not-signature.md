# ADR-0003: The report carries an integrity digest, not a signature

Status: accepted, 2026-11-11

## Context

A report is copied into CI artifacts and PRs. Users want to know it was not edited after generation. There is no key distribution, signing ceremony, revocation policy or trust root in v0.1.

## Decision

`report.json` carries `integrity.digest`, a sha256 over the canonical encoding of the report with the `integrity` field removed. `verify` recomputes it and optionally re-hashes base/head against `input_manifest`. Schema version is inside the digest, so a downgrade is detected.

## Consequences

The integrity digest is **NOT a signature**. It is a sha256 hash. It detects accidental byte changes, non-canonical serialization, truncation, reorder and replay of a stale schema or tool version. It does **not** prove who produced the report, that the runner was trustworthy, or that no probe was skipped. No documentation may call it a signature. Authenticity needs a separate signing envelope and key policy, listed as out of scope for v0.1.
