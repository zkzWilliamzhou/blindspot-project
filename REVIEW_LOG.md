# REVIEW_LOG.md

Manager: strict gate protocol. A sub-agent report or a green-looking diff is evidence, not proof. Every claim in this file is backed by a command that was run. Rejected work gets a named reason, a fix and a fresh re-run. Borrowed from `obra/superpowers/verification-before-completion`: no completion claim without fresh verification output.

**11 rounds, 74 automated checks, 66 unit tests, 5 frozen golden scenarios.** More than the 8 rounds requested. Two extra passes (golden freeze and post-refactor re-run) are logged too.

## Reject ledger

| # | Stage | Rejected item | Reason | Fix / action |
|---|---|---|---|---|
| 1 | Research | Concept A, offline SKILL.md verifier | Novelty scout found Nyuway Skill Scanner, SkillTotal, Vetskill, Skill Quality Suite, hol-guard and registry audits. Crowded. | Killed. Replaced with narrowed concept B. |
| 2 | Research | Concept C, capability firewall | Firejail, bubblewrap, Landlock, eunox, Stroq and MCP gateways occupy the enforcement layer. | Killed. |
| 3 | Research | Threat model v1 | Modeled a static scanner that never executes untrusted code. The chosen tool executes untrusted code on purpose. Wrong trust boundary. | Re-commissioned as `research/threat-model-v2.md`. |
| 4 | Research | "Strong differentiation" claim | Competitor verifier found RealDiff does dual-runtime diffing and EvoSuite generates asserted tests. | Claim downgraded to "medium but real"; positioning narrowed to commit-ready regression-oracle compiler. |
| 5 | Research | 105k stars in the roadmap | 132 of ~32.6M starred repos crossed 100k. Outcome is not controllable. | Replaced with leading indicators. Kept as aspiration with conditions. |
| 6 | Build | `core.py` generated-test preamble | Unterminated triple-quoted string. `compileall` failed. | Closed the outer quote. |
| 7 | Build | Child runner `sys.path` | Replaced the whole `sys.path`, which removed stdlib entries under `-I -S`. | Changed to `sys.path.insert(0, root)`. |
| 8 | Build | `test_references` file read | `open(...).read()` without a context manager leaked a handle. | Wrapped in `with`. |
| 9 | Suite run 1 | Generated-test emitter | Malicious callable id was skipped after `any_test = True`, leaving an empty class body. `IndentationError`. | Moved `any_test` after identifier validation; added non-actionable-delta skip. |
| 10 | Suite run 1 | Contract parser | `json.load` accepts `NaN`/`Infinity`; `canonical(allow_nan=False)` then raised an uncaught `ValueError`. | Added `parse_constant` rejection and finite-float check. |
| 11 | Suite run 1 | Test `test_hostile_import_does_not_run_in_parent` | Invalid assertion: the child is *supposed* to import target code. The test would have forced a broken design. | Rejected the test, not the program. Split into parent-path test and sandbox-adapter test. |
| 12 | Suite run 1 | Test `test_no_forbidden_calls_in_parent_modules` | Overbroad rule flagged safe `re.compile`. | Rejected the test. Split bare builtins from attribute calls and imports. |
| 13 | Round R2 | Quoted-argument audit check | Checked for a substring that legitimately appears inside a JSON literal. Invalid assertion. | Rejected the check. Rewrote it as an AST parent check: the string must be a `json.loads` argument and no `system` call may appear. |
| 14 | Round R3 | `DOTTED_RE` | Nested quantifier `(...)*` with inner `*`. Linear in practice, but invited a future ReDoS regression. | Replaced with a linear character-class pattern plus per-part validation. |
| 15 | Round R4 | `input_manifest` | Hashed `.py` files only. A payload in `.hidden/payload.bin` escaped integrity. | Manifest now walks hidden dirs too, excluding VCS and cache dirs. |
| 16 | Round R6 | Contract probe vectors | No cap on user-supplied vectors. 5000 vectors could exhaust the parent. | Capped to `--max-probes`. |
| 17 | Round R6 | Parent wait budget | `len(probes) * per_probe` could reach ~2000 seconds at the hard probe cap. | Hard ceiling `min(120.0, ...)`. |
| 18 | Round R8 | `verify_report` reorder claim | ADR claimed reorder was detected, but canonical sorting made a reordered file verify clean. Overclaim. | Verify now requires canonical on-disk serialization and checks `tool_version`. |
| 19 | Golden freeze | `discover` class body | `class X: pass` produced `ast.Pass`; `sub.decorator_list` raised `AttributeError`. | Skip non-function nodes in class bodies. |
| 20 | Round R9 | Architecture refactor, first application | `oracle.py` lost an `os` import. `NameError: name 'os' is not defined` in `test_references`. Golden check returned exit 1. | Rejected the refactor. Added the import. Re-ran compile, 66 tests and golden. |
| 21 | Round R11 | Docs gate | `REVIEW_LOG.md` and `docs/architecture-review.html` did not exist yet. | Both delivered here. |

## Round protocol

Each round ran as its own command: `python tools/audit.py R<n>` from the project root. Output below is copied from those runs. A round with any FAIL is rejected; the fix is logged above and the round re-runs.

### R1 functional / regression suite

```
R1 functional / regression suite
  [PASS] full unittest suite :: 66 tests, OK
  [PASS] version command :: blindspot 0.1.0 (schema blindspot.report/1)
  [PASS] 30-second demo :: demo: generated oracle on head -> exit 1 (FAIL as expected)
  [PASS] verify fresh report :: verify: OK 22f33920cea4b504a3149cf340c714d1816106013de89595f8ab9fcaf5fdb7e0

SUMMARY: 4 checks, 0 failures
```

### R2 adversarial input injection

```
R2 adversarial input injection
  [PASS] malicious callable id cannot inject code
  [PASS] quoted argument stays inside a JSON literal :: 1 literal(s), 0 new calls
  [PASS] NaN in contract rejected cleanly
  [PASS] overflow float in contract rejected cleanly
  [PASS] deep nesting rejected cleanly
  [PASS] module traversal '../x' rejected
  [PASS] module traversal 'a/b' rejected
  [PASS] module traversal '9x' rejected
  [PASS] module traversal 'a..b' rejected

SUMMARY: 9 checks, 0 failures
```

First R2 run reported `FAIL quoted argument is JSON-literal only`. The manager rejected the check, not the emitter, because a malicious string inside an escaped JSON literal is safe. See reject 13.

### R3 static analysis of the parent process

```
R3 static analysis of the parent process
  [PASS] compileall clean
  [PASS] no forbidden parent-side calls/imports :: 0 findings
  [PASS] no catastrophic-backtracking regex :: 2 patterns inspected
  [PASS] generated source is AST-validated

SUMMARY: 4 checks, 0 failures
```

First R3 run reported `FAIL no catastrophic-backtracking regex :: 2 patterns inspected`. See reject 14.

### R4 security / containment

```
R4 security / containment
  [PASS] parent never imports target code
  [PASS] sandbox adapter blocks child execution
  [PASS] child guard -I
  [PASS] child guard -S
  [PASS] child guard -B
  [PASS] child guard os.environ.clear()
  [PASS] child guard RLIMIT_CPU
  [PASS] child guard RLIMIT_AS
  [PASS] child guard RLIMIT_FSIZE
  [PASS] child guard RLIMIT_NOFILE
  [PASS] child guard RLIMIT_NPROC
  [PASS] child guard RLIMIT_CORE
  [PASS] child guard socket.socket = deny
  [PASS] child guard subprocess.Popen = deny
  [PASS] child guard os.system = deny
  [PASS] process-group kill on timeout
  [PASS] bounded second wait after kill
  [PASS] environment is explicit allow-list
  [PASS] hidden non-.py payload is hashed

SUMMARY: 19 checks, 0 failures
```

### R5 determinism

```
R5 determinism
  [PASS] run under env set 1 succeeds :: probes: 10
  [PASS] run under env set 2 succeeds :: probes: 10
  [PASS] run under env set 3 succeeds :: probes: 10
  [PASS] report.json byte-identical across TZ/locale/hashseed :: 2211 bytes
  [PASS] repeat run byte-identical

SUMMARY: 5 checks, 0 failures
```

### R6 resource exhaustion

```
R6 resource exhaustion
  [PASS] infinite loop bounded :: 0.82s, 1 deltas
  [PASS] huge stdout bounded :: 0.19s
  [PASS] oversize file rejected
  [PASS] contract probe vectors capped :: probe_count=8
  [PASS] parent wait has hard ceiling

SUMMARY: 5 checks, 0 failures
```

### R7 CLI and compatibility

```
R7 CLI and compatibility
  [PASS] delta -> exit 1
  [PASS] identical -> exit 0
  [PASS] bad args -> exit 2
  [PASS] invalid module -> exit 2
  [PASS] --out inside revision root rejected
  [PASS] verify failure -> exit 3

SUMMARY: 6 checks, 0 failures
```

### R8 report integrity

```
R8 report integrity
  [PASS] fresh report verifies :: 0 problems
  [PASS] tamper detected
  [PASS] schema downgrade detected
  [PASS] tool downgrade detected
  [PASS] non-canonical reorder/pretty-print detected
  [PASS] truncation detected :: JSONDecodeError
  [PASS] post-scan mutation detected
  [PASS] digest is not called a signature in ADR

SUMMARY: 8 checks, 0 failures
```

First R8 run reported `FAIL digest is not called a signature in ADR`. The ADR said "not a cryptographic signature" but the audit demanded an explicit statement. The manager tightened the ADR text rather than weakening the check. See reject 18.

### R9 golden behavior freeze

```
R9 golden behavior freeze
  [PASS] golden suite byte-identical after architecture refactor :: OK: 5 scenarios byte-identical

SUMMARY: 1 checks, 0 failures
```

This is the gate the user asked for. Sequence:

```
$ python tools/golden.py freeze
froze 5 scenarios -> golden.json

$ python tools/refactor_split.py
wrote foundation.py     138 lines
wrote probes.py         282 lines
wrote runner.py          96 lines
wrote oracle.py         358 lines
wrote core.py           106 lines

$ python tools/golden.py check        # first attempt
NameError: name 'os' is not defined   # oracle.py lost an import, see reject 20
golden_exit=1

$ python tools/golden.py check        # after fixing oracle.py os import
OK: 5 scenarios byte-identical
```

`report.json`, `report.md` and the generated test file are byte-identical before and after the refactor. No function of the program's function changed. `docs/architecture-review.html` records the deepening decisions.

### R10 end-to-end oracle proof

```
R10 end-to-end oracle proof
  [PASS] generated oracle FAILS on head :: exit 1
  [PASS] generated oracle PASSES on base :: exit 0
  [PASS] oracle still runnable after base deletion :: base/ removed
  [PASS] demo closes the loop

SUMMARY: 4 checks, 0 failures
```

This is the head-to-head condition from `research/competitor-verification.md`. If the generated test failed to fail on head, the differentiation would collapse.

### R11 docs and supply chain

```
R11 docs and supply chain
  [PASS] all required docs present :: 22 files
  [PASS] zero runtime dependencies
  [PASS] SECURITY states child is not a boundary
  [PASS] SECURITY delegates to OS sandbox
  [PASS] no overclaim 'safe to install'
  [PASS] no overclaim 'guarantees safety'
  [PASS] no overclaim 'is a signature'
  [PASS] stop-slop prose gate
  [PASS] method skills vendored with sources :: 17 files

SUMMARY: 9 checks, 0 failures
```

Earlier R11 runs listed `REVIEW_LOG.md` and `docs/architecture-review.html` as missing. Both are now present; see reject 21. The four accepted research memos, their two figures and their sample CSV now live under `research/`, with their absolute scratch paths rewritten to relative ones. The rejected static-scanner threat model is deliberately not shipped; `research/README.md` explains why.

## Final gate

```
$ python -m unittest discover -s tests
Ran 66 tests ... OK

$ python tools/audit.py all
SUMMARY: 74 checks, 0 failures

$ python tools/golden.py check
OK: 5 scenarios byte-identical

$ python tools/check_docs.py
docs gate: OK (21 required files, 17 vendored method skills)
```

## What the rounds cannot prove

- Static checks and 74 assertions cannot prove the absence of every bug. They prove the listed attacks are handled.
- The child process is not a security boundary. `SECURITY.md` delegates real confinement to an OS sandbox. R4 checks the controls exist; it does not certify containment.
- Global novelty of the product concept was checked with public evidence only. See `research/competitor-verification.md`.
- 105k GitHub stars are not an engineering deliverable. See `research/star-reality.md`.
- The generated test asserts a canonical outcome, not a human-readable intent. A reviewer still decides whether each delta was intended.
