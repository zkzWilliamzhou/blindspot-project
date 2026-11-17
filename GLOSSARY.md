# GLOSSARY.md

Domain terms. Architecture vocabulary comes from `mattpocock/skills/engineering/codebase-design` and is used exactly: **module**, **interface**, **implementation**, **depth**, **seam**, **adapter**, **leverage**, **locality**. Do not substitute "component", "service", "API" or "boundary".

| Term | Meaning in this project |
|---|---|
| **Module** | Anything with an interface and an implementation: a function, a class or a package. Scale-agnostic on purpose. |
| **Interface** | Everything a caller must know: signature, invariants, ordering, error modes, configuration, performance limits. |
| **Implementation** | The code inside a module. |
| **Depth** | Leverage at the interface: how much behavior a caller exercises per unit of interface learned. |
| **Seam** | The location where an interface lives and behavior can be swapped without editing that place. |
| **Adapter** | A concrete thing satisfying an interface at a seam. Direct-subprocess runner, sandbox-wrapped runner and in-memory fake are three adapters. |
| **Leverage** | What callers get from depth: one implementation pays back across N call sites and M tests. |
| **Locality** | What maintainers get: change, bugs and verification concentrate in one place. |
| **Revision** | One directory holding one snapshot of the target package (`base` or `head`). |
| **CallableSpec** | The declared interface of one function: module, qualified name, parameter annotations, return annotation. Produced by `ast`, never by import. |
| **Probe** | One deterministic argument vector plus the callable id it targets. |
| **Outcome** | The canonicalized result of one probe against one revision. |
| **BehaviorDelta** | A callable whose outcomes differ between base and head, with a representative minimal probe. |
| **Oracle** | The base-derived expected outcome encoded into a generated regression test. |
| **Coverage heuristic** | A static reference check over head test files. Labeled heuristic; it is not real coverage. |
| **Integrity digest** | sha256 over canonical report bytes. Detects accidental change. Never called a signature. |
| **Generated test** | A `unittest.TestCase` file asserting oracles against head. Must pass on base and fail on head. |
