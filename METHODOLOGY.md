# Methodology

How qnx-doctor was built, what it is based on, and — honestly — what was
**not** verified.

## Sources (primary, public)

Every rule in the catalog is grounded in one of these:

1. **QNX 8.0 public documentation** — https://www.qnx.com/developers/docs/8.0
   (library reference, `mkifs` / `qcc` / `usemsg` utilities, System
   Architecture guide). The docs are public; no SDP license was needed
   to read them.
2. **QNX public sample repositories** (read-only reference, never built
   or executed): `gitlab.com/qnx/projects` (simple-terminal,
   rpi-gpio, hardware-component-samples) and `github.com/qnx-ports`.
   They supplied the real-world patterns for the recursive Makefile
   style, the resource-manager skeleton, and the `qnx/build/` layout.
3. **QNX Global Hackathon official rules** — https://qnx.devpost.com/rules
   (eligibility, categories, submission requirements).

The full rule catalog with its per-rule source link is in
[`docs/RULES.md`](docs/RULES.md); the same links are printed by
`qnx-doctor rules`.

## What the tool does

Static analysis only, standard library only:

* **Scanner** — a line-preserving comment/string stripper, then a
  regex-based call finder. Calls inside comments or string literals
  are never reported.
* **Project detection** — Makefile/CMake/Momentics presence, QNX
  environment variables (`QNX_HOST`, `QNX_TARGET`), `qcc` usage,
  target CPUs, `.pinfo`/`.use`, `qnx/build/`, shiplists.
* **Buildfile validator** — the mkifs grammar from the QNX 8.0
  utilities documentation (one attribute group per line, no backslash
  continuations, `#` needs a preceding space, `.bootstrap` must
  contain `startup-*` + `procnto`, brace balance, known attributes).
* **Check engine** — combines the above into findings with stable
  rule IDs and exit codes (0 clean / 1 warnings / 2 errors / 3 usage).

## What was verified (evidence)

* **52 unit tests, all passing** (`python3 -m unittest discover -s tests`):
  scanner edge cases (comments/strings/multiline), every buildfile
  rule, project detection on 4 fixtures, CLI exit codes and JSON/HTML
  output, and the `init` scaffold auditing clean.
* **C syntax check of all scaffold/fixture sources** (27 Nov 2026):
  all 6 C files (`examples/hello-qnx/src/*.c`, `tests/fixtures/*/src/*.c`)
  pass `gcc -fsyntax-only -Wall` against minimal stub headers written
  for the check (in `/tmp/qnx-stubs/`, not shipped). The stubs declare
  the documented QNX signatures; this verifies syntax and type usage
  only — it is NOT a QNX compile, and the read-handler idiom was
  cross-checked line-by-line against the real `read_gpio()` in the
  public rpi-gpio resource manager sample.
  * `qnx-doctor check tests/fixtures/good-qnx` → **OK, 0/0/0**,
    inventory lists ChannelCreate / name_attach / MsgReceive / MsgReply /
    MsgSend / name_open / procmgr_ability.
  * `qnx-doctor check tests/fixtures/bad-qnx` → **FAIL, 5 errors /
    12 warnings / 1 info** — every deliberately planted defect found
    (epoll + inotify, fork, unreplied MsgReceive, unregistered
    sigevent, InterruptAttach without ability, no .bootstrap,
    backslash, double attribute group, unbalanced brace, unknown
    attribute, missing file).
  * `qnx-doctor check tests/fixtures/cmake-qnx` → **WARN** (unregistered
    sigevent; slog2 + TimerCreate inventoried).
  * `qnx-doctor check tests/fixtures/plain-c` → **FAIL** (PRJ001: no
    QNX markers).
  * `qnx-doctor init examples/hello-qnx` → scaffold audits **clean**;
    `qnx-doctor check .` on this repo correctly flags only the
    deliberately broken fixtures.
* **False-positive fixes made during dogfooding** (documented here so
  reviewers can see the reasoning): a backslash inside a `#` comment
  is not a continuation; `perms=+r,+x` is one attribute value, not
  two; `[type=link]` entries are path mappings, not project files;
  a binary built from `server.c` counts as present.

## What was NOT verified (honest limitations)

* **The QNX C code was not compiled.** Cross-compiling needs the QNX
  SDP 8.0, which requires a myQNX account (QNX Everywhere, free for
  non-commercial use). The scaffold and fixtures follow documented
  patterns and the public sample code, but no `qcc` run has happened.
* **No QEMU boot.** The buildfile follows the documented mkifs
  grammar and the validator checks it, but no `.ifs` image was built
  or booted. The VM used for development has no KVM and only ~1.4 GiB
  free RAM, so QEMU emulation would have been ~10–20× slower even
  with the SDP.
* **No SDP download.** The SDP installer was not downloaded or
  installed (account signup is a human step; see SUBMISSION.md).
* **Rule coverage is a curated subset.** The API catalog covers the
  most commonly ported calls (~80 QNX functions, ~25 Linux-only
  functions). It is not the whole QNX library reference, and the
  portability list is the Linux APIs most often seen in ported code,
  not an exhaustive diff of the two libc surfaces.
* **Static heuristics have edges.** `MsgReceive`-without-`MsgReply`
  is checked per function; a reply in a helper function called from
  the receiver is not recognized (false positive possible).
  `dispatch_handler` loops are excluded. `procmgr_ability` is
  searched file-wide, so an ability granted in a different file than
  the call is not recognized.

## Reproducing the verification

```sh
python3 -m unittest discover -s tests -v   # 52 tests
python3 -m qnx_doctor check tests/fixtures/good-qnx   # expect OK
python3 -m qnx_doctor check tests/fixtures/bad-qnx    # expect FAIL
python3 -m qnx_doctor init /tmp/hello-qnx && python3 -m qnx_doctor check /tmp/hello-qnx
```
