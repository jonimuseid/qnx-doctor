# VIDEO_BUILD_LOG.md — qnx-doctor demo video (first version)

- Output: `docs/demo-video-promo.mp4` — **142.80 s (2:22.8), 1920×1080,
  H.264 High, 30 fps, yuv420p, CRF 18, AAC 128k mono, 5,572,312 bytes**
  (md5 `78faba97a15d7fa167cd409194631197`).
- Built 2026-11-27. No prior video existed; nothing was overwritten.
- Method: promo-video-production skill, followed exactly (structure,
  TTS, slides via Playwright, ffmpeg assembly, `.ass` captions with
  PlayResY=1080 burned with the `ass=` filter — never `subtitles`).

## Source verification (before building)

- Read `README.md` + `METHODOLOGY.md`. No claims invented; every number
  in the narration/slides comes from them (22 rules, exit codes 0/1/2/3,
  zero dependencies / pure Python, QNX 8.0 docs links).
- Demo counts verified live before recording and asserted in the capture
  script (build stops if they differ — they did not):
  - `python3 -m qnx_doctor check tests/fixtures/bad-qnx` →
    **FAIL, 5 errors, 12 warnings, 1 info** (epoll + inotify API001,
    unreplied MsgReceive API003, no .bootstrap BLD002, …)
  - `python3 -m qnx_doctor check tests/fixtures/good-qnx` →
    **OK, 0 errors, 0 warnings, 0 info**
  - `python3 -m qnx_doctor init /tmp/demo-hello-qnx --name demo-hello-qnx
    && python3 -m qnx_doctor check /tmp/demo-hello-qnx` → **OK**
- Test suite after the build: `python3 -m unittest discover -s tests` →
  **Ran 52 tests, OK**.

## Narration (English, Helio avocado_v2:MAI_03, speed 85)

- 10 mp3 files in `docs/promo/` (one per segment; S4 split into a/b/c so
  each spoken part sits on its demo phase — same words/voice/speed).
  Measured durations in `docs/NARASI-VIDEO.md` (total 96.44 s).
- At speed 100 the narration was only 79.66 s — too fast for a 2–3 min
  promo — so all segments were re-rendered at speed 85 and the demo holds
  supply the remaining time. No words were changed.
- Volume: one track, `loudnorm=I=-16:TP=-1.5:LRA=11`, AAC 128k.

## Slides (7 cards, 1920×1080)

- `docs/promo/slides.html` → Playwright (chromium, viewport 1920×1080)
  → `slide-s1.png` … `slide-s7.png`. Deep navy #0A1628, cyan #35C4DC,
  titles ≥64 px. Every screenshot was read and verified (no cut text,
  contrast OK).
- **Fix found in verification:** on the first assembly the CTA caption
  overlapped the slide footer ("QNX Global Hackathon · Developer Tooling
  · MIT") at ~135 s. Fixed by moving the footer from `bottom: 84px` to
  `bottom: 200px` in `slides.html`, re-shooting, and rebuilding. Re-verified
  clean at 135 s and 141 s.

## Demo — how the terminal footage was made (honest method)

- xterm is **not** installed and apt cannot install it on this VM, so no
  screen recording was possible. Instead the three real commands were run
  in a **real tmux pane** (real pty, real shell, real tool output,
  177×49 — sized from the PIL font metrics: DejaVu Sans Mono 18 px,
  char 10.84 px, line 22 px), typed char-by-char, while
  `tmux capture-pane -p` was polled. Script: `docs/promo/capture_demo.py`.
- Each captured screen was rendered to a 1920×1080 PIL frame
  (`docs/promo/render_frames.py`, `frames/frame-*.png`). The frames are a
  pixel-faithful rendering of real output — the raw transcripts
  (`docs/promo/tmux-bad.txt`, `tmux-good.txt`, `tmux-init.txt`,
  `demo-snapshots.json`, 83 snapshots) let anyone verify the frames match
  real output byte-for-byte. **No output text was typed or faked by hand.**
- Colour is a rendering choice only: the tool emits no ANSI colours under
  a pty (verified with `script -qec … | cat -v`), so severity lines are
  tinted by content ([ERROR] red, [WARN] amber, [INFO] cyan, result OK /
  "No findings" green) to match normal terminal convention.
- A `clear` was typed between the three commands so each phase starts on
  a clean screen (visible as a hard cut in the video).
- Zooms (ffmpeg, from the real bad frame): `crop=1280:720:0:246` (epoll /
  API001 lines, capture rows 27–28) and `crop=1280:720:0:334` (MsgReceive /
  API003 line, rows 31–32), scaled back to 1920×1080, 7 s each, hard cuts.
  1.5× magnification, sharp, no blur. Long lines are cut at the right edge
  inside the zoom (expected from a 1280 crop); the full frame before and
  after each zoom shows the complete lines.

## Assembly

- Script: `docs/promo/assemble.py` (re-runnable). Intro slides xfaded
  0.5 s; demo hard-cut in/out (71.3 s measured vs 71.1 planned — 0.2 s
  frame rounding); outro slides xfaded 0.5 s. One codec throughout
  (libx264, 30 fps, yuv420p, CRF 18).
- Captions: `docs/promo/captions.ass` — 35 cues, PlayResX 1920 /
  PlayResY 1080, DejaVu Sans 34 px bold, 2 px black outline, MarginV 60,
  max 2 lines, max 42 chars/line, every cue ≥1 s. Cue times come from the
  whisper word timestamps of the rendered TTS. Burned with `ass=`.
- Audio events (absolute): S1 0.4, S2 6.4, S3 26.9, S4a 48.5, S4b 80.9,
  S4c 97.0, S5a 113.6, S5b 119.1, S5c 123.6, S6 129.6.

## Verification (all done, all passed)

- `ffprobe`: 1920×1080, H.264 High, 30/1 fps, yuv420p, AAC LC 96 kHz
  mono 128k, duration 142.800000, 4284 frames, 5,572,312 bytes.
- **16 frames read** across the video (2, 7, 27, 45, 50, 58, 65, 72, 82,
  100, 108, 115, 120, 125, 135, 141 s — in `docs/promo/verify/f-*.png`):
  text readable, not blurry/cut; captions in sync with speech; zooms
  sharp; the one defect found (CTA caption/footer overlap) was fixed and
  re-verified.
- **Full narration listened via transcription:** the final video's audio
  track was transcribed with faster-whisper (whisper-small,
  `docs/promo/verify/final-words.json`, 219 words). All 35 script phrases
  present in order; last word ends 140.68 s of 142.80 s — no sentence cut
  off, volume consistent (single loudnormed track; volumedetect on the
  final file: mean −19.0 dB, max −1.1 dB — mean sits below −16 LUFS
  because of the deliberate silences between chunks).
- Repo tests still pass: **52/52 OK**.
- Known quirks (accepted, not defects): whisper hears TTS "ionotify" as
  "inotify" and "Epoll" as "Epaul" — the spoken word is as scripted and
  the caption spells "ionotify" correctly; long terminal lines wrap
  mid-word in the real tmux pane (faithful to a real 177-column terminal)
  and are cut at the right edge inside the 1.5× zooms only; good/init
  frames have empty space below the short output (natural terminal look).

## Files

- `docs/demo-video-promo.mp4` — final video.
- `docs/NARASI-VIDEO.md` — narration script + measured timestamps.
- `docs/promo/` — slides.html, slide-*.png, seg-*.mp3, narration.m4a,
  captions.ass, capture_demo.py, render_frames.py, assemble.py,
  demo-snapshots.json, tmux-{bad,good,init}.txt, frame-{bad,good,init}-full.png,
  zoom-{epoll,msg}.png, narration-words.json, intro/outro/demo/video-nocap
  intermediates, verify/ (16 check frames, final-audio.wav,
  final-words.json), venv-transcribe/ (faster-whisper venv used only for
  the transcription check).
