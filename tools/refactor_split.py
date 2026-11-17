"""One-shot architecture refactor splitter. Historical record of the R9 refactor.

It split the original monolithic core.py into deep modules along its section
seams and left core.py as a thin facade. Behavior stayed byte-identical;
tools/golden.py check was the gate. Do NOT re-run: it refuses to overwrite an
already-refactored tree, since core.py is now the facade rather than the source.
"""
from pathlib import Path

PKG = Path("blindspot")
if PKG.joinpath("foundation.py").exists():
    raise SystemExit("refactor already applied; this splitter is a one-shot record")
src = PKG.joinpath("core.py").read_text(encoding="utf-8").splitlines()

MARKERS = [
    "filesystem", "annotation IR", "probe algebra", "discovery", "contract",
    "probes", "child runner", "comparison", "coverage", "report",
    "generated tests", "verify", "pipeline",
]

idx = {}
for i, line in enumerate(src):
    for m in MARKERS:
        if line.startswith("# ---") and line.rstrip().endswith(m):
            idx[m] = i

# Lines 11..69: imports, constants, BlindspotError, canonical, sha256 helpers.
header = "\n".join(src[10:69])


def section(name, end=None):
    start = idx[name]
    stop = idx[end] if end else len(src)
    return "\n".join(src[start:stop])


FOUNDATION = '''"""Foundation module: shared primitives behind a small interface.

Callers import constants, canonical(), sha256 helpers, BlindspotError and the
filesystem boundary. Byte limits, hashing and path safety live here, so no
other module has to know them.
"""
''' + header + "\n\n" + section("filesystem", "annotation IR") + "\n"

PROBES = '''"""Probe module: turns declared interfaces into deterministic input vectors.

Public interface: discover(), annotation_descriptor(), load_contract(),
build_probes(). The annotation IR, value algebra and contract validation are
implementation details hidden behind that seam.
"""
from __future__ import annotations

import ast
import itertools
import json
import math
import random

from .foundation import (
    IDENT_RE, MAX_FILE_BYTES, MAX_PROBES_HARD, BlindspotError, _module_path,
    canonical, sha256_bytes,
)

''' + section("annotation IR", "probe algebra") + "\n\n" + \
    section("probe algebra", "discovery") + "\n\n" + \
    section("discovery", "contract") + "\n\n" + \
    section("contract", "probes") + "\n\n" + \
    section("probes", "child runner") + "\n"

RUNNER = '''"""Runner module: executes one revision behind a single interface.

Public interface: _run_revision(). The child interpreter, environment scrubbing,
resource limits and timeout handling are implementation details. A deployment
can swap this adapter for a sandbox-wrapped one without touching the pipeline.
"""
from __future__ import annotations

import json
import os
import shlex
import subprocess
import sys

from .foundation import MAX_READ_BYTES, canonical

''' + section("child runner", "comparison") + "\n"

ORACLE = '''"""Oracle module: classifies deltas and emits reports and tests.

Public interface: compare(), test_references(), build_report(),
render_markdown(), generate_tests(), verify_report(), classify(). The
canonicalization rules, generated-test preamble and AST allow-list are hidden
behind this seam.
"""
from __future__ import annotations

import ast
import json
import os

from .foundation import (
    DEFAULT_LIMITATIONS, IDENT_RE, MAX_READ_BYTES, SCHEMA_VERSION,
    TOOL_VERSION, BlindspotError, _collect_py_files, canonical,
    input_manifest, sha256_bytes,
)

''' + section("comparison", "coverage") + "\n\n" + \
    section("coverage", "report") + "\n\n" + \
    section("report", "generated tests") + "\n\n" + \
    section("generated tests", "verify") + "\n\n" + \
    section("verify", "pipeline") + "\n"

FACADE = '''"""Orchestration facade. Re-exports the public surface of the deep modules.

The pipeline is the only workflow here. Callers keep importing `blindspot.core`
exactly as before; the implementation now lives in foundation, probes, runner
and oracle. See docs/architecture-review.html for the deepening decisions.
"""
from __future__ import annotations

import os
import shutil
import tempfile

from .foundation import (
    DEFAULT_LIMITATIONS, DOTTED_RE, IDENT_RE, MAX_FILE_BYTES,
    MAX_PROBES_HARD, MAX_READ_BYTES, MAX_TOTAL_BYTES, SCHEMA_VERSION,
    SKIP_DIRS, TOOL_VERSION, BlindspotError, _check_root,
    _collect_py_files, _module_path, canonical, input_manifest,
    sha256_bytes, sha256_file,
)
from .probes import (
    _desc, _make_spec, _name_of, _reject_constant, _validate_json_value,
    _values_for, annotation_descriptor, build_probes, discover,
    load_contract,
)
from .runner import _run_revision
from .oracle import (
    _GENERATED_PREAMBLE, _validate_generated_source, build_report, classify,
    compare, generate_tests, render_markdown, test_references,
    verify_report,
)

''' + section("pipeline") + "\n"

for name, text in (("foundation.py", FOUNDATION), ("probes.py", PROBES),
                   ("runner.py", RUNNER), ("oracle.py", ORACLE),
                   ("core.py", FACADE)):
    PKG.joinpath(name).write_text(text, encoding="utf-8")
    print("wrote %-16s %4d lines" % (name, len(text.splitlines())))
