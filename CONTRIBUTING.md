# CONTRIBUTING.md

## First hour

```bash
git clone <this-repo> && cd blindspot
python -m unittest discover -s tests
python -m blindspot demo
python tools/audit.py all
python tools/golden.py check
python tools/check_docs.py
```

All five commands must exit 0 on a clean checkout. No third-party install step exists. If any command needs a package you had to install manually, file an issue. That is a regression in the zero-dependency promise.

## Before you open a pull request

1. Add a test in `tests/test_blindspot.py`. Tests use `unittest` and the standard library.
2. Run the full suite. A green run means 66 or more tests pass.
3. Run `python tools/audit.py all`. Eleven rounds must report zero failures.
4. Run `python tools/golden.py check`. Any byte difference in a golden artifact means you changed behavior. If the change is intentional, say so in the PR, run `python tools/golden.py freeze`, and include the updated `tools/golden.json` plus an ADR explaining why. Silent behavior changes get rejected.
5. Add a line to `CHANGELOG.md`.
6. Check prose against `docs/method/tomerose-stop-slop.md`. Cut throat-clearing openers, binary contrasts, vague declaratives, adverbs and em dashes.

## Review standard

The manager rejects work that:

- claims a pass without a fresh verification command in the same change
- adds a runtime dependency
- imports target code in the parent process
- calls the digest a signature
- says a Python child process is a security boundary
- treats the coverage heuristic as real coverage
- hides an unsupported case instead of listing it under `coverage`
- changes a golden artifact without an ADR

Rejected work gets a named reason and a re-run. See `GRILL_LOG.md` and `REVIEW_LOG.md` for real examples.

## Architecture vocabulary

Use `GLOSSARY.md` terms exactly: **module**, **interface**, **implementation**, **depth**, **seam**, **adapter**, **leverage**, **locality**. The shared design vocabulary comes from `docs/method/matt-codebase-design.md`. A refactor must pass the deletion test, put the seam where behavior actually varies, and keep the golden suite byte-identical. See `docs/architecture-review.html`.

## Scope

v0.1 supports Python 3.10+, top-level and class-static functions, a declared `--module`, and directories rather than git refs. Git-ref support, more languages, SARIF export, OS-sandbox adapters shipped in-tree, and a signing envelope are out of scope. Proposals for those need an ADR first.
