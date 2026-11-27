# QNX Global Hackathon — submission notes (qnx-doctor)

> Devpost-ready text. Video link is added after the YouTube upload
> (Nika's hands). Repository URL is added after the GitHub repo is
> created (Nika's hands).

## Project title

**qnx-doctor — a host-side auditor for QNX 8.0 projects**

## Tagline

Catch QNX porting bugs on your laptop, before you ever touch a target.

## Category

**Developer Tooling & Host Tools** (primary). Also entered for the
**Best Use of QNX-specific Technologies** bonus (the rule catalog is
built entirely on QNX 8.0 APIs, the mkifs grammar, and the QNX
resource-manager / message-passing model) and the **Best Codelab /
Tutorial** bonus (`docs/CODELAB.md` — a 30-minute, host-only
port-a-Linux-project tutorial).

## Description (Devpost)

Porting Linux C code to QNX usually fails late: the code compiles on
the host, then `epoll_create1` doesn't exist on the target, a server
never replies to a client, or `mkifs` silently ignores a typo'd
attribute and the image won't boot.

qnx-doctor moves those failures to the host, before the SDP is even
installed. Point it at a project and it audits:

* **Project structure** — QNX build markers, `qcc` vs plain `gcc`,
  target CPU, `.pinfo`/`.use` usage metadata, mkifs buildfiles.
* **QNX API inventory** — every QNX call found, grouped by category
  (IPC, resource manager, procmgr, slog2, timing, interrupt, memory,
  PPS, Screen, hardware I/O), with file:line.
* **Linux-only APIs** — 25 functions that don't exist on QNX, each
  with its QNX alternative (`epoll_*` → `ionotify()`, `inotify_*` →
  `ionotify()`, `timerfd_*` → `TimerCreate()`, …).
* **Message-passing bugs** — `MsgReceive` with no `MsgReply` (the
  client stays REPLY-blocked forever), unregistered `SIGEV_*` events
  (required since QNX 7.1), privileged calls without a matching
  `procmgr_ability()`.
* **mkifs buildfiles** — unbalanced braces, missing `.bootstrap` /
  `procnto` / `startup-*`, backslash continuations, `#` without a
  preceding space, unknown attributes, files that don't exist.

Plus `qnx-doctor init`, which scaffolds a minimal, real QNX 8.0
project — a resource manager (`/dev/hello`) + client, recursive
Makefile, QEMU buildfile — that audits clean.

Pure Python 3.9+, zero dependencies, exit codes for CI (0 clean /
1 warnings / 2 errors / 3 usage), text / JSON / single-file HTML
reports. 52 unit tests, all passing; dogfooded on four fixtures
(good, broken, CMake, plain Linux) with the expected result for each.

**Honest limitation, stated in the repo:** qnx-doctor is a static
host-side audit. It does not run `mkifs` or `qcc` and does not
cross-compile or boot QNX — those need the QNX SDP 8.0 (free via
QNX Everywhere). The scaffold and fixtures follow documented QNX
patterns, but no `qcc` run has happened yet. See METHODOLOGY.md.

## Built with

Python (standard library only). QNX 8.0 documentation, QNX public
sample repositories (read-only reference), QNX Global Hackathon rules.

## Try it out

```sh
pip install qnx-doctor
qnx-doctor check tests/fixtures/bad-qnx   # FAIL — every planted defect found
qnx-doctor check tests/fixtures/good-qnx  # OK
qnx-doctor init hello-qnx && qnx-doctor check hello-qnx  # OK
```

## Links

* Repository: (GitHub URL — to be added)
* Demo video: (YouTube URL — to be added, < 3 min)
* Rule catalog: `docs/RULES.md`
* Codelab: `docs/CODELAB.md`
* Methodology & honest limitations: `METHODOLOGY.md`
* License: MIT

## Checklist before submit (deadline 16 Dec 2026 02:00 WIB)

- [x] Code + tests (52/52) + docs in repo
- [x] Demo video scripted + recorded + verified — `docs/demo-video-promo.mp4`
      (142.8 s, 1920×1080 H.264 30fps + AAC, English narration, real
      terminal demo; script in `docs/NARASI-VIDEO.md`, build log in
      `docs/VIDEO_BUILD_LOG.md`)
- [ ] GitHub repo created (Nika) → push → repo public + MIT license visible
- [ ] Video uploaded to YouTube (public, Nika) — then paste the URL here
- [ ] Devpost registration + submission form (Nika) — category:
      Developer Tooling & Host Tools; bonuses: Best Use of QNX-specific
      Technologies + Best Codelab/Tutorial
- [ ] (Optional, strengthens the entry) myQNX account + SDP 8.0
      download → actually compile the scaffold with `qcc` and boot the
      `.ifs` in QEMU → update METHODOLOGY.md with the result
