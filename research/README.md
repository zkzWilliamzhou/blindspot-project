# Research memos

These four memos came from the research work units in `AGENTS.md`. They are evidence, not marketing copy. Read them before changing the product's positioning.

| File | Role | What it actually concluded |
|---|---|---|
| `novelty-scout.md` | Market & Novelty Scout | Rated three candidate concepts. The SKILL.md verifier and the capability firewall are crowded. Differential behavior diffing is only partially open. |
| `competitor-verification.md` | Competitor Verifier | Head-to-head with RealDiff, EvoSuite, Schemathesis, snapshot tools and MaruCheck. Downgraded the novelty claim from "strong" to "medium but real" and set the falsifiable acceptance test. |
| `threat-model-v2.md` | Adversarial Security Auditor | Threat model for a tool that **intentionally executes untrusted code** in child processes. Contains the Top-12 gating requirements and the `SECURITY.md` wording. |
| `star-reality.md` | Distribution & Reality Analyst | 132 of ~32.6M starred repos crossed 100k. 105k stars is an aspiration, not a plan. Defines the leading indicators the release is measured against. |

`assets/` holds the two figures and the sample CSV generated with the memos. Paths inside the memos are relative to this directory.

## Rejected memo

An earlier `threat-model.md` modeled a **static scanner that never executes untrusted content**. That was the wrong trust boundary: `blindspot` imports and runs the target package in child interpreters on purpose. The manager rejected it and commissioned `threat-model-v2.md`. The reject and its reason are recorded in `REVIEW_LOG.md` (reject 3). The rejected memo is not shipped here, because shipping a contradictory trust model next to `SECURITY.md` would mislead a reviewer.

## Evidence limits

- Global novelty cannot be proven by web search. No matching public result is not proof that no private, closed or differently named tool exists.
- Star counts are a snapshot. Repositories get renamed, transferred, archived and deleted.
- Several competitor repository pages were inaccessible during research. Claims that depend on them are labeled unverified in `competitor-verification.md`.
- The memos describe the state of public evidence on 2026-11-10/11. They are not a live registry.

## The claim that survives

Public evidence checked for v0.1 did not identify a tool that closes this loop: **a declared interface plus a base/head pair produces generated inputs, a base-derived oracle, and a committed regression test that fails on head with no access to base**. `R10` in `tools/audit.py` is the head-to-head gate. If the generated test ever fails to fail on head, the differentiation collapses and the project must be repositioned.
