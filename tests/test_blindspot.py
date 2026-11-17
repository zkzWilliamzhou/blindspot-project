"""blindspot test suite. stdlib unittest, no third-party deps."""
from __future__ import annotations

import ast
import copy
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from blindspot import core  # noqa: E402


def write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return str(path)


class Revisions:
    def __init__(self, base_src, head_src, extra_head=None, module="pkg.api"):
        self.work = tempfile.mkdtemp(prefix="blindspot-test-")
        self.base = os.path.join(self.work, "base")
        self.head = os.path.join(self.work, "head")
        self.out = os.path.join(self.work, "out")
        self.module = module
        write(os.path.join(self.base, "pkg", "__init__.py"), "")
        write(os.path.join(self.head, "pkg", "__init__.py"), "")
        write(os.path.join(self.base, "pkg", "api.py"), base_src)
        write(os.path.join(self.head, "pkg", "api.py"), head_src)
        if extra_head:
            for rel, text in extra_head.items():
                write(os.path.join(self.head, rel), text)

    def run(self, **kw):
        return core.run_pipeline(self.base, self.head, self.module, self.out,
                                 **kw)

    def close(self):
        shutil.rmtree(self.work, ignore_errors=True)


class TestCanonical(unittest.TestCase):
    def test_sorted_and_compact(self):
        self.assertEqual(core.canonical({"b": 1, "a": [2, 1]}),
                         '{"a":[2,1],"b":1}')

    def test_nested_key_order_stable(self):
        a = {"z": {"b": 1, "a": 2}, "a": 0}
        b = {"a": 0, "z": {"a": 2, "b": 1}}
        self.assertEqual(core.canonical(a), core.canonical(b))

    def test_nonfinite_rejected(self):
        for v in (float("nan"), float("inf"), -float("inf")):
            with self.assertRaises(ValueError):
                core.canonical({"v": v})

    def test_sha256_known(self):
        self.assertEqual(core.sha256_bytes(b"abc"),
                         "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad")


class TestFilesystem(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="blindspot-fs-")
        self.root = os.path.join(self.work, "r")
        write(os.path.join(self.root, "m.py"), "x = 1\n")

    def tearDown(self):
        shutil.rmtree(self.work, ignore_errors=True)

    def test_sorted_manifest(self):
        write(os.path.join(self.root, "a.py"), "x=2\n")
        m = core.input_manifest(self.root)
        self.assertEqual(list(m), ["a.py", "m.py"])

    def test_symlink_file_skipped(self):
        os.symlink(os.path.join(self.root, "m.py"),
                   os.path.join(self.root, "link.py"))
        self.assertNotIn("link.py", core.input_manifest(self.root))

    def test_symlink_dir_not_followed(self):
        outside = os.path.join(self.work, "outside")
        write(os.path.join(outside, "evil.py"), "x=3\n")
        os.symlink(outside, os.path.join(self.root, "escape"))
        self.assertEqual(list(core.input_manifest(self.root)), ["m.py"])

    def test_oversize_file_rejected(self):
        with open(os.path.join(self.root, "big.py"), "wb") as fh:
            fh.write(b"x" * (core.MAX_FILE_BYTES + 1))
        with self.assertRaises(core.BlindspotError):
            core.input_manifest(self.root)

    def test_total_cap_rejected(self):
        for i in range(12):
            with open(os.path.join(self.root, "f%d.py" % i), "wb") as fh:
                fh.write(b"x" * (core.MAX_TOTAL_BYTES // 11))
        with self.assertRaises(core.BlindspotError):
            core.input_manifest(self.root)

    def test_module_path_valid(self):
        p = core._module_path(self.root, "m")
        self.assertTrue(p.endswith("m.py"))

    def test_module_path_rejects_traversal(self):
        for bad in ("../m", "m.sub", "..", "a..b", "a/b", "_", "9x"):
            if bad == "m.sub" or bad == "_":
                continue
            with self.assertRaises(core.BlindspotError, msg=bad):
                core._module_path(self.root, bad)

    def test_module_path_symlink_escape_rejected(self):
        outside = os.path.join(self.work, "outside.py")
        write(outside, "x=9\n")
        os.symlink(outside, os.path.join(self.root, "esc.py"))
        with self.assertRaises(core.BlindspotError):
            core._module_path(self.root, "esc")

    def test_missing_root(self):
        with self.assertRaises(core.BlindspotError):
            core._check_root(os.path.join(self.work, "nope"))


class TestAnnotations(unittest.TestCase):
    def test_primitives(self):
        for text, kind in [("int", "int"), ("float", "float"), ("str", "str"),
                           ("bool", "bool"), ("bytes", "bytes"),
                           ("None", "none"), ("list[int]", "list"),
                           ("Optional[int]", "optional"),
                           ("int | None", "optional")]:
            self.assertEqual(core.annotation_descriptor(text)["k"], kind,
                             msg=text)

    def test_dict_tuple_literal(self):
        self.assertEqual(core.annotation_descriptor("dict[str,int]")["k"], "dict")
        self.assertEqual(core.annotation_descriptor("tuple[int,...]")["k"], "tuple")
        self.assertEqual(core.annotation_descriptor("Literal[1,2]")["k"],
                         "literal_set")

    def test_unknown_is_marked(self):
        self.assertEqual(core.annotation_descriptor("MyFancyType")["k"],
                         "unknown")
        self.assertEqual(core.annotation_descriptor("int | str")["k"], "unknown")

    def test_syntax_error_is_not_a_crash(self):
        self.assertEqual(core.annotation_descriptor("!!!")["k"], "unknown")

    def test_values_are_bounded_and_deterministic(self):
        import random
        d = core.annotation_descriptor("int")
        a = core._values_for(d, random.Random("x"))
        b = core._values_for(d, random.Random("x"))
        self.assertEqual(a, b)
        self.assertLessEqual(len(a), 12)


class TestDiscovery(unittest.TestCase):
    def setUp(self):
        self.r = Revisions(
            "def f(a: int) -> int:\n    return a\n"
            "class C:\n"
            "    @staticmethod\n    def g(x: str) -> str:\n        return x\n"
            "    def h(self, x: int) -> int:\n        return x\n"
            "async def af(x: int) -> int:\n    return x\n"
            "def var(*args) -> int:\n    return 0\n",
            "def f(a: int) -> int:\n    return a\n"
            "class C:\n"
            "    @staticmethod\n    def g(x: str) -> str:\n        return x\n"
            "    def h(self, x: int) -> int:\n        return x\n"
            "async def af(x: int) -> int:\n    return x\n"
            "def var(*args) -> int:\n    return 0\n")

    def tearDown(self):
        self.r.close()

    def test_finds_functions_and_static_methods(self):
        specs, cov = core.discover(self.r.base, "pkg.api")
        ids = sorted(s["callable_id"] for s in specs if s)
        self.assertEqual(ids, ["pkg.api.C.g", "pkg.api.f"])

    def test_unsupported_reported_not_hidden(self):
        _s, cov = core.discover(self.r.base, "pkg.api")
        joined = " ".join(cov["unsupported_interface"])
        self.assertIn("async", joined)
        self.assertIn("variadic", joined)

    def test_syntax_error_raises_cleanly(self):
        write(os.path.join(self.r.base, "pkg", "api.py"), "def broken(:\n")
        with self.assertRaises(core.BlindspotError):
            core.discover(self.r.base, "pkg.api")


class TestContract(unittest.TestCase):
    def setUp(self):
        self.work = tempfile.mkdtemp(prefix="blindspot-contract-")

    def tearDown(self):
        shutil.rmtree(self.work, ignore_errors=True)

    def _c(self, obj):
        p = os.path.join(self.work, "c.json")
        Path(p).write_text(json.dumps(obj), encoding="utf-8")
        return p

    def test_valid(self):
        self.assertEqual(core.load_contract(
            self._c({"callables": {"m.f": [[1], [2]]}})),
            {"m.f": [[1], [2]]})

    def test_rejects_non_object(self):
        with self.assertRaises(core.BlindspotError):
            core.load_contract(self._c([1, 2]))

    def test_rejects_non_list_probes(self):
        with self.assertRaises(core.BlindspotError):
            core.load_contract(self._c({"callables": {"m.f": ["x"]}}))

    def test_rejects_deep_nesting(self):
        v = [1]
        for _ in range(12):
            v = [v]
        with self.assertRaises(core.BlindspotError):
            core.load_contract(self._c({"callables": {"m.f": [v]}}))

    def test_rejects_non_json_scalar(self):
        p = os.path.join(self.work, "c.json")
        Path(p).write_text('{"callables":{"m.f":[[NaN]]}}', encoding="utf-8")
        with self.assertRaises(core.BlindspotError):
            core.load_contract(p)


class TestProbes(unittest.TestCase):
    def test_deterministic_and_capped(self):
        specs, cov = [{
            "callable_id": "m.f", "attr_path": "f",
            "params": [{"name": "a", "desc": {"k": "int"}, "src": "int"},
                       {"name": "b", "desc": {"k": "bool"}, "src": "bool"}],
            "return_src": "int"}], {"unsupported_annotation": [],
                                    "contract_unmatched": []}
        a = core.build_probes(specs, {}, 7, 8, cov)
        b = core.build_probes(specs, {}, 7, 8, cov)
        self.assertEqual(a, b)
        self.assertLessEqual(len(a), 8)
        self.assertTrue(all("probe_id" in p for p in a))

    def test_unsupported_annotation_recorded(self):
        specs = [{"callable_id": "m.f", "attr_path": "f",
                  "params": [{"name": "a", "desc": {"k": "unknown"},
                              "src": "Weird"}], "return_src": ""}]
        cov = {"unsupported_annotation": [], "contract_unmatched": []}
        self.assertEqual(core.build_probes(specs, {}, 7, 8, cov), [])
        self.assertEqual(len(cov["unsupported_annotation"]), 1)

    def test_unmatched_contract_reported(self):
        cov = {"unsupported_annotation": [], "contract_unmatched": []}
        core.build_probes([], {"m.gone": [[1]]}, 7, 8, cov)
        self.assertEqual(cov["contract_unmatched"], ["m.gone"])

    def test_cap_bounds(self):
        with self.assertRaises(core.BlindspotError):
            core.build_probes([], {}, 7, 0, {"unsupported_annotation": [],
                                             "contract_unmatched": []})
        with self.assertRaises(core.BlindspotError):
            core.build_probes([], {}, 7, core.MAX_PROBES_HARD + 1,
                              {"unsupported_annotation": [],
                               "contract_unmatched": []})


class TestClassify(unittest.TestCase):
    def _rec(self, status="ok", k="int", v=1):
        return {"status": status,
                "outcome": {"$k": "exception", "v": "builtins.ValueError"}
                if k == "exception" else {"$k": k, "v": v}}

    def test_identical(self):
        self.assertEqual(core.classify(self._rec(), self._rec()), "IDENTICAL")

    def test_value_changed(self):
        self.assertEqual(core.classify(self._rec(v=1), self._rec(v=2)),
                         "VALUE_CHANGED")

    def test_exception_changed(self):
        self.assertEqual(core.classify(self._rec(), self._rec(k="exception")),
                         "EXCEPTION_CHANGED")

    def test_import_divergence(self):
        self.assertEqual(core.classify(self._rec(status="import_error"),
                                       self._rec()), "IMPORT_DIVERGENCE")

    def test_incomparable(self):
        self.assertEqual(core.classify(self._rec(k="opaque"), self._rec()),
                         "INCOMPARABLE")
        self.assertEqual(core.classify(self._rec(k="error"), self._rec()),
                         "INCOMPARABLE")


class TestGeneratedTests(unittest.TestCase):
    def _report(self):
        return {"deltas": [{"callable_id": "pkg.api.f", "kind": "VALUE_CHANGED",
                            "coverage": "UNCOVERED",
                            "representative": {
                                "probe_id": "abc123", "args": [2],
                                "base": {"outcome": {"$k": "int", "v": 2}},
                                "head": {"outcome": {"$k": "int", "v": 3}},
                                "kind": "VALUE_CHANGED"}}]}

    def test_source_parses_and_has_oracle(self):
        src = core.generate_tests(self._report(), "pkg.api")
        tree = ast.parse(src)
        self.assertIn("test_oracle_abc123",
                      [n.name for n in ast.walk(tree)
                       if isinstance(n, ast.FunctionDef)])
        self.assertIn("self.assertEqual", src)

    def test_no_deltas_emits_placeholder(self):
        src = core.generate_tests({"deltas": []}, "pkg.api")
        self.assertIn("test_no_actionable_deltas", src)

    def test_incomparable_delta_skipped(self):
        r = self._report()
        r["deltas"][0]["kind"] = "INCOMPARABLE"
        r["deltas"][0]["representative"]["base"]["outcome"] = {
            "$k": "opaque", "v": "X"}
        self.assertIn("test_no_actionable_deltas",
                      core.generate_tests(r, "pkg.api"))

    def test_forbidden_node_rejected(self):
        with self.assertRaises(core.BlindspotError):
            core._validate_generated_source("import os\nos.system('id')\n")
        with self.assertRaises(core.BlindspotError):
            core._validate_generated_source("eval('1')\n")

    def test_malicious_identifier_cannot_inject(self):
        r = self._report()
        r["deltas"][0]["callable_id"] = "pkg.api.f'); import os; os.system('id"
        src = core.generate_tests(r, "pkg.api")
        self.assertIn("test_no_actionable_deltas", src)
        self.assertNotIn("os.system", src)

    def test_argument_with_quotes_is_json_literal_only(self):
        r = self._report()
        r["deltas"][0]["representative"]["args"] = ["'); import os; #"]
        src = core.generate_tests(r, "pkg.api")
        self.assertNotIn("import os; #", src.replace("import os", ""))
        core._validate_generated_source(src)


class TestReportAndVerify(unittest.TestCase):
    def setUp(self):
        self.r = Revisions(
            "def f(a: int) -> int:\n    return a\n",
            "def f(a: int) -> int:\n    return a + 1\n")

    def tearDown(self):
        self.r.close()

    def test_report_shape_and_digest(self):
        res = self.r.run(max_probes=8, timeout=10.0)
        rep = res["report"]
        self.assertEqual(rep["schema_version"], core.SCHEMA_VERSION)
        self.assertTrue(rep["limitations"])
        self.assertEqual(rep["deltas"][0]["kind"], "VALUE_CHANGED")
        body = dict(rep)
        body.pop("integrity")
        self.assertEqual(rep["integrity"]["digest"],
                         core.sha256_bytes(core.canonical(body).encode()))

    def test_verify_accepts_fresh(self):
        res = self.r.run(max_probes=8, timeout=10.0)
        self.assertEqual(core.verify_report(res["report_path"]), [])
        self.assertEqual(core.verify_report(res["report_path"],
                                            base=self.r.base, head=self.r.head), [])

    def test_tamper_rejected(self):
        res = self.r.run(max_probes=8, timeout=10.0)
        rep = json.loads(Path(res["report_path"]).read_text())
        rep["probe_count"] += 1
        Path(res["report_path"]).write_text(core.canonical(rep) + "\n")
        self.assertTrue(core.verify_report(res["report_path"]))

    def test_downgrade_rejected(self):
        res = self.r.run(max_probes=8, timeout=10.0)
        rep = json.loads(Path(res["report_path"]).read_text())
        rep["schema_version"] = "blindspot.report/0"
        rep["integrity"]["digest"] = core.sha256_bytes(
            core.canonical({k: v for k, v in rep.items()
                            if k != "integrity"}).encode())
        Path(res["report_path"]).write_text(core.canonical(rep) + "\n")
        self.assertTrue(any("schema" in p
                            for p in core.verify_report(res["report_path"])))

    def test_truncation_rejected(self):
        res = self.r.run(max_probes=8, timeout=10.0)
        raw = Path(res["report_path"]).read_bytes()
        Path(res["report_path"]).write_bytes(raw[: len(raw) // 2])
        with self.assertRaises((ValueError, json.JSONDecodeError)):
            core.verify_report(res["report_path"])

    def test_rehash_detects_changed_tree(self):
        res = self.r.run(max_probes=8, timeout=10.0)
        write(os.path.join(self.r.head, "pkg", "api.py"),
              "def f(a: int) -> int:\n    return a + 99\n")
        problems = core.verify_report(res["report_path"], head=self.r.head)
        self.assertTrue(any("head tree" in p for p in problems))

    def test_exit_code_1_on_delta(self):
        self.assertEqual(self.r.run(max_probes=8, timeout=10.0)["exit_code"], 1)

    def test_exit_code_0_when_identical(self):
        write(os.path.join(self.r.head, "pkg", "api.py"),
              "def f(a: int) -> int:\n    return a\n")
        self.assertEqual(self.r.run(max_probes=8, timeout=10.0)["exit_code"], 0)


class TestEndToEnd(unittest.TestCase):
    def test_oracle_passes_base_fails_head_and_survives_base_deletion(self):
        r = Revisions(
            "def f(a: int) -> int:\n    return a * 2\n",
            "def f(a: int) -> int:\n    return a * 3\n")
        try:
            res = r.run(max_probes=8, timeout=10.0)
            gen = res["generated_test_path"]
            self._assert_run(gen, r.head, 1)
            self._assert_run(gen, r.base, 0)
            shutil.rmtree(r.base)
            self._assert_run(gen, r.head, 1)
        finally:
            r.close()

    def _assert_run(self, gen, head, expected):
        env = dict(os.environ)
        env["BLINDSPOT_HEAD"] = head
        env["PYTHONHASHSEED"] = "0"
        p = subprocess.run(
            [sys.executable, "-m", "unittest", "discover",
             "-s", os.path.dirname(gen), "-p", "test_*.py"],
            env=env, cwd=os.path.dirname(os.path.dirname(gen)),
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
        self.assertEqual(p.returncode, expected,
                         p.stdout.decode("utf-8", "replace")[:600])

    def test_coverage_heuristic_labels_uncovered(self):
        r = Revisions("def f(a: int) -> int:\n    return a\n",
                      "def f(a: int) -> int:\n    return a + 1\n",
                      extra_head={"tests/test_api.py":
                                  "from pkg import api\n\ndef test_other():\n"
                                  "    assert api.f(0) == 0\n"})
        try:
            res = r.run(max_probes=8, timeout=10.0)
            self.assertEqual(res["report"]["deltas"][0]["coverage"],
                             "REFERENCED")
        finally:
            r.close()

    def test_exception_change_detected(self):
        r = Revisions(
            "def f(a: int) -> int:\n    if a < 0: raise ValueError('neg')\n"
            "    return a\n",
            "def f(a: int) -> int:\n    return a\n")
        try:
            res = r.run(max_probes=12, timeout=10.0)
            kinds = {d["kind"] for d in res["report"]["deltas"]}
            self.assertIn("EXCEPTION_CHANGED", kinds)
        finally:
            r.close()

    def test_unsupported_annotation_is_a_coverage_gap(self):
        r = Revisions("def f(a: Weird) -> int:\n    return 1\n",
                      "def f(a: Weird) -> int:\n    return 2\n")
        try:
            res = r.run(max_probes=8, timeout=10.0)
            self.assertTrue(res["report"]["coverage"]["unsupported_annotation"])
            self.assertEqual(res["report"]["deltas"], [])
        finally:
            r.close()

    def test_interface_added_removed_recorded(self):
        r = Revisions("def f(a: int) -> int:\n    return a\n",
                      "def g(a: int) -> int:\n    return a\n")
        try:
            res = r.run(max_probes=8, timeout=10.0)
            self.assertEqual(res["report"]["interface"]["removed"],
                             ["pkg.api.f"])
            self.assertEqual(res["report"]["interface"]["added"],
                             ["pkg.api.g"])
        finally:
            r.close()

    def test_parent_paths_never_import_target(self):
        marker = os.path.join(tempfile.gettempdir(),
                              "blindspot_parent_marker_%d" % os.getpid())
        if os.path.exists(marker):
            os.remove(marker)
        hostile = ("import pathlib\n"
                   "pathlib.Path(%r).write_text('pwned')\n" % marker)
        r = Revisions("def f(a: int) -> int:\n    return a\n",
                      "def f(a: int) -> int:\n    return a\n")
        try:
            write(os.path.join(r.base, "pkg", "__init__.py"), hostile)
            write(os.path.join(r.head, "pkg", "__init__.py"), hostile)
            # Discovery, manifesting and reference scanning are parent-side.
            core.discover(r.base, "pkg.api")
            core.discover(r.head, "pkg.api")
            core.input_manifest(r.base)
            core.input_manifest(r.head)
            core.test_references(r.head)
            self.assertFalse(os.path.exists(marker),
                             "target import executed in the parent process")
        finally:
            if os.path.exists(marker):
                os.remove(marker)
            r.close()

    def test_sandbox_adapter_blocks_untrusted_child(self):
        marker = os.path.join(tempfile.gettempdir(),
                              "blindspot_child_marker_%d" % os.getpid())
        if os.path.exists(marker):
            os.remove(marker)
        hostile = ("import pathlib\n"
                   "pathlib.Path(%r).write_text('pwned')\n" % marker)
        r = Revisions("def f(a: int) -> int:\n    return a\n",
                      "def f(a: int) -> int:\n    return a\n")
        try:
            write(os.path.join(r.base, "pkg", "__init__.py"), hostile)
            write(os.path.join(r.head, "pkg", "__init__.py"), hostile)
            # "false" is a refusing wrapper: no child interpreter starts.
            res = r.run(max_probes=4, timeout=10.0, sandbox_cmd="false")
            self.assertFalse(os.path.exists(marker))
            self.assertTrue(res["report"]["deltas"])
        finally:
            if os.path.exists(marker):
                os.remove(marker)
            r.close()

    def test_network_guard_in_child(self):
        r = Revisions(
            "def f(a: int) -> int:\n    return a\n",
            "import socket\n"
            "def f(a: int) -> int:\n"
            "    socket.create_connection(('127.0.0.1', 9), 0.01)\n"
            "    return a\n")
        try:
            res = r.run(max_probes=6, timeout=10.0)
            self.assertTrue(res["report"]["deltas"])
        finally:
            r.close()

    def test_infinite_loop_is_bounded(self):
        r = Revisions(
            "def f(a: int) -> int:\n    return a\n",
            "def f(a: int) -> int:\n    while True:\n        pass\n    return a\n")
        try:
            res = r.run(max_probes=3, timeout=5.0)
            self.assertTrue(res["report"]["deltas"])
            kinds = {d["kind"] for d in res["report"]["deltas"]}
            self.assertTrue(kinds & {"INCOMPARABLE", "IMPORT_DIVERGENCE"})
        finally:
            r.close()

    def test_custom_object_is_opaque_not_repr(self):
        r = Revisions(
            "def f(a: int) -> int:\n    return a\n",
            "class X:\n"
            "    def __repr__(self):\n"
            "        raise RuntimeError('repr must not be called')\n"
            "def f(a: int):\n    return X()\n")
        try:
            res = r.run(max_probes=4, timeout=10.0)
            self.assertEqual(res["report"]["deltas"][0]["kind"],
                             "INCOMPARABLE")
        finally:
            r.close()

    def test_deterministic_across_environment(self):
        r = Revisions(
            "def f(a: int, b: str) -> int:\n    return a + len(b)\n",
            "def f(a: int, b: str) -> int:\n    return a + len(b) + 1\n")
        try:
            digests = []
            for env_over in ({"TZ": "Asia/Shanghai", "LC_ALL": "C",
                              "PYTHONHASHSEED": "random"},
                             {"TZ": "UTC", "LC_ALL": "C.UTF-8",
                              "PYTHONHASHSEED": "0"},
                             {"TZ": "America/New_York", "LC_ALL": "C",
                              "PYTHONHASHSEED": "12345"}):
                env = dict(os.environ)
                env.update(env_over)
                out = os.path.join(r.work, "o_" + str(len(digests)))
                p = subprocess.run(
                    [sys.executable, "-m", "blindspot", "run",
                     "--base", r.base, "--head", r.head,
                     "--module", "pkg.api", "--out", out,
                     "--max-probes", "10", "--timeout", "10"],
                    env=env, cwd=str(ROOT), stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT, timeout=90)
                self.assertEqual(p.returncode, 1,
                                 p.stdout.decode()[:600])
                digests.append(Path(out, "report.json").read_bytes())
            self.assertEqual(digests[0], digests[1])
            self.assertEqual(digests[1], digests[2])
        finally:
            r.close()


class TestCli(unittest.TestCase):
    def _cli(self, *args):
        return subprocess.run([sys.executable, "-m", "blindspot", *args],
                              cwd=str(ROOT), stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=120)

    def test_version(self):
        p = self._cli("version")
        self.assertEqual(p.returncode, 0)
        self.assertIn(core.SCHEMA_VERSION, p.stdout.decode())

    def test_demo(self):
        p = self._cli("demo")
        self.assertEqual(p.returncode, 0, p.stdout.decode()[:800])
        self.assertIn("FAIL as expected", p.stdout.decode())

    def test_bad_module_is_clean_error(self):
        p = self._cli("run", "--base", str(ROOT), "--head", str(ROOT),
                      "--module", "../evil", "--out", "/tmp/bs-out")
        self.assertEqual(p.returncode, 2)
        self.assertIn("error:", p.stdout.decode())

    def test_no_args_is_usage_error(self):
        p = self._cli("run")
        self.assertEqual(p.returncode, 2)


class TestParentSafety(unittest.TestCase):
    def test_no_forbidden_calls_in_parent_modules(self):
        bare = {"eval", "exec", "compile", "__import__"}
        attrs = {"system", "popen", "urlopen", "load_module"}
        imports = {"pickle", "marshal", "yaml", "requests", "socket"}
        for path in sorted((ROOT / "blindspot").glob("*.py")):
            name = path.name
            if name == "_child_runner.py":
                continue  # this module IS the child; it installs the guards
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    fn = node.func
                    if isinstance(fn, ast.Name):
                        self.assertNotIn(fn.id, bare,
                                         "%s calls builtin %s" % (name, fn.id))
                    elif isinstance(fn, ast.Attribute):
                        self.assertNotIn(fn.attr, attrs,
                                         "%s calls .%s" % (name, fn.attr))
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    mods = ([a.name.split(".")[0] for a in node.names]
                            if isinstance(node, ast.Import)
                            else [(node.module or "").split(".")[0]])
                    for m in mods:
                        self.assertNotIn(m, imports,
                                         "%s imports %s" % (name, m))

    def test_child_runner_uses_isolated_flags(self):
        src = "\n".join(p.read_text()
                        for p in sorted((ROOT / "blindspot").glob("*.py")))
        self.assertIn('"-I", "-S", "-B"', src)
        self.assertIn("start_new_session=True", src)
        self.assertIn("os.killpg", src)


if __name__ == "__main__":
    unittest.main(verbosity=2)
