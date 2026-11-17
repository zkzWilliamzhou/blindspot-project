# ADR-0002: Generated tests use unittest.TestCase

Status: accepted, 2026-11-11

## Context

The generated oracle must be committable and runnable with zero third-party dependencies, and must remain runnable after `base/` is deleted. The build environment has no pytest installed.

## Decision

Emit a `unittest.TestCase` subclass. pytest also collects it, so users of either runner can use the file. Values are JSON literals only; identifiers pass an allow-list; the generated source is parsed with `ast` and rejected if any node is outside the allow-list.

## Consequences

Generated tests assert a canonical outcome, not a pretty error message. Each test carries a comment naming the callable, probe id and delta kind so a reviewer can trace the oracle. No `assertEqual` on user `__repr__`.
