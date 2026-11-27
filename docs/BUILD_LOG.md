# qnx-doctor — build log

## 2026-11-27 — v1.0.0 (initial build)

**Builder:** joni (subagent session, parent: main agent).
**Hackathon:** QNX Global Hackathon, Devpost. Category: Developer Tooling
& Host Tools (+ bonuses: Best Use of QNX-specific Technologies,
Best Codelab/Tutorial). Deadline: 16 Dec 2026 02:00 WIB.

### What was built

`qnx-doctor` — a host-side auditor for QNX 8.0 projects (Python 3.9+,
zero dependencies):

- `qnx_doctor/qnx_api.py` — knowledge base (~80 QNX functions in 12
  categories, ~25 Linux-only functions with QNX alternatives, review
  calls, privileged-call ability map, buildfile attributes, system
  binaries). Grounded in the QNX 8.0 public docs + public sample repos
  (read-only reference, never executed).
- `qnx_doctor/scanner.py` — line-preserving comment/string stripper,
  call finder, MsgReceive-reply analysis, sigevent + ability checks.
- `qnx_doctor/buildfile.py` — mkifs validator (BLD001–BLD011).
- `qnx_doctor/project.py` — Makefile/CMake/Momentics detection,
  QNX markers, target CPUs.
- `qnx_doctor/engine.py` — check orchestration, exit codes 0/1/2/3.
- `qnx_doctor/report.py` — text / JSON / single-file HTML reporters.
- `qnx_doctor/init.py` — `init` scaffold: real resource manager
  (`/dev/hello`) + client, recursive Makefile, QEMU buildfile.
- `qnx_doctor/cli.py`, `__main__.py`, `__init__.py`.
- `tests/` — 52 unit tests + 4 fixtures (good-qnx, bad-qnx, cmake-qnx,
  plain-c), all written from scratch (no corpus files copied).
- `examples/hello-qnx/` — output of `qnx-doctor init` (audits clean).
- Docs: README.md, METHODOLOGY.md (honest limitations), docs/RULES.md
  (22 rules, generated from rules.py), docs/CODELAB.md (30-min porting
  tutorial), SUBMISSION.md (Devpost-ready text).

### Verification (all by the builder, 27 Nov 2026)

- `python3 -m unittest discover -s tests` → **52/52 OK**.
- `check tests/fixtures/good-qnx` → OK (0 errors, 0 warnings, 0 info);
  inventory: ChannelCreate, name_attach, MsgReceive, MsgReply, MsgSend,
  name_open, procmgr_ability.
- `check tests/fixtures/bad-qnx` → FAIL (5 errors, 12 warnings, 1 info);
  every planted defect found (epoll, inotify, fork, unreplied
  MsgReceive, unregistered sigevent, InterruptAttach without ability,
  no .bootstrap, backslash, double attribute group, unbalanced brace,
  unknown attribute, missing file).
- `check tests/fixtures/cmake-qnx` → WARN (unregistered sigevent;
  slog2 + TimerCreate inventoried).
- `check tests/fixtures/plain-c` → FAIL (PRJ001).
- `init` scaffold → audits clean; `check .` on the repo flags only the
  deliberately broken fixtures.
- C syntax: all 6 scaffold/fixture C files pass `gcc -fsyntax-only
  -Wall` against minimal stub headers (`/tmp/qnx-stubs/`, not shipped).
  The read-handler idiom was cross-checked against `read_gpio()` in
  the public rpi-gpio resource manager sample (read-only).
- False positives fixed during dogfooding: backslash inside a `#`
  comment; `perms=+r,+x` is one value; `[type=link]` is a path mapping;
  a binary built from `server.c` counts as present.
- Git: commit `797265b`, 42 files, clean tree. No remote yet (Nika
  creates the GitHub repo).

### What was NOT done (honest)

- No SDP 8.0 download / `qcc` compile / QEMU boot — needs a myQNX
  account (Nika's hands). See METHODOLOGY.md.
- No Devpost / GitHub / YouTube steps — all Nika's hands.
- Demo video: in progress (separate coordinator; docs/demo-video-promo.mp4).

### Decisions

- Developer Tooling angle (per PREP) over a QNX app: a host tool runs
  anywhere, needs no target hardware, and matches the hackathon's
  explicit "host-based tool" eligibility line.
- Python stdlib only: judges can run it with no install friction.
- Static audit only, stated in every report: no false claims about
  compiling or booting.
