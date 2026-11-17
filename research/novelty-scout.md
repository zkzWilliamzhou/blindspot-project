# Developer-Tool Novelty Scout Memo — November 10, 2026

## Executive conclusion

None of the three proposals is a greenfield category. AI Agent Skills already have dedicated offline static scanners, including at least one tool explicitly covering SKILL.md, hidden instructions, credential access, exfiltration, unpinned runners, and destructive actions [1][14]. Differential runtime-behavior diffing is no longer purely academic either: RealDiff executes both revisions, records arguments and return values, subtracts noise, reports changed behavior, and identifies changed values that running tests did not assert [7][8]. Least-privilege enforcement is even more crowded across kernel, container, sandbox, MCP-gateway, and agent-firewall layers [9][10][11][12]. The defensible recommendation is therefore a narrow derivative of concept (B): **not another generic diff or mutation tool, but a portable cross-language differential oracle generator that observes both revisions only through declared program interfaces and emits a minimal failing-behavior specification plus a coverage gap for each delta**. Even that must be described as “not yet demonstrated” rather than proven novel, because public evidence on RealDiff’s probe model and the absence of this exact product is incomplete.

## Investigation standard and how evidence was treated

This memo counts a feature as “covered” only when a public repository or project documentation describes the corresponding mechanism. It does **not** infer coverage from brand names, marketing categories, or similarity in problem statements. Where a claim could not be verified from an accessible primary page, the table labels it *unverified*. The exercise is also constrained by an evidence problem: open-source search engines are neither a complete global registry nor a stable historical index. A query that returns no exact match does not prove that no such tool exists; it establishes only that no strong public evidence was found. The same caution applies to GitHub star counts, which can be deleted, transferred, merged, re-counted after repository renames, or excluded from lists for being a non-software aggregate rather than a code repository.

## Concept A: Skills-package verifier is already crowded, not genuinely open

**Rating: crowded.** The target is effectively “SKILL.md-aware SAST plus policy gate,” and several tools explicitly inspect SKILL.md, plugins, or MCP configuration. Nyuway Skill Scanner claims offline deterministic scanning, 21 rules, file-and-line evidence, and checks for invisible instructions, credential access, exfiltration, unpinned runners, encoded execution, persistence, and auto-hooks [1]. SkillTotal states that its static engine and CLI are open source under Apache-2.0, run locally, and analyze SKILL.md, prompt/instruction text, capabilities, and data flows [2]. Vetskill separately claims offline rules for SKILL.md, plugins, and `.mcp.json`, including invisible instructions, secret reads, exfiltration, unpinned packages, and a model-assisted review [3]. The Skill Quality Suite states it lints and validates SKILL.md, scans for secrets, prompt injection, and dangerous scripts, and is Python standard-library-only with an offline deterministic static mode [4]. Hol-guard also documents local scanning of agent plugins, skills, and MCP integrations, producing text, JSON, Markdown, and SARIF reports [13]. Thus the exact artifact class is already occupied by multiple competing tools.

| Candidate | URL/repository | Confirmed coverage | Material gap versus the full brief |
|---|---|---|---|
| Nyuway Skill Scanner | github.com/Nyuway-Cybersecurity/nyuwayskillscanner | Offline deterministic scan; SKILL.md; hidden/unicode instructions; credential reads; exfiltration; unpinned `npx`/`uvx`/`pip`; persistence; auto-hooks [1] | Public evidence does not establish a single stable, standardized portable verdict schema or comprehensive instruction-flow and taint modeling; exact report schema is unverified [1] |
| SkillTotal | skilltotal.ai; stated open-source engine/CLI | Local static analysis; SKILL.md, tool metadata, instructions, capabilities, data flow; file/line evidence [2] | Human-oriented scanner plus hosted service; exact open-repository identity and depth of secret/command execution semantics require independent verification [2] |
| Vetskill | github.com/bayuh85/vetskill | Offline rules; SKILL.md, plugins, MCP config; hidden instructions; credential theft; exfiltration; unpinned packages [3] | Review mode calls a model, so the whole product is not the requested model-free deterministic verifier; exact portable-verdict schema unverified [3] |
| Skill Quality Suite | github.com/letsloose501/skill-quality-suite | SKILL.md lint/validation; security scan; secrets, prompt injection, dangerous scripts; offline deterministic static half [4] | Broad scope includes compatibility and evaluation; the precise coverage of bundled JS/Python/shell semantics, hooks, and standardized machine-readable verdict needs verification [4] |
| Hol-guard | github.com/hashgraph-online/hol-guard | Local skill/MCP/plugin checks; manifests, secrets, transports, commands, approval defaults; JSON/Markdown/SARIF [13] | Maintains a trust score; trust scoring and a universal stable verdict envelope need independent verification [13] |
| skills.sh registry audits | skills.sh | Marketplace/registry trust surface and audits | Does not replace a portable local pre-install verifier; exact rule set and report schema are unverified |
| Snyk/Cisco agent scanners | Snyk; Cisco agent/plugin scanning | General agent, tool, and supply-chain security posture | Public evidence here does not show SKILL.md-specific, deterministic, bundled-asset static semantics plus a portable trust verdict [13] |
| Generic SAST/secret scanners | gitleaks, semgrep, trufflehog | Secrets, code patterns, or configuration rules | Do not jointly model Markdown instructions, YAML front matter, skill lifecycle, and tool/command capability intent |

The precise wording of the proposed gap cannot be defended as “no existing tool.” The honest residual opportunity is narrower: **a portable, versioned, and independently consumable trust-verdict contract for Agent Skills packages that combines SKILL.md instruction semantics, YAML front matter, bundled scripts, and hook/configuration behavior into one deterministic evidence bundle**. This would compete directly with Nyuway, SkillTotal, Vetskill, the Skill Quality Suite, and hol-guard rather than occupy an empty category. It is therefore not recommended as the strongest concept.

## Concept B: Runtime behavior diffing exists, but the requested oracle-generation loop does not appear to be solved

**Rating: partially open.** Difftastic and Gumtree are structural or AST differencing tools, not differential testers [5][6]. Stryker and mutmut mutate the code under test and run existing tests; they do not preserve the original revision while generating probes to expose observable deltas between two candidate implementations [15]. RealDiff is the main disproof: it checks out both revisions, instruments builds, runs the same existing tests, records method arguments and return values, subtracts a self-noise baseline, collapses cascading trace divergence, and flags changed values that executing tests did not assert [7][8]. It supports .NET, Java, Node/TypeScript, Go, Rust, and Python [7]. That makes “run both versions and report behavior deltas” crowded rather than novel.

The requested tool goes further in two specific respects. First, it is to **auto-generate probes**; RealDiff explicitly states that it runs the same existing tests and does not generate tests or infer behavior from source [8]. Second, it asks for the **set of observable behavior deltas** and the subset not covered by tests. RealDiff reports trace deltas and test-oracle gaps, but the retrieved evidence does not establish that it produces a stable, language-neutral specification of externally observable changed behavior [7][8]. This is an inference boundary, not a proof of absence: the project may contain additional modules, and full source access was limited during this investigation.

| Candidate | URL/repository | Confirmed coverage | Material gap versus the full brief |
|---|---|---|---|
| RealDiff | github.com/issacnitin/RealDiff | Builds and instruments base and PR; executes both; records method arguments/returns/exceptions/call order; noise subtraction; causal frontier; behavior gaps [7][8] | Runs existing tests rather than auto-generating probes; trace-level deltas are not equivalent to a declared observable-behavior specification [8] |
| Difftastic | github.com/Wilfred/difftastic | Syntax/structural diff; parse-tree comparison; human-readable diff output [5] | No execution, no probes, no behavior deltas, no coverage gap analysis |
| Gumtree / Gumtree-Spoon AST Diff | github.com/pouryafard75/gumtree-spoon-ast-diff | AST edit scripts: add/delete/update/move; Java-oriented Spoon integration [6] | Source-tree difference only; no observable runtime behavior and no tests/probes |
| Stryker | stryker-mutator.io/docs; github.com/stryker-mutator | Mutates source; runs tests; killed/survived mutants; mutation score [15] | Tests original code against mutations; does not compare base and changed implementations through a generated oracle |
| Mutmut | github.com/boxed/mutmut | Python mutation testing; incremental work; interactive mutant review [16] | Mutates implementation rather than generating input probes for a before/after comparison |
| MaruCheck | marucheck.dev | Local verifier; Git diff; Quality Contracts; evidence directory; mutation-style test checks [17] | Contract-driven semantic-drift detection, not automatic probe generation against two executed revisions |
| Approval/snapshot tools | jest, pytest, approvaltests | Record and approve outputs; flag changed snapshots | Fixed test-suite oracle; not a differential oracle generator across arbitrary revisions |
| Differential fuzzing research | Academic differential testing literature | Generate inputs expected to yield identical behavior | Research lineage exists, but no single identified open-source product satisfies the complete requested workflow |

The strongest defensible recommendation is therefore concept (B), **but only with a narrower, falsifiable value proposition**. It should be described as a differential oracle generator, not a “behavior-change detector,” because that latter category already has at least one direct execution-based implementation. The product should use both revisions to synthesize executable probes through public interfaces, classify externally observable equivalence boundaries, and emit a compact test-specification delta with proof obligations and coverage gaps. Its first hard validation should be reproducing a published RealDiff scenario and showing what RealDiff cannot: a failing test or specification for the changed equivalence class, rather than a trace-level finding.

## Concept C: The enforcement pieces exist; synthesis and readable policy are the narrowest gap

**Rating: crowded at the enforcement layer; synthesis and cross-layer presentation remain partially open.** Linux namespaces, seccomp, capabilities, and private filesystems are the domain of Firejail, bubblewrap, and Landlock [9][10][11]. Containers and Dev Containers isolate environments but are not generally an agent policy-synthesis product. Agent-specific gateways and firewalls include eunox for MCP capability manifests, observed-call suggestion, and audit logs; Stroq for provenance-taint and tool-call policy; and hol-guard for pre-execution local policy with audit receipts [12][13][18]. The space is fragmented, but it is not empty.

Firejail is a GPLv2 SUID Linux sandbox using namespaces and seccomp-bpf, with profiles and process restrictions [9]. Bubblewrap is a low-level, policy-neutral building block for unprivileged mount, PID, IPC, network, and seccomp isolation [10]. Landlock is a kernel access-control mechanism, not a policy-learning agent [11]. These projects demonstrate mature file and system-call enforcement but do not themselves promise a single observed run, a least-privilege policy, and a readable violation diff for a coding agent’s full workflow. Eunox focuses on MCP tool calls and can suggest a manifest from a recorded observed run, but its described enforcement target is the MCP boundary, not necessarily shell, filesystem, and network access as one unified policy [12]. Hol-guard documents a local action firewall, audit receipts, and inventory but not automatic least-privilege synthesis from a single observed run [13]. Vercel’s Run SDK is a QuickJS sandbox for agent-generated JavaScript/TypeScript with explicit host functions, not a whole coding-agent firewall [19].

| Candidate | URL/repository | Confirmed coverage | Material gap versus the full brief |
|---|---|---|---|
| Firejail | github.com/netblue30/firejail | Linux SUID sandbox; namespaces; seccomp-bpf; capabilities; profiles [9] | No AI-agent observed-run learning or readable high-level policy diff; Linux-only |
| Bubblewrap | github.com/containers/bubblewrap | Unprivileged user namespaces; empty rootfs; selective bind mounts; PID/IPC/network isolation; seccomp [10] | Low-level policy-neutral primitive, not an agent-specific policy synthesizer or audit product |
| Landlock | kernel.org Documentation/security/landlock.rst | Kernel-enforced filesystem access control; unprivileged use; composable restrictions [11] | Kernel mechanism only; no run observation, policy synthesis, command guard, or human-readable diff |
| sandbox-exec | Apple `sandbox-exec`/sandbox documentation | macOS sandbox profiles and enforcement | No automatic policy learning from an observed agent run; macOS-specific and profile-language dependent |
| Docker / Dev Containers | docker; github.com/microsoft/devcontainers | Isolated filesystem/process/network execution environments | Isolation boundary, not observed-run synthesis, capability firewall, or violation-diff product |
| Eunox | github.com/eunolabs/eunox | MCP proxy; observed call suggestions; manifest; enforcement; audit log [12] | Focus is MCP rather than unified filesystem/shell/network enforcement; full command semantics require source verification [12] |
| Stroq | github.com/AGGIB/Stroq | Local action firewall; provenance/taint; policy; audit [18] | Observed-run policy synthesis and unified filesystem/network/command violation diff require independent verification [18] |
| Hol-guard | github.com/hashgraph-online/hol-guard | Local pre-execution checks; action firewall behavior; audit receipts; SARIF/JSON/Markdown output [13] | No verified claim of single-observed-run least-privilege synthesis or unified cross-layer enforcement [13] |
| Pipelock | pipelab.org/pipelock | Proxy-based HTTP, WebSocket, MCP, A2A traffic enforcement [20] | Network/MCP mediation rather than whole-agent filesystem/command policy synthesis |
| Vercel Run SDK | github.com/vercel-labs/run | QuickJS sandbox for agent-generated JS/TS; allowlisted host functions; interrupt/resume [19] | Language-runtime sandbox, not a general coding-agent capability firewall |

The honest residual gap is: **synthesize one least-privilege capability policy from a recorded agent run and enforce a unified filesystem–network–command contract with a violation diff that explains the missing capability in the policy language**. This is plausible but not recommended over B. The reason is simple: the building blocks are mature and numerous, while the desired product requires invasive host/agent integration. Several projects already mediate agent actions or provide the underlying sandbox, so differentiation would depend on unproven claims about policy learning and host coverage. Without demonstrating those integrations, the project would look like another thin policy layer over existing isolation.

## Recommended concept and exact defensible positioning

**Recommendation: pursue a narrowly defined differential oracle generator derived from concept (B), not the original undifferentiated proposal.** The exact gap should be worded as:

> **No identified open-source tool both generates executable probes from the declared interfaces of a before/after code revision and emits a portable set of externally observable behavior deltas plus a machine-readable specification of which changed observable behaviors have no covering test or generated oracle.**

This wording avoids claiming that no tool executes both revisions—RealDiff does—and avoids claiming that differential testing, mutation testing, structural diffing, or fuzzing do not exist. It instead identifies the missing combination of **interface-aware probe synthesis**, **externally observable equivalence classification**, and **portable test-gap obligations**.

The recommended prototype must meet four gates to remain credible:

1. Instrument neither the base nor the changed code: generate probes from declared APIs, CLI contracts, schemas, types, or replayable interface traces.
2. Produce both human-readable behavior deltas and a stable machine artifact, such as a versioned test-specification or SARIF-like findings document.
3. Classify whether a changed behavior is covered by an existing test, exercised by a generated probe, or unsupported because the interface contract is absent.
4. Reproduce a documented RealDiff scenario and demonstrate an output it does not provide—preferably a minimal generated test that fails against the changed revision while documenting the allowed equivalence boundary.

If the project cannot demonstrate (4), it should be repositioned as an interface-fuzzing or specification-mining workflow rather than a differential behavior detector. That would remain useful but no longer support the claimed uniqueness.

## Roughly how many repositories have crossed 100,000 GitHub stars

As of the requested late-2026 date, the defensible answer is **at least eight software repositories**; it is not a complete global census. Star-History’s September 2, 2026 analysis excluded skills, curricula, and awesome-style aggregators and listed eight software projects already above 200,000 stars [21]. Because the 200,000 threshold is stricter than 100,000, those eight are a proven lower bound for the latter. By November 10, 2026, the same source’s repository view showed `torvalds/linux` at approximately 255,100 stars, while the September analysis had listed it at 245,917 [21][22]. This confirms that stars continue to change and that a one-time ranking cannot be treated as permanent.

| Repository | Category | September 2, 2026 stars | Note |
|---|---|---:|---|
| openclaw/openclaw | AI coding agent / agent runtime | 388,577 | Fastest historical rise cited in the source [21] |
| react/react | Web framework | 248,653 | Front-end JavaScript framework [21] |
| torvalds/linux | Operating-system kernel | 245,917; ~255,100 by Nov 10, 2026 | Linux kernel source tree [21][22] |
| NousResearch/hermes-agent | AI agent framework | 239,699 | AI agent project [21] |
| vuejs/vue | Web framework | 211,266 | Front-end JavaScript framework [21] |
| deepseek-ai/deepseek-harness | AI coding harness | 208,834 | Crossed 100,000 on its second day [21] |
| anomalyco/opencode | AI coding agent | 203,145 | AI agent project [21] |
| n8n-io/n8n | Workflow automation | 203,097 | Automation platform; seven years to 200,000 stars [21] |

Four of the eight are AI agent projects, while two are JavaScript front-end frameworks, one is a workflow automation platform, and one is the Linux kernel. This is a categorical observation, not a complete taxonomy: the set is tiny, rapidly changing, and likely biased toward consumer-developer mindshare and recent AI hype. “AI agents” is itself broad, covering coding harnesses, agent frameworks, and developer tools. The list should not be used as a market-sizing sample.

## What cannot be proven

Global novelty cannot be proven by web search. The absence of a matching search result is not evidence that no closed-source product, academic prototype, private repository, fork, or differently named tool exists. Several relevant repository pages were inaccessible during this research, including direct GitHub project pages for the candidate tools; their features were therefore corroborated only by retrieved documentation, project descriptions, or user/community summaries. RealDiff’s complete probe-generation behavior could not be verified from source, so the stated gap is “not identified” rather than “none.” Hol-guard and eunox also require source-level verification before claims about their policy-learning, command-interception, and cross-host capabilities can be treated as final.

Star counts cannot be proven complete either. GitHub’s public UI and third-party analytics change over time; repositories can be created, transferred, renamed, archived, or deleted. Star totals also do not measure active use, code quality, security, production deployments, or novelty. The eight-repository lower bound is based on one Star-History analysis that excludes skill/curriculum/awesome repositories [21]. A fresh API-backed count on the decision date is required before using the number externally.

## Final disposition

Concept (A) should be rejected as a uniqueness play: dedicated SKILL.md verifiers and broader agent-plugin scanners already exist [1][2][3][4][13]. Concept (C) should be rejected as a standalone open-space claim because it overlaps mature kernel, container, sandbox, MCP, and agent-firewall projects [9][10][11][12][13]. Concept (B) retains the strongest defensible gap, but only if repositioned from behavior-change detection to **portable differential oracle generation and test-specification gap reporting**. The team should start with a head-to-head evaluation against RealDiff rather than writing a generic “run both versions” tool. If the project cannot outperform RealDiff on probe generation, portable specification output, and minimal failing-oracle creation, the novelty case collapses.

## Citation sources

[1] https://dev.to/hritvik_thakur_c2af0d672e1/built-an-offline-static-scanner-for-ai-agent-skills-skillmd-to-detect-prompt-injections-and-4igl
> “Dual Scanning: Scans natural language instructions in SKILL.md alongside Python, JS, Shell, and PowerShell scripts.”

[2] https://www.skilltotal.ai/about
> “The full static engine and CLI are open source under Apache-2.0 — the same code runs on this site and locally.”

[3] https://www.worldprogramming.org/posts/vetskill-scan-a-claude-code-skill-for-hidden-instructions-and-credential-theft-before-you-install-it-1rctls
> “vetskill scan reads a skill, a folder of skills, a Claude plugin or an .mcp.json the way the agent would, and runs 21 deterministic rules.”

[4] https://claude-updates.com/posts/skill-quality-suite-q0efs
> “SQS is a linter, validator, security scanner and evaluation harness for AI Agent Skills (SKILL.md).”

[5] https://difftastic.wilfred.me.uk/
> “Difftastic is a CLI diff tool that compares files based on their syntax, not line-by-line.”

[6] https://repositorio.ulisboa.pt/bitstream/10451/50658/1/TM_Nuno_Castanho.pdf
> “GumTree does not compute the shortest edit script but instead computes the one that reflects the developer’s intent.”

[7] https://linuxcommandlibrary.com/man/realdiff
> “It does not mutate production code, generate tests, or infer behavior from source.”

[8] https://linuxcommandlibrary.com/man/realdiff
> “A behavior gap is a changed value that at least one executing test did not assert on.”

[9] https://github.com/netblue30/firejail
> “Firejail is a SUID sandbox program that reduces the risk of security breaches by restricting the running environment of untrusted applications using Linux namespaces and seccomp-bpf.”

[10] https://www.linuxlinks.com/bubblewrap-low-level-unprivileged-sandboxing-tool/
> “bubblewrap is a low-level utility for constructing sandboxed process environments.”

[11] https://www.kernel.org/doc/html/next/security/landlock.rst
> “Landlock's goal is to create scoped access-control (i.e. sandboxing).”

[12] https://lobehub.com/mcp/eunolabs-eunox
> “eunox is an MCP capability firewall that enforces least-privilege MCP capabilities at discovery and invocation time.”

[13] https://www.offsecblog.com/2026/10/hol-guard-for-runtime-security-of-ai.html?m=1
> “Every allow, block, and approval generates a local receipt.”

[14] https://github.com/Nyuway-Cybersecurity/nyuwayskillscanner
> “It’s available on PyPI (pip install nyuwayskillscanner) and open-sourced on GitHub.”

[15] https://stryker-mutator.io/docs
> “Mutation testing introduces changes to your code, then runs your unit tests against the changed code.”

[16] https://github.com/boxed/mutmut
> “mutmut - python mutation tester.”

[17] https://marucheck.dev/faq
> “MaruCheck is an open-source verification tool that independently checks whether AI-generated code still satisfies approved product behavior.”

[18] https://gipyeong-lee.github.io/2026/11/06/Show-HN-Stroq-a-local-audit-of-what-your-coding-agent-did-and-why.zh-cn
> “它会在指令触及你的电脑系统之前将其拦截”

[19] http://quidproquo.cc/posts/daily/2026-08-28-tool-vercel-run-sdk
> “Run SDK 是 Vercel 開源的 QuickJS 沙盒,讓 agent 生成的 JS/TS 只能呼叫你開放的 host function.”

[20] https://pipelab.org/pipelock?ref=fazier
> “Pipelock mediates HTTP, WebSocket, MCP, and Agent-to-Agent (A2A) traffic across its supported proxy modes.”

[21] https://www.star-history.com/blog/deepseek-harness-beats-openclaw-fastest-200k-stars
> “As of writing (Sep 2, 2026), there are only eight software projects on GitHub with 200K+ stars.”

[22] https://github.com/torvalds/linux
> “Linux kernel source tree”
