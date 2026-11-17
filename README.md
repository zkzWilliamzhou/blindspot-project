# blindspot

Your agent changed 12 behaviors. Your tests cover 3. `blindspot` shows the other 9 and writes the missing tests.

`blindspot` compares two directories holding the base and head revisions of a Python package. It discovers declared functions by parsing source, generates deterministic probe inputs from type annotations, runs each probe against both revisions in isolated child interpreters, then emits a versioned report and a generated `unittest` file that encodes the **base** behavior. That file passes on base and fails on head. It still runs after you delete `base/`.

## Install

Python 3.10 or newer. No third-party packages, no network access, no config file.

```bash
git clone <this-repo> && cd blindspot
python -m blindspot version
```

Or install as a command:

```bash
pip install -e .
blindspot version
```

`pip install -e .` reads no network resources when setuptools is already present. The runtime itself uses only the standard library.

## Quick start

```bash
python -m blindspot demo
```

The demo builds a two-revision package in a temp directory, changes one function, runs a comparison, then runs the generated test against head and against base. It prints all three results and exits 0 only if the generated test fails on head and passes on base.

For your own code:

```bash
python -m blindspot run \
  --base ./before --head ./after \
  --module mypkg.calc --out ./blindspot-out
```

Output files:

| File | Content |
|---|---|
| `report.json` | Canonical JSON. Sorted keys, sha256 digest, input manifest, deltas, coverage, limitations. |
| `report.md` | Human summary of changed callables. |
| `generated_tests/test_blindspot_generated.py` | `unittest.TestCase` oracles. pytest collects it too. |

Run the generated tests against head:

```bash
BLINDSPOT_HEAD=./after python -m unittest discover \
  -s ./blindspot-out/generated_tests -p 'test_*.py'
```

They fail where head changed behavior. Check the diff, decide whether the change was intended, then keep or regenerate the tests.

Verify a report has not been edited:

```bash
python -m blindspot verify ./blindspot-out/report.json \
  --base ./before --head ./after
```

## What it does

Discovery reads `.py` files with `ast`. The parent process never imports your code. Probing happens in short-lived children started with `python -I -S -B`, a scrubbed environment, a socket guard, resource limits, a wall-clock timeout, and a process-group kill on timeout.

Probe inputs come from a fixed boundary set plus seeded values derived from annotations: `int`, `float`, `str`, `bool`, `bytes`, `None`, `list[T]`, `tuple[T,...]`, `dict[K,V]`, `Optional[T]`, `Literal[...]`. You can supply exact vectors with `--contract`:

```json
{
  "callables": {
    "mypkg.calc.discount": [[100, true], [0, false]]
  }
}
```

Results are canonicalized before comparison. Custom objects become `opaque` entries. The tool never calls a user `__repr__`. Exception types are compared, messages are discarded, since messages vary between runs.

Each changed callable gets a representative minimal probe. A static scan of head test files decides whether the callable name appears in a test. The report labels that a heuristic, not coverage.

The report also lists callables that appeared or disappeared between revisions. Those are behavior changes with no probe and no generated oracle.

Exit codes: `0` no deltas, `1` deltas found, `2` usage or IO error, `3` verification failure.

## How it works

```
base/ head/  ->  ast discovery  ->  common interface
                                      |
                    seeded boundary probes + optional contract
                                      |
              two child interpreters, one per revision
                                      |
              canonical outcomes -> delta classification
                                      |
        report.json + report.md + generated unittest oracles
```

The generated test loads the head module by path with `importlib`, materializes JSON argument literals, canonicalizes the result, and compares it with the base-derived oracle. It needs no copy of base.

`verify` recomputes the sha256 over the canonical report bytes, requires the file on disk to be canonically serialized, checks schema and tool versions, and optionally re-hashes both revision trees against `input_manifest`. It detects tampering, truncation, pretty-printing, replay of an older tool version, and post-scan mutation. Read `docs/adr/0003-digest-not-signature.md` for the boundary of that claim.

Design notes live in `DESIGN.md`, the domain vocabulary in `GLOSSARY.md`, decisions in `docs/adr/`. `docs/architecture-review.html` records the module deepening work and its byte-identical verification.

## Limitations

- The tool **executes untrusted Python code** in child interpreters. A Python child process is not a security boundary. Read `SECURITY.md` before scanning code you do not trust. Use `--sandbox-cmd` to wrap each child in an OS sandbox or container.
- Only the declared `--module` gets probed. Other modules are hashed, not executed.
- Unsupported annotations and unsupported interface shapes are listed under `coverage`, not guessed.
- Coverage is a static name-reference heuristic over head test files. It is not runtime coverage.
- Custom return values are `opaque` and marked `INCOMPARABLE`.
- The integrity digest is a hash, not a cryptographic signature. It proves no authenticity.
- Static analysis and differential probing cannot find every change. A `PASS` means no enabled check matched under the recorded config and coverage.

### The novelty claim, stated narrowly

RealDiff builds two revisions, instruments existing tests, and diffs runtime values. Hypothesis, Schemathesis and EvoSuite generate inputs or asserted tests. Snapshot tools write baselines. MaruCheck keeps a human-owned contract.

Public evidence checked for this release did not identify a tool that closes this loop: **declared interface plus a base/head pair produces generated inputs, a base-derived oracle, and a committed regression test that fails on head with no access to base**. That is a claim about what we found, not a proof that no such tool exists. `research/competitor-verification.md` contains the head-to-head and the disproof attempts. If the generated test fails to fail on head, the differentiation collapses and the project must be repositioned.

### About 105k stars

A codebase cannot schedule 105,000 GitHub stars. `research/star-reality.md` records why: 132 repositories out of roughly 32.6 million starred ones crossed 100k, and distribution events decide the outcome. This project measures time-to-first-success, deterministic output, zero dependencies, test pass rate, and contributor onboarding time. Stars remain an aspiration with conditions.

## Contributing

See `CONTRIBUTING.md`. Short version: run `python -m unittest discover -s tests`, then `python tools/audit.py all`, then `python tools/golden.py check`. All three must pass. New behavior needs a test and a `CHANGELOG.md` line.

## License

MIT. See `LICENSE`. Third-party method documents under `docs/method/` keep their original licenses; see `docs/method/SOURCES.md`.
