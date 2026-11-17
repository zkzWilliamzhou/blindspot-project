# ADR-0001: Never import target code in the parent process

Status: accepted, 2026-11-11

## Context

Discovery must read two untrusted revision trees. Importing a target module runs its top-level code, decorators and metaclasses in the manager process, which also holds the report writer and the generated-test emitter.

## Decision

Discovery uses `ast.parse` on file bytes only. The parent contains no `importlib` of target modules, no `eval`, `exec`, `compile`, `pickle`, `marshal`, `yaml.load` or build-hook execution on user input. All target execution happens in short-lived child interpreters.

## Consequences

Relative imports and runtime-registered callables are invisible to discovery. This is a documented coverage gap (`coverage.unsupported_interface`), not a silent success. A contract file can declare callables explicitly.

Tests: `tools/audit.py` asserts no forbidden call in parent modules; round R4 asserts a hostile `__init__.py` never executes in the parent.
