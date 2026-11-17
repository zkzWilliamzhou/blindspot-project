"""Documentation and supply-chain gate. Run: python tools/check_docs.py"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

REQUIRED = ["README.md", "SECURITY.md", "CONTRIBUTING.md", "CHANGELOG.md",
            "LICENSE", "PLAN.md", "DESIGN.md", "GLOSSARY.md", "AGENTS.md",
            "WORKFLOW.md", "GRILL_LOG.md", "REVIEW_LOG.md",
            "docs/architecture-review.html",
            "research/README.md", "research/novelty-scout.md",
            "research/star-reality.md", "research/threat-model-v2.md",
            "research/competitor-verification.md",
            "research/assets/fig_100k_categories.png",
            "research/assets/data_100k_sample.csv",
            "research/assets/fig_coverage.png"]

BANNED = ["safe to install", "guarantees safety", "100% safe",
          "is a cryptographic signature", "no bugs", "fully secure",
          "Here's the thing", "综上所述", "在当今", "game-changer"]

README_SECTIONS = ["Install", "Quick start", "What it does", "Limitations",
                   "How it works", "Contributing"]


def main():
    problems = []
    for rel in REQUIRED:
        if not (ROOT / rel).is_file():
            problems.append("missing %s" % rel)
    readme = (ROOT / "README.md").read_text(encoding="utf-8") \
        if (ROOT / "README.md").exists() else ""
    sec = (ROOT / "SECURITY.md").read_text(encoding="utf-8") \
        if (ROOT / "SECURITY.md").exists() else ""
    allprose = readme + sec + \
        (ROOT / "DESIGN.md").read_text(encoding="utf-8") \
        if (ROOT / "DESIGN.md").exists() else readme + sec
    for phrase in BANNED:
        if phrase in allprose:
            problems.append("banned phrase %r" % phrase)
    for s in README_SECTIONS:
        if s.lower() not in readme.lower():
            problems.append("README missing section %r" % s)
    if "NOT a security boundary" not in sec:
        problems.append("SECURITY.md missing trust-model statement")
    if "dependencies = []" not in (ROOT / "pyproject.toml").read_text():
        problems.append("pyproject declares runtime dependencies")
    if not re.search(r"MIT", (ROOT / "LICENSE").read_text()):
        problems.append("LICENSE is not MIT")
    vendor = list((ROOT / "docs/method").glob("*.md")) \
        if (ROOT / "docs/method").is_dir() else []
    if len(vendor) < 10:
        problems.append("method skills not vendored (%d)" % len(vendor))
    if problems:
        for p in problems:
            print("FAIL " + p)
        print("docs gate: %d problems" % len(problems))
        return 1
    print("docs gate: OK (%d required files, %d vendored method skills)" %
          (len(REQUIRED), len(vendor)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
