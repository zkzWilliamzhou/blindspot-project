# SECURITY.md

## Trust model

blindspot is a differential behavior-probing tool, not a secure execution environment. It intentionally imports and executes untrusted Python code from the supplied `base/` and `head/` revisions.

A short-lived child process started with `python -I -S -B` is **NOT a security boundary**.

The `-I`, `-S`, `-B`, `-E` and `-s` options reduce environmental contamination, prevent some automatic site-path and startup customization, and suppress `.pyc` writes. They do **not** prevent target code from reading files, writing files, opening sockets through lower-level interfaces, spawning processes with `os.fork` or `os.execv`, sending signals, loading native libraries, or using any privilege available to the child process.

Pure Python controls in this project, including `sys.path` manipulation, environment scrubbing, `os.setrlimit`, the socket guard, and timeouts, are defense in depth. They are not enforcement. They may be unavailable, platform-dependent, or bypassable depending on the interpreter, OS, container runtime, kernel configuration and active capabilities.

## What the child runner does

Each probe executes in a child interpreter with:

- `python -I -S -B`, `stdin` closed, `cwd` set to a private temp directory
- an explicit environment allow-list (`PATH`, `PYTHONHASHSEED=0`, `TZ=UTC`, `LC_ALL=C`, `LANG=C`, `HOME`), everything else dropped
- `socket.socket`, `socket.create_connection`, `socket.getaddrinfo`, `subprocess.Popen`, `subprocess.run` and `os.system` replaced with raising stubs
- `RLIMIT_CPU`, `RLIMIT_AS`, `RLIMIT_FSIZE`, `RLIMIT_NOFILE`, `RLIMIT_NPROC` and `RLIMIT_CORE` caps
- a per-probe `SIGALRM` timer and a parent wall-clock timeout with `os.killpg` process-group termination and a bounded second wait
- an outcome-file read cap of 2 MB

The parent never imports target code, never calls `eval`, `exec`, `compile`, `pickle`, `marshal` or `yaml.load` on user input, and never opens a network connection. Discovery uses `ast.parse` on file bytes.

## What you must provide

Run every probe inside an OS-level sandbox or container when the target code is untrusted. Use `--sandbox-cmd` to wrap each child command. The deployment needs:

- no ambient capabilities, non-root user where practical
- read-only revision and system mounts, exclusive ephemeral output storage
- private PID, mount, IPC, UTS and network namespaces
- default-deny egress
- cgroup-enforced CPU, memory and I/O limits
- deny-by-default seccomp or equivalent syscall policy
- parent supervision with group-targeted termination

A Linux namespace alone is not a complete security boundary. A container without capabilities, seccomp, mount restrictions and resource limits is not a sufficient sandbox. If the host kernel, container runtime or privileged helper is compromised, blindspot cannot guarantee containment.

Example with a Bubblewrap-style wrapper (illustrative, adjust to your host):

```bash
python -m blindspot run --base ./before --head ./after \
  --module mypkg.calc --out ./out \
  --sandbox-cmd "bwrap --unshare-net --ro-bind / / --tmpfs /tmp --die-with-parent"
```

The wrapper must accept the child command as trailing arguments. blindspot inserts its own interpreter invocation after the wrapper. A wrapper that refuses to execute anything blocks the children entirely, which is the documented way to test the adapter.

## Report integrity

`report.json` carries `integrity.digest`, a sha256 over canonical report bytes with the `integrity` field removed. `blindspot verify` recomputes it, requires canonical on-disk serialization, checks schema and tool versions, and optionally re-hashes both revision trees against `input_manifest`.

The integrity digest is **NOT a cryptographic signature**. It detects accidental byte changes when the original bytes are available. It cannot prove who produced a report, that the runner or build environment was trustworthy, that no probe was skipped, that an old report is current, or that two reports from different tools are compatible. Authenticity requires a separate signing key, signing ceremony, trust policy and revocation path. Those are out of scope for v0.1.

## Limits of the analysis

- Unsupported languages, dynamic execution, reflection, runtime fetches, native code and binary payloads are outside the probe model.
- Unannotated or unsupported interfaces become `coverage` entries, not guesses.
- Coverage is a static name-reference heuristic, not runtime coverage.
- Custom objects are `opaque` and marked `INCOMPARABLE`.
- A `PASS` result means no enabled check matched under the recorded scanner, configuration and coverage. It never means every possible change was found.
- The tool is suitable for change review and CI gating with human review. It is not a sandbox, a malware detector, a vulnerability scanner or an authorization system.

## Reporting a vulnerability

Open a private report with the maintainers. Include a minimal reproduction (`base/`, `head/`, `--module`, `--out`), the exact command, and the observed behavior. Do not include credentials or private source. We aim to acknowledge within 72 hours. Do not file public issues for unpatched containment escapes.
