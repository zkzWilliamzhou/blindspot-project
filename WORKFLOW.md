# Workflow

```
[A1 Novelty Scout] ─┐
[A2 Star Reality]  ─┼─> [Manager: read + grade memos] ─> REJECT A3 v1
[A3 Threat Model ] ─┤                                        │
[A4 Competitor  ]  ─┘                                        v
                                                    [A3 v2 + A4 rework]
                                                            │
                    ┌───────────────────────────────────────┘
                    v
              [Self-grilling: GRILL_LOG.md, 3 rounds]
                    │
                    v
              [A5 Architect: DESIGN.md, GLOSSARY.md, ADRs]
                    │
                    v
              [A7 Test Engineer: tests + fixtures first]
                    │
                    v
              [A6 Implementer: v0.1 monolith]
                    │
                    v
        ┌───────────┴───────────┐
        │  REVIEW GATE (A8)     │  R1 functional, R2 adversarial, R3 static,
        │  8+ rounds, real      │  R4 security, R5 determinism, R6 resource,
        │  commands, defects    │  R7 CLI/compat, R8 integrity, R9 golden,
        │  -> REJECT -> fix     │  R10 end-to-end, R11 docs/supply-chain
        └───────────┬───────────┘
                    │ all gates green
                    v
        [Freeze golden suite: tools/golden.py freeze]
                    │
                    v
        [A9 Architecture Refactorer: improve-codebase-architecture method]
                    │  vocabulary: module / interface / depth / seam / adapter /
                    │  locality / leverage; deletion test; interface is test surface
                    v
        [tools/golden.py check: byte-identical?] ── NO ──> REJECT + revert
                    │ YES
                    v
        [A10 Release & Docs] ──> package ──> deliver
```

## Gates that block progress

- No code before the design doc is approved by the manager (brainstorming hard gate).
- No completion claim before a fresh verification command in the same work unit.
- No architecture refactor before the golden suite is frozen.
- No delivery with any red gate.

## Real rejects logged in this run

| Item | Why rejected | Action |
|---|---|---|
| Concept A (SKILL.md verifier) | Novelty scout found ≥5 direct competitors | Killed, replaced by narrowed concept B |
| Concept C (capability firewall) | Enforcement layer crowded | Killed |
| A3 threat-model v1 | Modeled a static scanner; the chosen tool executes untrusted code | Re-commissioned as `threat-model-v2.md` |
| Novelty memo's "strong" differentiation | Competitor verifier found RealDiff does dual-runtime diffing and EvoSuite generates asserted tests | Claim downgraded to medium; positioning narrowed to commit-ready oracle compiler |
| Star count in roadmap | Distribution analyst: 132/32.6M repos, outcome not controllable | Replaced with leading indicators |
