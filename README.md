# qnx-doctor

**A host-side auditor for QNX 8.0 projects.** Point it at a C/C++ project and it tells you, before you ever touch a QNX target, whether the project will build and run on QNX 8.0 — and what to fix if it won't.

```sh
$ qnx-doctor check ./my-qnx-app
qnx-doctor: ./my-qnx-app
build: make  platforms: aarch64le  files scanned: 12
result: FAIL  (2 errors, 5 warnings, 1 info)

Findings:
  [ERROR] BLD002 good.bld:1 — No .bootstrap section in buildfile ...
  [WARN]  API001 src/sensor.c:14 — Linux-only API used: epoll_create1() — use ionotify() ...
  [WARN]  API003 src/server.c:34 — MsgReceive without MsgReply ...
```

## What it checks

| Area | Rules | What it catches |
|------|-------|-----------------|
| Project structure | PRJ001–PRJ005 | No QNX build markers, plain `gcc` instead of `qcc`, no target CPU, missing `.pinfo`/`.use`, no mkifs buildfile |
| QNX API inventory | — | Every QNX call found, grouped by category (IPC, resource manager, procmgr, slog2, timing, interrupt, memory, PPS, Screen, hardware I/O) with file:line |
| Linux-only APIs | API001 | `epoll_*`, `inotify_*`, `signalfd`, `timerfd_*`, `eventfd`, `memfd_create`, `clone`, `getcontext`/`setcontext`, `splice`, `fanotify`, `perf_event_open`, `io_setup`, `kexec_load`, `pivot_root` — each with its QNX alternative |
| Review-worthy calls | API002 | `fork`, `vfork`, `system`, `popen` — legal on QNX, bad in real-time code |
| Message-passing bugs | API003 | `MsgReceive` with no `MsgReply` in the same function (client stays REPLY-blocked forever) |
| Secure events | API004 | `SIGEV_*` events never registered with `MsgRegisterEvent` (required since QNX 7.1) |
| Privileged calls | API005 | `ThreadCtl`, `mmap_device_io`, `InterruptAttach`, `SchedSet`, `name_attach`, `ClockAdjust` … without a matching `procmgr_ability()` |
| mkifs buildfiles | BLD001–BLD011 | Unbalanced braces, missing `.bootstrap`/`procnto`/`startup-*`, backslash continuations, `#` without a preceding space, unknown attributes, two attribute groups on one line, bad `[type=link]`, files that don't exist |

## Install

Python 3.9+ only. No dependencies.

```sh
pip install qnx-doctor
# or, from this repo:
pip install .
qnx-doctor --help
```

## Usage

```sh
qnx-doctor check [PATH] [--format text|json|html] [--output FILE]
                 [--severity error|warning|info] [--no-color]
qnx-doctor init [DIR] [--name NAME]   # scaffold a minimal QNX 8.0 project
qnx-doctor rules                      # list the rule catalog
qnx-doctor version
```

Exit codes: **0** clean, **1** warnings, **2** errors, **3** usage error — so it drops straight into CI:

```yaml
- run: qnx-doctor check . --format json --output report.json
```

Reports: terminal text (default), `--format json` for CI, `--format html` for a single-file report you can attach to a pull request.

## `qnx-doctor init`

Scaffolds a minimal, real QNX 8.0 project: a resource manager (`/dev/hello`) + client, recursive Makefile (`qcc -Vgcc_nto$(PLATFORM)`), and an mkifs buildfile for a QEMU x86_64 image. The scaffold audits clean:

```sh
qnx-doctor init hello-qnx
qnx-doctor check hello-qnx   # OK — 0 errors, 0 warnings
```

## What it is NOT

A static host-side audit — it does **not** run `mkifs` or `qcc`, and it does **not** cross-compile or boot QNX. Those need the QNX SDP 8.0 (free for non-commercial use via [QNX Everywhere](https://qnx.software)). The tool says so in every report. See [METHODOLOGY.md](METHODOLOGY.md) for exactly what was and wasn't verified.

## Why this exists

Porting Linux C code to QNX usually fails late: the code compiles on the host, then `epoll_create1` doesn't exist on the target, a server never replies to a client, or `mkifs` silently ignores a typo'd attribute and the image won't boot. qnx-doctor moves those failures to the host, before the SDP is even installed — with the QNX alternative for every problem it finds.

## License

MIT — see [LICENSE](LICENSE).
