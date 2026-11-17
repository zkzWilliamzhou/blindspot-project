"""Review harness. Each round runs real commands and prints real evidence.

Usage: python tools/audit.py [R1|R2|...|R11|all]
Exit 0 only when every check in the selected rounds passes.
"""
from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from blindspot import core  # noqa: E402

PY = sys.executable
RESULTS = []


def check(round_name, label, ok, evidence=""):
    RESULTS.append((round_name, label, bool(ok), evidence))
    print("  [%s] %s%s" % ("PASS" if ok else "FAIL", label,
                           (" :: " + evidence) if evidence else ""))


def cli(*args, env=None, cwd=None, timeout=120):
    return subprocess.run([PY, "-m", "blindspot", *args], cwd=cwd or str(ROOT),
                          env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, timeout=timeout)


def write(p, text):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return str(p)


def revisions(base, head, extra=None):
    w = tempfile.mkdtemp(prefix="blindspot-audit-")
    b, h = os.path.join(w, "base"), os.path.join(w, "head")
    write(os.path.join(b, "pkg", "__init__.py"), "")
    write(os.path.join(h, "pkg", "__init__.py"), "")
    write(os.path.join(b, "pkg", "api.py"), base)
    write(os.path.join(h, "pkg", "api.py"), head)
    for rel, text in (extra or {}).items():
        write(os.path.join(h, rel), text)
    return w, b, h, os.path.join(w, "out")


def clean_result(fn):
    try:
        fn()
        return False
    except core.BlindspotError:
        return True
    except Exception:
        return False


# --------------------------------------------------------------------- R1

def r1():
    print("R1 functional / regression suite")
    p = subprocess.run([PY, "-m", "unittest", "discover", "-s", "tests", "-v"],
                       cwd=str(ROOT), stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=300)
    out = p.stdout.decode("utf-8", "replace")
    m = re.search(r"Ran (\d+) tests", out)
    check("R1", "full unittest suite", p.returncode == 0,
          "%s tests, %s" % (m.group(1) if m else "?",
                            "OK" if p.returncode == 0 else "FAILED"))
    v = cli("version")
    check("R1", "version command", v.returncode == 0,
          v.stdout.decode().strip())
    d = cli("demo")
    check("R1", "30-second demo", d.returncode == 0 and
          b"FAIL as expected" in d.stdout and b"PASS as expected" in d.stdout,
          d.stdout.decode().strip().splitlines()[-2] if d.stdout else "")
    w, b, h, out = revisions("def f(a: int) -> int:\n    return a\n",
                             "def f(a: int) -> int:\n    return a + 1\n")
    try:
        core.run_pipeline(b, h, "pkg.api", out, max_probes=6, timeout=10.0)
        v = cli("verify", os.path.join(out, "report.json"))
        check("R1", "verify fresh report", v.returncode == 0,
              v.stdout.decode().strip())
    finally:
        shutil.rmtree(w, ignore_errors=True)


# --------------------------------------------------------------------- R2

def r2():
    print("R2 adversarial input injection")
    rep = {"deltas": [{"callable_id": "pkg.api.f'); import os; os.system('id",
                       "kind": "VALUE_CHANGED", "coverage": "UNCOVERED",
                       "representative": {"probe_id": "abc", "args": [1],
                                         "base": {"outcome": {"$k": "int", "v": 1}},
                                         "head": {"outcome": {"$k": "int", "v": 2}},
                                         "kind": "VALUE_CHANGED"}}]}
    src = core.generate_tests(rep, "pkg.api")
    check("R2", "malicious callable id cannot inject code",
          "test_no_actionable_deltas" in src and "os.system" not in src)
    rep["deltas"][0]["callable_id"] = "pkg.api.f"
    rep["deltas"][0]["representative"]["args"] = ["'); import os; #"]
    src = core.generate_tests(rep, "pkg.api")
    core._validate_generated_source(src)
    tree = ast.parse(src)
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node
    malicious = [n for n in ast.walk(tree)
                 if isinstance(n, ast.Constant) and isinstance(n.value, str)
                 and "import os" in n.value]
    def inside_json_loads(node):
        p = parents.get(node)
        return (isinstance(p, ast.Call) and isinstance(p.func, ast.Attribute)
                and p.func.attr == "loads")
    bad_call = any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                   and n.func.attr == "system" for n in ast.walk(tree))
    check("R2", "quoted argument stays inside a JSON literal",
          bool(malicious) and not bad_call and
          all(inside_json_loads(n) for n in malicious),
          "%d literal(s), 0 new calls" % len(malicious))
    w = tempfile.mkdtemp(prefix="blindspot-audit-r2-")
    try:
        p = os.path.join(w, "c.json")
        Path(p).write_text('{"callables":{"m.f":[[NaN]]}}', encoding="utf-8")
        check("R2", "NaN in contract rejected cleanly",
              clean_result(lambda: core.load_contract(p)))
        Path(p).write_text('{"callables":{"m.f":[[1e400]]}}', encoding="utf-8")
        check("R2", "overflow float in contract rejected cleanly",
              clean_result(lambda: core.load_contract(p)))
        Path(p).write_text('{"callables":{"m.f":' + "[" * 20 + "1" + "]" * 20 + "}}",
                           encoding="utf-8")
        check("R2", "deep nesting rejected cleanly",
              clean_result(lambda: core.load_contract(p)))
        for bad in ("../x", "a/b", "9x", "a..b"):
            ok = clean_result(lambda: core._module_path(w, bad))
            check("R2", "module traversal %r rejected" % bad, ok)
    finally:
        shutil.rmtree(w, ignore_errors=True)


# --------------------------------------------------------------------- R3

def r3():
    print("R3 static analysis of the parent process")
    p = subprocess.run([PY, "-m", "compileall", "-q", "blindspot"],
                       cwd=str(ROOT), stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    check("R3", "compileall clean", p.returncode == 0)
    bare, attrs, imports = ({"eval", "exec", "compile", "__import__"},
                            {"system", "popen", "load_module"},
                            {"pickle", "marshal", "yaml", "requests"})
    bad = []
    pkg_files = [p for p in sorted((ROOT / "blindspot").glob("*.py"))
                 if p.name != "_child_runner.py"]
    for path in pkg_files:
        name = path.name
        tree = ast.parse(path.read_text())
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) \
               and n.func.id in bare:
                bad.append("%s:%s" % (name, n.func.id))
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) \
               and n.func.attr in attrs:
                bad.append("%s:.%s" % (name, n.func.attr))
            if isinstance(n, ast.ImportFrom) and \
               (n.module or "").split(".")[0] in imports:
                bad.append("%s:import %s" % (name, n.module))
    check("R3", "no forbidden parent-side calls/imports", not bad,
          ", ".join(bad) or "0 findings")
    all_src = "\n".join(p.read_text() for p in pkg_files)
    patterns = re.findall(r"re\.compile\(r?['\"]([^'\"]+)['\"]", all_src)
    nested = [x for x in patterns if re.search(r"\([^)]*[+*][^)]*\)[+*{]", x)]
    check("R3", "no catastrophic-backtracking regex", not nested,
          "%d patterns inspected" % len(patterns))
    check("R3", "generated source is AST-validated",
          "ast.parse(source)" in all_src and "forbidden_calls" in all_src)


# --------------------------------------------------------------------- R4

def r4():
    print("R4 security / containment")
    marker = os.path.join(tempfile.gettempdir(),
                          "blindspot_r4_marker_%d" % os.getpid())
    if os.path.exists(marker):
        os.remove(marker)
    hostile = "import pathlib\npathlib.Path(%r).write_text('x')\n" % marker
    w, b, h, out = revisions("def f(a: int) -> int:\n    return a\n",
                             "def f(a: int) -> int:\n    return a\n")
    try:
        write(os.path.join(b, "pkg", "__init__.py"), hostile)
        write(os.path.join(h, "pkg", "__init__.py"), hostile)
        core.discover(b, "pkg.api")
        core.discover(h, "pkg.api")
        core.input_manifest(b)
        core.test_references(h)
        check("R4", "parent never imports target code", not os.path.exists(marker))
        res = core.run_pipeline(b, h, "pkg.api", out, max_probes=3,
                                timeout=10.0, sandbox_cmd="false")
        check("R4", "sandbox adapter blocks child execution",
              not os.path.exists(marker) and bool(res["report"]["deltas"]))
    finally:
        if os.path.exists(marker):
            os.remove(marker)
        shutil.rmtree(w, ignore_errors=True)

    child_src = (ROOT / "blindspot" / "_child_runner.py").read_text()
    all_src = "\n".join(p.read_text()
                        for p in sorted((ROOT / "blindspot").glob("*.py")))
    for token in ("-I", "-S", "-B", "os.environ.clear()",
                  "RLIMIT_CPU", "RLIMIT_AS", "RLIMIT_FSIZE", "RLIMIT_NOFILE",
                  "RLIMIT_NPROC", "RLIMIT_CORE", "socket.socket = deny",
                  "subprocess.Popen = deny", "os.system = deny"):
        check("R4", "child guard %s" % token,
              token in child_src or token in all_src)
    core_src = all_src
    check("R4", "process-group kill on timeout", "os.killpg" in core_src)
    check("R4", "bounded second wait after kill",
          "proc.wait(timeout=5.0)" in core_src)
    check("R4", "environment is explicit allow-list",
          '"PYTHONHASHSEED": "0"' in core_src and '"TZ": "UTC"' in core_src)
    # hidden payload must be inside the manifest
    w, b, h, out = revisions("def f(a: int) -> int:\n    return a\n",
                             "def f(a: int) -> int:\n    return a + 1\n",
                             extra={".hidden/payload.bin": "secret"})
    try:
        m = core.input_manifest(h)
        check("R4", "hidden non-.py payload is hashed",
              ".hidden/payload.bin" in m)
    finally:
        shutil.rmtree(w, ignore_errors=True)


# --------------------------------------------------------------------- R5

def r5():
    print("R5 determinism")
    w, b, h, _ = revisions(
        "def f(a: int, b: str) -> int:\n    return a + len(b)\n",
        "def f(a: int, b: str) -> int:\n    return a + len(b) + 1\n")
    try:
        blobs = []
        for i, over in enumerate((
                {"TZ": "Asia/Shanghai", "LC_ALL": "C",
                 "PYTHONHASHSEED": "random"},
                {"TZ": "UTC", "LC_ALL": "C.UTF-8", "PYTHONHASHSEED": "0"},
                {"TZ": "America/New_York", "LC_ALL": "C",
                 "PYTHONHASHSEED": "98765"})):
            env = dict(os.environ)
            env.update(over)
            out = os.path.join(w, "o%d" % i)
            p = cli("run", "--base", b, "--head", h, "--module", "pkg.api",
                    "--out", out, "--max-probes", "10", "--timeout", "10",
                    env=env)
            check("R5", "run under env set %d succeeds" % (i + 1),
                  p.returncode == 1, p.stdout.decode().splitlines()[0]
                  if p.stdout else "")
            blobs.append(Path(out, "report.json").read_bytes())
        check("R5", "report.json byte-identical across TZ/locale/hashseed",
              blobs[0] == blobs[1] == blobs[2],
              "%d bytes" % len(blobs[0]))
        a = cli("run", "--base", b, "--head", h, "--module", "pkg.api",
                "--out", os.path.join(w, "rep1"), "--max-probes", "10")
        c = cli("run", "--base", b, "--head", h, "--module", "pkg.api",
                "--out", os.path.join(w, "rep2"), "--max-probes", "10")
        check("R5", "repeat run byte-identical",
              a.returncode == c.returncode and
              Path(w, "rep1", "report.json").read_bytes() ==
              Path(w, "rep2", "report.json").read_bytes())
    finally:
        shutil.rmtree(w, ignore_errors=True)


# --------------------------------------------------------------------- R6

def r6():
    print("R6 resource exhaustion")
    w, b, h, out = revisions(
        "def f(a: int) -> int:\n    return a\n",
        "def f(a: int) -> int:\n    while True:\n        pass\n    return a\n")
    try:
        t0 = time.time()
        res = core.run_pipeline(b, h, "pkg.api", out, max_probes=3,
                                timeout=5.0)
        elapsed = time.time() - t0
        check("R6", "infinite loop bounded", elapsed < 25.0,
              "%.2fs, %d deltas" % (elapsed, len(res["report"]["deltas"])))
    finally:
        shutil.rmtree(w, ignore_errors=True)

    w, b, h, out = revisions(
        "def f(a: int) -> int:\n    return a\n",
        "def f(a: int) -> int:\n    print('x' * 5000000)\n    return a\n")
    try:
        t0 = time.time()
        res = core.run_pipeline(b, h, "pkg.api", out, max_probes=3,
                                timeout=8.0)
        elapsed = time.time() - t0
        stderr = Path(res["report_path"]).parent.joinpath("child.stderr")
        check("R6", "huge stdout bounded", elapsed < 30.0 and
              bool(res["report"]["deltas"]), "%.2fs" % elapsed)
    finally:
        shutil.rmtree(w, ignore_errors=True)

    w, b, h, out = revisions("def f(a: int) -> int:\n    return a\n",
                             "def f(a: int) -> int:\n    return a\n")
    try:
        with open(os.path.join(b, "huge.py"), "wb") as fh:
            fh.write(b"x" * (core.MAX_FILE_BYTES + 1))
        check("R6", "oversize file rejected",
              clean_result(lambda: core.input_manifest(b)))
        os.remove(os.path.join(b, "huge.py"))
        c = Path(w, "contract.json")
        c.write_text(json.dumps({"callables": {
            "pkg.api.f": [[i] for i in range(5000)]}}), encoding="utf-8")
        res = core.run_pipeline(b, h, "pkg.api", out, max_probes=8,
                                timeout=10.0, contract_path=str(c))
        check("R6", "contract probe vectors capped",
              res["report"]["probe_count"] <= 8,
              "probe_count=%d" % res["report"]["probe_count"])
        check("R6", "parent wait has hard ceiling",
              "min(120.0" in "\n".join(
                  p.read_text() for p in
                  sorted((ROOT / "blindspot").glob("*.py"))))
    finally:
        shutil.rmtree(w, ignore_errors=True)


# --------------------------------------------------------------------- R7

def r7():
    print("R7 CLI and compatibility")
    w, b, h, out = revisions("def f(a: int) -> int:\n    return a\n",
                             "def f(a: int) -> int:\n    return a + 1\n")
    try:
        check("R7", "delta -> exit 1",
              cli("run", "--base", b, "--head", h, "--module", "pkg.api",
                  "--out", out).returncode == 1)
        write(os.path.join(h, "pkg", "api.py"),
              "def f(a: int) -> int:\n    return a\n")
        check("R7", "identical -> exit 0",
              cli("run", "--base", b, "--head", h, "--module", "pkg.api",
                  "--out", os.path.join(w, "out2")).returncode == 0)
        check("R7", "bad args -> exit 2", cli("run").returncode == 2)
        check("R7", "invalid module -> exit 2",
              cli("run", "--base", b, "--head", h, "--module", "../x",
                  "--out", os.path.join(w, "out3")).returncode == 2)
        inside = os.path.join(h, "nested_out")
        check("R7", "--out inside revision root rejected",
              cli("run", "--base", b, "--head", h, "--module", "pkg.api",
                  "--out", inside).returncode == 2)
        rep = os.path.join(out, "report.json")
        Path(rep).write_bytes(Path(rep).read_bytes() + b" ")
        check("R7", "verify failure -> exit 3",
              cli("verify", rep).returncode == 3)
    finally:
        shutil.rmtree(w, ignore_errors=True)


# --------------------------------------------------------------------- R8

def r8():
    print("R8 report integrity")
    w, b, h, out = revisions("def f(a: int) -> int:\n    return a\n",
                             "def f(a: int) -> int:\n    return a + 1\n")
    try:
        core.run_pipeline(b, h, "pkg.api", out, max_probes=6, timeout=10.0)
        p = Path(out, "report.json")
        original = p.read_bytes()
        check("R8", "fresh report verifies",
              core.verify_report(str(p)) == [], "0 problems")

        r = json.loads(original)
        r["probe_count"] += 1
        p.write_bytes((core.canonical(r) + "\n").encode())
        check("R8", "tamper detected",
              any("digest" in x for x in core.verify_report(str(p))))

        r = json.loads(original)
        r["schema_version"] = "blindspot.report/0"
        body = {k: v for k, v in r.items() if k != "integrity"}
        r["integrity"]["digest"] = core.sha256_bytes(core.canonical(body).encode())
        p.write_bytes((core.canonical(r) + "\n").encode())
        check("R8", "schema downgrade detected",
              any("schema" in x for x in core.verify_report(str(p))))

        r = json.loads(original)
        r["tool_version"] = "0.0.1"
        body = {k: v for k, v in r.items() if k != "integrity"}
        r["integrity"]["digest"] = core.sha256_bytes(core.canonical(body).encode())
        p.write_bytes((core.canonical(r) + "\n").encode())
        check("R8", "tool downgrade detected",
              any("tool_version" in x for x in core.verify_report(str(p))))

        pretty = json.dumps(json.loads(original), indent=2).encode() + b"\n"
        p.write_bytes(pretty)
        check("R8", "non-canonical reorder/pretty-print detected",
              any("canonically" in x for x in core.verify_report(str(p))))

        p.write_bytes(original[: len(original) // 2])
        try:
            probs = core.verify_report(str(p))
            check("R8", "truncation detected", bool(probs))
        except (ValueError, json.JSONDecodeError):
            check("R8", "truncation detected", True, "JSONDecodeError")

        p.write_bytes(original)
        write(os.path.join(h, "pkg", "api.py"),
              "def f(a: int) -> int:\n    return a + 7\n")
        check("R8", "post-scan mutation detected",
              any("head tree" in x for x in
                  core.verify_report(str(p), head=h)))
        check("R8", "digest is not called a signature in ADR",
              "NOT a signature" in
              (ROOT / "docs/adr/0003-digest-not-signature.md").read_text())
    finally:
        shutil.rmtree(w, ignore_errors=True)


# --------------------------------------------------------------------- R9

def r9():
    print("R9 golden behavior freeze")
    p = subprocess.run([PY, "tools/golden.py", "check"], cwd=str(ROOT),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = p.stdout.decode("utf-8", "replace").strip()
    check("R9", "golden suite byte-identical after architecture refactor",
          p.returncode == 0, out.splitlines()[-1] if out else "")


# --------------------------------------------------------------------- R10

def r10():
    print("R10 end-to-end oracle proof")
    w, b, h, out = revisions("def f(a: int) -> int:\n    return a * 2\n",
                             "def f(a: int) -> int:\n    return a * 3\n")
    try:
        res = core.run_pipeline(b, h, "pkg.api", out, max_probes=8,
                                timeout=10.0)
        gen = res["generated_test_path"]

        def run(head):
            env = dict(os.environ)
            env["BLINDSPOT_HEAD"] = head
            env["PYTHONHASHSEED"] = "0"
            return subprocess.run(
                [PY, "-m", "unittest", "discover", "-s", os.path.dirname(gen),
                 "-p", "test_*.py"], env=env,
                cwd=os.path.dirname(os.path.dirname(gen)),
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                timeout=90).returncode

        rc_head = run(h)
        rc_base = run(b)
        check("R10", "generated oracle FAILS on head", rc_head != 0,
              "exit %d" % rc_head)
        check("R10", "generated oracle PASSES on base", rc_base == 0,
              "exit %d" % rc_base)
        shutil.rmtree(b)
        check("R10", "oracle still runnable after base deletion",
              run(h) != 0, "base/ removed")
        d = cli("demo")
        check("R10", "demo closes the loop", d.returncode == 0)
    finally:
        shutil.rmtree(w, ignore_errors=True)


# --------------------------------------------------------------------- R11

def r11():
    print("R11 docs and supply chain")
    required = ["README.md", "SECURITY.md", "CONTRIBUTING.md", "CHANGELOG.md",
                "LICENSE", "PLAN.md", "DESIGN.md", "GLOSSARY.md", "AGENTS.md",
                "WORKFLOW.md", "GRILL_LOG.md", "REVIEW_LOG.md",
                "docs/architecture-review.html", "docs/method",
                "research/README.md", "research/novelty-scout.md",
                "research/star-reality.md", "research/threat-model-v2.md",
                "research/competitor-verification.md",
                "research/assets/fig_100k_categories.png",
                "research/assets/data_100k_sample.csv",
                "research/assets/fig_coverage.png"]
    missing = [f for f in required if not (ROOT / f).exists()]
    check("R11", "all required docs present", not missing,
          ", ".join(missing) or "%d files" % len(required))
    pyproject = (ROOT / "pyproject.toml").read_text()
    check("R11", "zero runtime dependencies",
          "dependencies = []" in pyproject)
    sec = (ROOT / "SECURITY.md").read_text()
    check("R11", "SECURITY states child is not a boundary",
          "NOT a security boundary" in sec)
    check("R11", "SECURITY delegates to OS sandbox",
          "OS-level sandbox" in sec or "OS sandbox" in sec)
    readme = (ROOT / "README.md").read_text()
    for phrase in ("safe to install", "guarantees safety", "is a signature"):
        check("R11", "no overclaim %r" % phrase, phrase not in readme + sec)
    check("R11", "stop-slop prose gate", "──" not in readme and
          "Here's the thing" not in readme and "综上所述" not in readme)
    check("R11", "method skills vendored with sources",
          len(list((ROOT / "docs/method").glob("*.md"))) >= 10,
          "%d files" % len(list((ROOT / "docs/method").glob("*.md"))))


ROUNDS = {"R1": r1, "R2": r2, "R3": r3, "R4": r4, "R5": r5, "R6": r6,
          "R7": r7, "R8": r8, "R9": r9, "R10": r10, "R11": r11}


def main(argv):
    sel = argv[1] if len(argv) > 1 else "all"
    names = list(ROUNDS) if sel == "all" else [sel]
    for n in names:
        if n not in ROUNDS:
            print("unknown round %s" % n)
            return 2
        ROUNDS[n]()
    failed = [r for r in RESULTS if not r[2]]
    print("\nSUMMARY: %d checks, %d failures" % (len(RESULTS), len(failed)))
    for r in failed:
        print("  FAIL %s %s :: %s" % (r[0], r[1], r[3]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
