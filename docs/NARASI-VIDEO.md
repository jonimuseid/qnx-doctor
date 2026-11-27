# NARASI-VIDEO.md — qnx-doctor demo video narration

Narration is in **English** (QNX hackathon rules: all materials in English).
Voice: Helio `avocado_v2:MAI_03`, `/opt/hatch/bin/tts`, `--language en`,
`--speed 85` (one consistent voice, one file per segment; the S4 demo
segment is split into three files so its three spoken parts can sit on the
matching demo phase — same words, same voice, same speed).
All durations below are **measured with ffprobe**, not planned.
Total narration: 96.44 s. Total video: 142.80 s (the demo runs longer than
its narration so the terminal can be read; silences between chunks are
deliberate breathing room).

## Segment table

| # | Segment | Audio file | Measured | Video start | Audio start | Video span |
|---|---------|-----------|----------|-------------|-------------|------------|
| S1 | Hook (slide s1) | seg-01-hook.mp3 | 4.37 s | 0.00 | 0.40 | 0.0–6.0 |
| S2 | Problem (slide s2) | seg-02-problem.mp3 | 19.90 s | 5.50 | 6.40 | 5.5–26.5 |
| S3 | Solution (slide s3) | seg-03-solution.mp3 | 14.45 s | 26.00 | 26.90 | 26.0–42.0 |
| S4a | Demo — bad project | seg-04a-bad.mp3 | 23.52 s | 42.00 | 48.50 | demo 42.0–113.1 |
| S4b | Demo — fixed project | seg-04b-good.mp3 | 5.16 s | 42.00 | 80.90 | demo |
| S4c | Demo — fresh scaffold | seg-04c-init.mp3 | 5.02 s | 42.00 | 97.00 | demo |
| S5a | Feature 1 — 22 rules (slide s4) | seg-05a-rules.mp3 | 4.27 s | 113.10 | 113.60 | 113.1–119.1 |
| S5b | Feature 2 — zero deps (slide s5) | seg-05b-nodeps.mp3 | 3.24 s | 118.60 | 119.10 | 118.6–123.6 |
| S5c | Feature 3 — CI-ready (slide s6) | seg-05c-ci.mp3 | 4.75 s | 123.10 | 123.60 | 123.1–129.6 |
| S6 | CTA (slide s7) | seg-06-cta.mp3 | 11.76 s | 129.10 | 129.60 | 129.1–142.8 |

Slide-to-slide transitions are 0.5 s xfades (slide boundaries above are
fade starts); demo in/out are hard cuts. Demo internal timeline
(relative to demo start 42.0): bad typing 0–5.1, bad full 5.7–14.7,
zoom epoll 14.7–21.7, zoom MsgReceive 21.7–28.7, bad full return
28.7–32.7, good typing 32.7–37.8, good full 38.4–48.4, init typing
48.4–60.4, init full 61.0–71.1. (Demo measured 71.3 s vs 71.1 planned;
+0.2 s frame rounding, no re-sync needed.)

## Script (exact words)

### S1 — Hook
> Your code compiles on Linux. Then QNX says no.

### S2 — Problem
> Porting to QNX usually fails late. A call that works on Linux does not
> exist on the target. A server that never replies leaves its client
> waiting forever. And the image builder silently ignores a typo, so the
> board never boots. You find out after hours of work — not before.

### S3 — Solution
> qnx-doctor checks your project on your laptop, before you ever touch a
> target. One command. It finds the Linux-only calls, the missing replies,
> the broken build files — and tells you the QNX way to fix each one.

### S4a — Demo, bad project
> Here is a real project with real bugs. qnx-doctor finds five errors and
> twelve warnings. Epoll and inotify do not exist on QNX — use ionotify
> instead. This server receives a message and never replies — its client
> would wait forever. The build file has no bootstrap section, and the
> image would never boot.

### S4b — Demo, fixed project
> Now the same project, fixed. Zero errors, zero warnings.

### S4c — Demo, fresh scaffold
> And a fresh project, scaffolded in one command, audits clean too.

### S5a — Feature 1
> Twenty-two rules, each linked to the QNX documentation.

### S5b — Feature 2
> No dependencies — pure Python.

### S5c — Feature 3
> And exit codes built for CI, so a bad port never merges.

### S6 — CTA
> qnx-doctor. Catch QNX porting bugs on your laptop, before you ever touch
> a target. Built for the QNX Global Hackathon. Free and open source.

## Verification of the narration

- Every segment was transcribed with faster-whisper (whisper-small,
  `docs/promo/narration-words.json` — word timestamps) and the **final
  video's own audio track** was transcribed the same way
  (`docs/promo/verify/final-words.json`, 219 words). All 35 script phrases
  are present in order; the last word ("source.") ends at 140.68 s of the
  142.80 s video — nothing is cut off.
- Quirk (honest note): whisper hears the TTS pronounce "ionotify" as
  "inotify" and "Epoll" as "Epaul". The spoken word is "ionotify" as
  scripted; the on-screen caption spells it correctly ("use ionotify
  instead.").
- Volume: single narration track, loudnorm I=-16 / TP=-1.5 / LRA=11,
  AAC 128k, mono.
