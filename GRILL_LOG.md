# Self-Grilling Log — design tree, three rounds

Method: `obra/superpowers` brainstorming (design before code) + `mattpocock/skills` `grilling` (frontier of questions per round, recommended answer with each question, no silent assumptions). The user delegated the decisions to the team, so the manager answered its own frontier and recorded every rejected branch.

## Round 1 — the frontier that decides what gets built

**Q1 — What is the actual job to be done?** Recommended: "let a human review an AI-produced code change in minutes instead of guessing". Accepted. Everything below is measured against this, not against star counts.

**Q2 — Is '105k stars' an engineering requirement?** Recommended: no. Reject as a plan; keep as an aspiration with conditions. Research confirmed 132 repos out of ~32.6M crossed 100k and that distribution events dominate. Accepted. Round-2 Q4 follows.

**Q3 — Can 'the function does not exist in the world' be verified?** Recommended: no. Replace with a falsifiable, evidence-checked gap and a head-to-head disproof test. Accepted. This is why two research agents were tasked with trying to destroy the idea.

**Q4 — Which of three candidate concepts survives?** Three candidates were put to the novelty scout:
- A: offline SKILL.md / agent-skill package verifier.
- B: differential behavior-change / oracle generator.
- C: least-privilege capability firewall for coding agents.

Recommended answer at the time: A, because it is the most timely (300k-star skill repos, HIGH-risk hook audits). **Rejected after the scout returned.** A is crowded: Nyuway Skill Scanner, SkillTotal, Vetskill, Skill Quality Suite, hol-guard and registry audits already cover offline SKILL.md rules. C is crowded at the enforcement layer (firejail, bubblewrap, Landlock, eunox, Stroq, MCP gateways). B survived, but only in narrow form.

**Q5 — Does the surviving concept need to execute untrusted code?** Recommended: yes, and that changes the entire security design. Accepted. The first threat-model memo was briefed for a *static* scanner and was **REJECTED as off-target**; a v2 memo was commissioned for intentional child execution. This rejection is recorded in `WORKFLOW.md`.

## Round 2 — the frontier uncovered by Round 1

**Q1 — Is 'behavior-change detector' itself novel?** Recommended: no. RealDiff already executes both revisions and diffs runtime values. Rejected as positioning. Accepted repositioning: **commit-ready regression-oracle compiler**.

**Q2 — What exactly does RealDiff not do?** Recommended: it uses existing tests as the stimulus, does not synthesize inputs from declared signatures, does not lock base values into a portable oracle, and does not emit a committable failing test. A second agent verified this and downgraded the differentiation from "strong" to "medium but real", flagging EvoSuite, Schemathesis and MaruCheck as the strongest disproofs. Accepted; claim language tightened to "not identified in public evidence".

**Q3 — What is the minimum artifact that proves the difference?** Recommended: a generated `unittest` test that asserts a BASE-derived value, fails on HEAD, and runs after BASE is deleted. Accepted as Gate G3. Without it the project is a thin snapshot wrapper and must be repositioned.

**Q4 — What should the first release be measured by?** Recommended: time-to-first-success, determinism, zero deps, test pass rate, docs completeness, contributor time-to-first-PR. Accepted (star memo section 9). Rejected: any star-count milestone in the roadmap.

**Q5 — Which language and dependency policy?** Recommended: Python 3.10+, stdlib only, generated tests on `unittest` (also pytest-collectable). Accepted: zero install friction, and it makes Gate G1 and G6 testable in this environment where pytest/hypothesis/ruff are absent.

**Q6 — How will untrusted code be contained?** Recommended: never import in parent; `-I -S -B` children; scrubbed env; socket guard; rlimits; wall-clock timeout with process-group kill; output caps; plus an explicit `--sandbox-cmd` adapter for an OS-level sandbox. Accepted with the honest caveat that pure Python is defense in depth, not a boundary (`SECURITY.md`).

## Round 3 — the frontier uncovered by Round 2

**Q1 — Where does the seam go?** Recommended: behind a `Runner` interface, so a direct-subprocess adapter, a sandbox-wrapped adapter and an in-memory fake for tests all satisfy it. Accepted; it makes "two adapters = a real seam" true rather than hypothetical.

**Q2 — What can the report honestly claim?** Recommended: identity, byte hashes, config, findings, coverage, limitations; never "safe to install", never "signature" for a digest. Accepted (threat model v2 R10-R12).

**Q3 — How do we stop generated test code from becoming an injection sink?** Recommended: identifier allow-list, JSON-literal serialization only, `ast.parse` the generated file, reject any disallowed node, no `eval`/`exec` on user strings. Accepted; turned into review round R2 tests.

**Q4 — How do we prove architecture refactoring changed no function?** Recommended: freeze a golden suite of canonical CLI outputs before refactoring, then require byte-identical outputs after. Accepted as Gate G9. Refactor work is rejected on any diff.

**Q5 — How strict is the manager?** Recommended: every deliverable has an explicit acceptance command; a sub-agent report is evidence, not proof; any round that finds a defect produces a REJECT entry, a fix, and a fresh re-run. Accepted. `REVIEW_LOG.md` records the rejects.

## Frontier check

No open branch remains unrecorded. Decisions that could not be settled by lookup (novelty, star outcome, runtime safety) are recorded as explicit limitations rather than silently assumed. Design approved by the manager on 2026-11-11; implementation unlocked.
