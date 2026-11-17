# Design — blindspot v0.1

## Domain glossary

See `GLOSSARY.md`. Terms used here exactly: **module**, **interface**, **implementation**, **depth**, **seam**, **adapter**, **leverage**, **locality** (from `mattpocock/skills/engineering/codebase-design`).

## Public interface (the small surface)

```
python -m blindspot run     --base DIR --head DIR --module NAME
                            [--contract FILE] [--out DIR] [--seed INT]
                            [--max-probes INT] [--timeout FLOAT]
                            [--sandbox-cmd "CMD"]
python -m blindspot verify  REPORT [--base DIR --head DIR]
python -m blindspot demo    [--out DIR]
python -m blindspot version
```

Exit codes: `0` no deltas, `1` deltas found, `2` usage/IO error, `3` verification failure.

Everything else is **implementation**. A caller needs to know: two revision roots, one importable module name, an output directory. That is the whole interface.

## Data flow

```
base/ head/ (untrusted bytes)
   │  ast.parse (parent, NO import, NO exec)
   ▼
CallableSpec list  ── common interface (intersection) ──> added/removed list
   │  type algebra + seed + contract.json
   ▼
Probe list (deterministic, bounded)
   │  Runner adapter: direct subprocess | sandbox-wrapped | in-memory fake
   ▼
Outcome map per revision, per probe   (canonical JSON)
   │  compare
   ▼
BehaviorDelta list
   │  test-reference heuristic over head test files
   ▼
report.json (canonical, versioned, digest) + report.md
   │  safe code emission (identifier allow-list + json literals + ast.parse gate)
   ▼
generated_tests/test_blindspot_generated.py  (unittest.TestCase, pytest-collectable)
```

## Module layout (v0.1 is deliberately monolithic)

`blindspot/core.py` holds discovery, probe generation, child execution, comparison, reporting and test generation. `blindspot/cli.py` is a thin argument shell. This is intentional: the architecture review in round R9 applies the deletion test and deepens it. Behavior is frozen by `tools/golden.py` first.

## The child runner contract

Parent launches, per revision:

```
<sys.executable> -I -S -B <runner.py> <payload.json> <outcome.json>
```

- `-I` isolated mode (implies `-E -s`), `-S` no site, `-B` no bytecode.
- Environment is an explicit allow-list (`PATH`, `PYTHONHASHSEED=0`, `TZ=UTC`, `LC_ALL=C`, `LANG=C`), nothing inherited.
- `sys.path` is set to exactly the revision root; parent `sys.path` is never reused.
- A socket guard replaces `socket.socket` and `socket.create_connection` with a raising stub.
- `resource.setrlimit` caps CPU, address space, file size, open files and process count.
- Wall-clock timeout in the parent, `start_new_session=True`, `os.killpg` on timeout, orphan collection.
- Outcome file read back under a byte cap. Any violation becomes an `INCOMPARABLE` outcome, never a silent pass.

**This is defense in depth, not a boundary.** `SECURITY.md` says so. A `--sandbox-cmd` adapter lets a deployment wrap the child in bubblewrap / a container with default-deny egress.

## Probe generation algebra

Supported annotations: `int`, `float`, `str`, `bool`, `bytes`, `None`, `list[T]`, `dict[K,V]`, `tuple[T,...]`, `Optional[T]`, `Literal[...]`, plus bare parameters with a documented default set. Each type maps to a fixed boundary value list plus seeded values from `random.Random(seed)`. Cartesian combinations are capped at `--max-probes` per callable, ordered deterministically. Unknown annotations produce a `coverage.unsupported_annotation` entry, not a guess.

`contract.json` may supply explicit argument vectors per callable id. It is parsed with `json.loads` only. No YAML, pickle, marshal, or `eval` anywhere in the parent.

## Canonicalization

Outcomes are one of:

| Kind | Canonical form |
|---|---|
| value, primitive | JSON primitive; `bytes` -> `{"$bytes": "<hex>"}`; `float` normalized, NaN/Inf as tagged strings |
| container | list/tuple -> JSON list; dict -> sorted by key; set -> sorted list |
| custom object | `{"$opaque": "<qualified type>"}` flagged `UNSERIALIZABLE` (no user `__repr__` is called) |
| exception | `{"$exception": "<qualified class>"}` (message discarded: messages are nondeterministic) |
| failure | `IMPORT_ERROR`, `TIMEOUT`, `RUNNER_ERROR`, `OUTPUT_LIMIT` |

Custom `__repr__` is never called. That avoids a hostile object hanging the child or producing nondeterministic bytes.

## Comparison and coverage

Per probe: `IDENTICAL`, `VALUE_CHANGED`, `EXCEPTION_CHANGED`, `IMPORT_DIVERGENCE`, `INCOMPARABLE`. Deltas are grouped by callable id; the representative probe is the smallest by canonical byte length.

Coverage is a **documented heuristic**: the head revision's `test_*.py` / `*_test.py` / `tests/**` files are parsed with `ast` and checked for a reference to the callable name. A delta with no reference is `UNCOVERED`. The report labels this a heuristic and never claims real coverage. That is the honest version of "which changed behaviors no test covers".

## Report and integrity

`report.json` is canonical JSON: sorted keys, compact separators, `ensure_ascii=True`, no timestamps, no absolute paths, no host names. Fields: `schema_version`, `tool_version`, `config`, `input_manifest` (sorted relative path -> sha256), `interface`, `probe_count`, `deltas`, `coverage`, `limitations`, `integrity`.

`integrity.digest` = sha256 of the canonical encoding of the report with `integrity` removed. `verify` recomputes it and, when `--base/--head` are given, re-hashes both trees and compares to `input_manifest`. It detects tampering, truncation, reorder and schema downgrade. It is **not a signature** and never claims authenticity.

## Generated tests

A `unittest.TestCase` subclass, one method per delta, asserting the **base** canonical outcome for the representative probe against the **head** module. Values are emitted only as JSON literals. Identifiers must match `^[A-Za-z_][A-Za-z0-9_]*$` and are validated against the discovered callable names. The generated source is parsed with `ast` and rejected if it contains any node outside an allow-list. The file imports the head module by path with `importlib`, so it stays runnable after `base/` is deleted.

## ADRs

- `docs/adr/0001-no-target-import-in-parent.md`
- `docs/adr/0002-generated-tests-are-unittest.md`
- `docs/adr/0003-digest-not-signature.md`
