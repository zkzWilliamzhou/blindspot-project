# Method skill sources

The team installed these repositories as methodology references. Their `SKILL.md` files are vendored under this directory so a contributor can read the exact workflow without network access. Each file keeps its upstream license; this directory is reference material, not a redistributable plugin.

| Vendored file | Upstream | Purpose in this project |
|---|---|---|
| `obra-brainstorming.md` | `obra/superpowers` | Design before code; the hard gate that blocked implementation until the design was approved. |
| `obra-tdd.md` | `obra/superpowers` | Red-green-refactor discipline for the test suite. |
| `obra-systematic-debugging.md` | `obra/superpowers` | Reproduce, isolate, fix, verify for review-round defects. |
| `obra-verification-before-completion.md` | `obra/superpowers` | Evidence before claims. Every green gate has a fresh command. |
| `obra-requesting-code-review.md` | `obra/superpowers` | Structured review requests across the 11 rounds. |
| `obra-subagent-driven-development.md` | `obra/superpowers` | Role-structured work units with quality gates. |
| `matt-codebase-design.md` | `mattpocock/skills` | Module / interface / depth / seam / adapter / leverage / locality vocabulary. |
| `matt-improve-codebase-architecture.md` | `mattpocock/skills` | The deepening method used in `docs/architecture-review.html`. |
| `matt-tdd.md` | `mattpocock/skills` | Test-first work. |
| `matt-code-review.md` | `mattpocock/skills` | Review checklist. |
| `matt-grilling.md` | `mattpocock/skills` | Frontier-based design tree used in `GRILL_LOG.md`. |
| `matt-grill-me.md` | `mattpocock/skills` | Self-grilling the plan. |
| `matt-diagnosing-bugs.md` | `mattpocock/skills` | Root-cause analysis. |
| `tomerose-stop-slop.md` | `tomerose/stop-slop` | Prose quality gate for README and docs. |
| `anthropic-skill-creator.md` | `anthropics/skills` | Skill format and progressive disclosure reference. |
| `vercel-writing-guidelines.md` | `vercel-labs/agent-skills` | Documentation voice and formatting checks. |

Repositories fetched: `anthropics/skills`, `mattpocock/skills`, `vercel-labs/agent-skills`, `vercel-labs/skills`, `obra/superpowers`, `tomerose/stop-slop`, `agentskills/agentskills`, `vercel-labs/guarded-fetch`. The `agentskills/agentskills` standard and `vercel-labs/skills` CLI informed the SKILL.md format. `vercel-labs/guarded-fetch` was reviewed for SSRF-safe fetch design; blindspot makes no network calls, so it was not vendored into the runtime.

Two other candidates were searched for but no installed skill was found in this environment: `improve-codebase-architecture` as a standalone skill and a `brainstorming superpowers` bundle. Both were taken directly from their upstream repositories instead, which is why the raw method documents are here.
