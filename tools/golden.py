"""Golden behavior freeze.

`freeze` records canonical artifacts for a fixed scenario set.
`check` recomputes them and requires byte-identical output.

This is the gate for the architecture refactor: any byte difference means the
refactor changed function and must be rejected and reverted.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from blindspot import core  # noqa: E402

GOLDEN = Path(__file__).with_name("golden.json")

SCENARIOS = [
    {"name": "value_changed", "max_probes": 12,
     "base": "def f(a: int, b: str) -> int:\n    return a + len(b)\n"
             "def stable(x: int) -> int:\n    return x * 2\n",
     "head": "def f(a: int, b: str) -> int:\n    return a + len(b) + 1\n"
             "def stable(x: int) -> int:\n    return x * 2\n"},
    {"name": "exception_changed", "max_probes": 12,
     "base": "def f(a: int) -> int:\n    if a < 0: raise ValueError('neg')\n"
             "    return a\n",
     "head": "def f(a: int) -> int:\n    return abs(a)\n"},
    {"name": "interface_churn", "max_probes": 8,
     "base": "def f(a: int) -> int:\n    return a\n"
             "def gone(x: int) -> int:\n    return x\n",
     "head": "def f(a: int) -> int:\n    return a\n"
             "def added(x: int) -> int:\n    return x\n"},
    {"name": "identical", "max_probes": 8,
     "base": "def f(a: bool, b: bytes) -> str:\n    return str(a) + b.hex()\n",
     "head": "def f(a: bool, b: bytes) -> str:\n    return str(a) + b.hex()\n"},
    {"name": "opaque_return", "max_probes": 6,
     "base": "def f(a: int) -> int:\n    return a\n",
     "head": "class X:\n    pass\n"
             "def f(a: int):\n    return X()\n"},
]


def build():
    out = {}
    work = tempfile.mkdtemp(prefix="blindspot-golden-")
    try:
        for sc in SCENARIOS:
            w = os.path.join(work, sc["name"])
            b, h, o = (os.path.join(w, "base"), os.path.join(w, "head"),
                       os.path.join(w, "out"))
            for root in (b, h):
                os.makedirs(os.path.join(root, "pkg"), exist_ok=True)
                Path(root, "pkg", "__init__.py").write_text("", encoding="utf-8")
            Path(b, "pkg", "api.py").write_text(sc["base"], encoding="utf-8")
            Path(h, "pkg", "api.py").write_text(sc["head"], encoding="utf-8")
            res = core.run_pipeline(b, h, "pkg.api", o, seed=7,
                                    max_probes=sc["max_probes"], timeout=10.0)
            entry = {}
            for label, path in (("report.json", res["report_path"]),
                                ("report.md", res["markdown_path"]),
                                ("generated.py", res["generated_test_path"])):
                raw = Path(path).read_bytes()
                entry[label] = hashlib.sha256(raw).hexdigest()
            entry["exit_code"] = res["exit_code"]
            entry["delta_kinds"] = sorted(
                d["kind"] for d in res["report"]["deltas"])
            out[sc["name"]] = entry
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return out


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "freeze":
        data = build()
        GOLDEN.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n",
                          encoding="utf-8")
        print("froze %d scenarios -> %s" % (len(data), GOLDEN.name))
        return 0
    if not GOLDEN.exists():
        print("FAIL: golden.json not frozen yet (run: python tools/golden.py freeze)")
        return 1
    expected = json.loads(GOLDEN.read_text(encoding="utf-8"))
    actual = build()
    diffs = []
    for name in sorted(set(expected) | set(actual)):
        if expected.get(name) != actual.get(name):
            diffs.append(name)
    if diffs:
        print("FAIL: behavior changed in: %s" % ", ".join(diffs))
        for d in diffs:
            print("  expected %s" % json.dumps(expected.get(d), sort_keys=True))
            print("  actual   %s" % json.dumps(actual.get(d), sort_keys=True))
        return 1
    print("OK: %d scenarios byte-identical" % len(expected))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
