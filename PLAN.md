# blindspot — Plan (v0.1)

## The one-line job

> Your AI agent changed 12 behaviors. Your tests cover 3. `blindspot` shows the other 9 and writes the missing tests.

## What the program is

`blindspot` is a **commit-ready regression-oracle compiler**. Given two directories holding the base and head revisions of a Python package, it:

1. discovers declared public callables by parsing source with `ast` (never importing target code in the parent process),
2. deterministically generates probe inputs from type annotations or a small JSON contract,
3. executes every probe against both revisions in separate short-lived, resource-limited child interpreters,
4. compares canonical outcomes,
5. emits a versioned deterministic JSON report, a Markdown report, an integrity digest, and **generated `unittest` regression tests that encode BASE behavior** — tests that pass on base and fail on head, and remain runnable after base is gone.

## The gap (narrow, falsifiable, evidence-checked)

RealDiff already builds two revisions, instruments existing tests, and diffs runtime arguments/returns (`findings.json`, `realdiff.trace/1`) — it is the strongest direct competitor. Hypothesis/QuickCheck/Schemathesis already generate inputs; EvoSuite already generates asserted tests; snapshot tools already write baselines; MaruCheck already keeps a human-owned contract. No verified public evidence was found for a single tool that closes the loop: **declared interface + base/head pair -> auto-generated inputs -> base-derived oracle -> committed, base-independent failing regression test**. That is the claim. It is "not identified in public evidence", not "does not exist". If a head-to-head with RealDiff cannot show a generated, committable failing test, the novelty claim collapses and the project must be repositioned.

Sources: `research/novelty-scout.md`, `research/competitor-verification.md`.

## Honest constraints

- **105k stars is an aspiration, not a plan.** 132 of ~32.6M starred repos crossed 100k; the outcome depends on distribution events outside our control. We optimize controllable leading indicators instead: one-command install, 30-second demo, deterministic output, zero runtime dependencies, full test suite, honest docs.
- **Global novelty cannot be proven.** Web search cannot rule out private, closed, or differently named tools.
- **This tool executes untrusted code.** A Python child process is not a security boundary. `SECURITY.md` states this verbatim and delegates real confinement to an OS sandbox/container. A `--sandbox-cmd` adapter hook exists for that purpose.
- **Static analysis and differential probing are incomplete.** The report always states coverage and limitations. A `PASS` means "no enabled rule matched under recorded config and coverage", never "safe".

## Scope of v0.1

In: Python 3.10+, stdlib only, top-level and class-static functions with supported annotations, JSON contract, deterministic probes, subprocess isolation, canonical comparison, generated `unittest` tests, JSON/Markdown reports, `verify`, `demo`.

Out: multi-language support, git-ref resolution (directories only in v0.1), full taint analysis, cryptographic signing, network access, third-party runtime dependencies, automatic approval of generated tests.

## Acceptance gates

| Gate | Requirement | Proof |
|---|---|---|
| G1 | Installable and runnable with no network and no third-party deps | `python -m blindspot version` on clean interpreter |
| G2 | 30-second demo | `python -m blindspot demo` produces a report and a failing generated test |
| G3 | Generated test is a real oracle | passes on base, fails on head, with base deleted still runnable |
| G4 | No target import / no untrusted execution in parent | AST audit + runtime assertion |
| G5 | Child containment controls present and tested | env scrub, socket guard, rlimits, wall-clock timeout, process-group kill, output cap |
| G6 | Deterministic | byte-identical `report.json` across cwd, locale, TZ, hash seed, walk order |
| G7 | Integrity | `verify` detects tamper, truncation, reorder, replay, schema downgrade |
| G8 | 8+ review rounds | `REVIEW_LOG.md` with real commands, real findings, real fixes, real re-runs |
| G9 | Architecture deepening without behavior change | golden suite byte-identical before/after `docs/architecture-review.html` |
| G10 | Honest docs | README, SECURITY, CONTRIBUTING, CHANGELOG, LICENSE, ADRs, method manifest |

## Roadmap beyond v0.1 (not built, explicitly not claimed)

git-ref support, plugin probe strategies, SARIF export, OS-sandbox adapters (bubblewrap/Landlock), signature envelope with real key policy, more languages, CI action.
