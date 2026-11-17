# Changelog

All notable changes to this project are documented here. Format follows Keep a Changelog. Version 0.1.0 is the first release.

## [0.1.0] - 2026-11-11

### Added

- `run`, `verify`, `demo` and `version` commands.
- AST-only discovery of top-level and class-static functions in a declared module.
- Deterministic seeded probe generation from annotations and an optional JSON contract.
- Dual-revision execution in `python -I -S -B` children with environment scrubbing, socket and subprocess guards, rlimits, per-probe timers, wall-clock timeout and process-group termination.
- Canonical outcome comparison with `IDENTICAL`, `VALUE_CHANGED`, `EXCEPTION_CHANGED`, `IMPORT_DIVERGENCE`, `INCOMPARABLE` and interface churn kinds.
- Versioned canonical `report.json` with sha256 integrity digest, input manifest over all regular files, coverage gaps and limitations.
- `unittest` regression oracle generation that passes on base, fails on head, and survives deletion of base.
- `verify` with canonical serialization, schema and tool version checks, and optional revision re-hash.
- `--sandbox-cmd` adapter for OS-level confinement.
- 66-test standard-library suite, 11-round review harness, golden behavior freeze and docs gate.
- Architecture review applying the deep-module vocabulary from `improve-codebase-architecture` with byte-identical golden verification.
- Research memos: novelty scout, competitor verification, threat model v2 and star-scale reality.

### Fixed during review

Rejected work units and their fixes are recorded in `REVIEW_LOG.md`. Eleven defects were found and fixed before freeze, including a generated-test injection crash, `NaN` in contract files, hidden payloads escaping the manifest, unbounded contract vectors, an unbounded parent wait, and a false claim that reordering was detected.

### Known limitations

Documented in `README.md` and `SECURITY.md`. The tool executes untrusted code; a Python child process is not a security boundary. No OS sandbox ships in-tree. No signing envelope. Coverage is a heuristic. Global novelty and star counts cannot be guaranteed.
