# Agent Roster and Accountability

The user asked for specialized agents. This environment provides one real sub-agent type (`deep_research`) plus the manager's own sandbox execution. So the roster is implemented as **role-structured work units**: research roles are real delegated sub-agents, engineering roles are real scripts and shells executed by the manager. No role is a fictional persona reporting imaginary work. Every acceptance line below names a command that can be run.

| # | Role | Mechanism | Deliverable | Acceptance command | Reject condition |
|---|---|---|---|---|---|
| A1 | Market & Novelty Scout | `deep_research` sub-agent | `research/novelty-scout.md` | manager reads memo, checks ≥5 named competitors with URLs | No competitors, no URLs, or agreeable tone -> REWORK |
| A2 | Distribution Analyst | `deep_research` sub-agent | `research/star-reality.md` | manager checks denominator + explicit verdict | Star count presented as a plan -> REWORK |
| A3 | Adversarial Security Auditor | `deep_research` sub-agent | `research/threat-model-v2.md` | manager checks Top-12 + limitations wording | **REJECTED v1**: modeled a static scanner, wrong trust boundary. Reworked to intentional child execution. |
| A4 | Competitor Verifier | `deep_research` sub-agent | `research/competitor-verification.md` | manager checks RealDiff primary evidence + falsifiable head-to-head | Claim left as "strong" without disproof attempt -> REWORK |
| A5 | Architect | manager | `DESIGN.md`, `GLOSSARY.md`, `docs/adr/*` | `python -m blindspot version` | Interface not written down -> REWORK |
| A6 | Implementer | manager + sandbox | `blindspot/*.py`, `pyproject.toml` | `python -m unittest discover -s tests -v` | Any failure -> REWORK, no exceptions |
| A7 | Test Engineer | manager + sandbox | `tests/*`, `fixtures/*` | full suite exit 0, plus generated-oracle test | Tests that only assert happy paths -> REWORK |
| A8 | Security Auditor (automation) | `tools/audit.py` | `REVIEW_LOG.md` rounds R1-R8 | real command output pasted into log | Claim without fresh command output -> REJECT (verification-before-completion) |
| A9 | Architecture Refactorer | manager + skill method | `docs/architecture-review.html`, refactored modules | `python tools/golden.py check` byte-identical | Any canonical output diff -> REJECT and revert |
| A10 | Release & Docs | manager | README, SECURITY, CONTRIBUTING, CHANGELOG, LICENSE | `python tools/check_docs.py` | Docs claim a capability with no test -> REWORK |

## Manager protocol

1. **Evidence before claims.** A sub-agent reporting "success" is not verification. The manager opens the file and runs the acceptance command. Borrowed from `obra/superpowers/verification-before-completion`.
2. **Reject in public.** Rejected work is logged with the reason, the fix, and a fresh re-run. Two real rejects occurred in this project: A3 v1 (wrong threat model) and the Round-1 candidate concept A (crowded market).
3. **No silent scope expansion.** Out-of-scope features from `PLAN.md` are not added to pass a round.
4. **Behavior preservation is a gate, not a hope.** Architecture work runs the frozen golden suite before and after; a single byte of difference rejects the refactor.
5. **Prose gate.** Docs and README are checked against `stop-slop` rules (no throat-clearing, no binary contrasts, no vague declaratives, no em dashes).

## Handoff rule

Each role writes files, not status messages. If a role cannot run its acceptance command, it says so and the manager does not mark the gate green.
