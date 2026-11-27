#!/usr/bin/env python3
"""Assemble the qnx-doctor demo video.

Timeline (seconds, video time). Slide durations follow the MEASURED
narration durations (see NARASI-VIDEO.md) plus a short tail hold; the
demo runs longer than its narration so the terminal can be read.
  intro:  s1 6.0 --fade--> s2 21.0 --fade--> s3 16.0          = 42.0
  demo:   bad typing/running/full, zoom epoll, zoom msg,
          bad full, good typing/running/full,
          init typing/running/full (hard cuts)               = 71.1
  outro:  s4 6.0 --fade--> s5 5.0 --fade--> s6 6.5 --fade--> s7 13.5 = 29.5
  total = 142.6s
Audio events (absolute starts): S1 0.4, S2 6.4, S3 26.9, S4a 48.5,
S4b 80.9, S4c 97.0, S5a 113.6, S5b 119.1, S5c 123.6, S6 129.6.
Captions are built from the whisper word timestamps in
narration-words.json (verified transcription of the rendered TTS).
"""
import json, os, subprocess, sys

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(BASE)
OUT = os.path.join(REPO, "demo-video-promo.mp4")
FPS = 30
W, H = 1920, 1080

def run(cmd, **kw):
    print("+", " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print(r.stdout[-3000:]); print(r.stderr[-3000:])
        raise SystemExit(f"FAILED: {cmd[0]} rc={r.returncode}")
    return r

def ffprobe_dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

# ---------- snapshot index ranges ----------
with open(os.path.join(BASE, "demo-snapshots.json")) as f:
    snaps = json.load(f)["snaps"]
by_label = {}
for i, s in enumerate(snaps):
    by_label.setdefault(s["label"], []).append(i)
for lab, idxs in by_label.items():
    print(lab, "snaps", idxs[0], "..", idxs[-1], "count", len(idxs))

def frame(i):
    return os.path.join(BASE, "frames", f"frame-{i:04d}.png")

def still_mp4(png, dur, out, extra_vf=None):
    vf = f"scale={W}:{H},format=yuv420p"
    if extra_vf:
        vf = extra_vf + "," + vf
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-i", png,
         "-vf", vf, "-t", str(dur), "-r", str(FPS),
         "-c:v", "libx264", "-crf", "18", "-preset", "medium",
         "-movflags", "+faststart", out])

# ---------- zoom stills (ffmpeg crop from the real bad frame) ----------
BAD_FULL = os.path.join(BASE, "frame-bad-full.png")
# epoll/API001 lines at capture rows 27-28 (y~595-639); MsgReceive/API003 rows 31-32 (y~683-727)
for name, y in (("zoom-epoll", 246), ("zoom-msg", 334)):
    run(["ffmpeg", "-y", "-v", "error", "-i", BAD_FULL,
         "-vf", f"crop=1280:720:0:{y},scale=1920:1080",
         "-frames:v", "1", os.path.join(BASE, f"{name}.png")])

# ---------- demo video via concat demuxer ----------
# (png, seconds) in play order
demo_parts = []
def add_label(label, typing_dur=0.30, running_dur=0.30, hold=0.0):
    idxs = by_label[label]
    typing, running, settled = idxs[:-3], idxs[-3:-1], idxs[-1]
    for i in typing:
        demo_parts.append((frame(i), typing_dur))
    for i in running:
        demo_parts.append((frame(i), running_dur))
    if hold:
        demo_parts.append((frame(settled), hold))

add_label("bad", hold=9.0)
demo_parts.append((os.path.join(BASE, "zoom-epoll.png"), 7.0))
demo_parts.append((os.path.join(BASE, "zoom-msg.png"), 7.0))
demo_parts.append((frame(by_label["bad"][-1]), 4.0))   # bad full, return
add_label("good", hold=10.0)
add_label("init", hold=10.0)

concat_path = os.path.join(BASE, "demo-concat.txt")
with open(concat_path, "w") as f:
    for path, dur in demo_parts:
        f.write(f"file '{path}'\nduration {dur}\n")
    # concat demuxer needs the last file repeated
    f.write(f"file '{demo_parts[-1][0]}'\n")
demo_mp4 = os.path.join(BASE, "demo.mp4")
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
     "-i", concat_path, "-vsync", "cfr", "-r", str(FPS),
     "-c:v", "libx264", "-crf", "18", "-preset", "medium",
     "-pix_fmt", "yuv420p", "-movflags", "+faststart", demo_mp4])
print("demo duration:", ffprobe_dur(demo_mp4), "(planned 71.1)")

# ---------- slide segments ----------
SLIDES = {"s1": 6.0, "s2": 21.0, "s3": 16.0, "s4": 6.0, "s5": 5.0, "s6": 6.5, "s7": 13.5}
for sid, dur in SLIDES.items():
    still_mp4(os.path.join(BASE, f"slide-{sid}.png"), dur,
              os.path.join(BASE, f"seg-{sid}.mp4"))

def xfade_chain(inputs, durations, out):
    """inputs: list of mp4; durations: matching list; 0.5s fade between each."""
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for p in inputs:
        cmd += ["-i", p]
    filt = []
    cur = "[0:v]"
    total = durations[0]
    for k in range(1, len(inputs)):
        off = total - 0.5
        filt.append(f"{cur}[{k}:v]xfade=transition=fade:duration=0.5:offset={off:.3f}[x{k}]")
        cur = f"[x{k}]"
        total = total + durations[k] - 0.5
    filt.append(f"{cur}format=yuv420p[v]")
    cmd += ["-filter_complex", ";".join(filt), "-map", "[v]",
            "-r", str(FPS), "-c:v", "libx264", "-crf", "18", "-preset", "medium",
            "-movflags", "+faststart", out]
    run(cmd)
    print(out, "duration:", ffprobe_dur(out), "(planned", total, ")")

intro = os.path.join(BASE, "intro.mp4")
xfade_chain([os.path.join(BASE, f"seg-{s}.mp4") for s in ("s1", "s2", "s3")],
            [6.0, 21.0, 16.0], intro)
outro = os.path.join(BASE, "outro.mp4")
xfade_chain([os.path.join(BASE, f"seg-{s}.mp4") for s in ("s4", "s5", "s6", "s7")],
            [6.0, 5.0, 6.5, 13.5], outro)

# ---------- join intro + demo + outro (hard cuts) ----------
join_txt = os.path.join(BASE, "join-concat.txt")
with open(join_txt, "w") as f:
    for p in (intro, demo_mp4, outro):
        f.write(f"file '{p}'\n")
video_nc = os.path.join(BASE, "video-nocap.mp4")
run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
     "-i", join_txt, "-c:v", "libx264", "-crf", "18", "-preset", "medium",
     "-r", str(FPS), "-pix_fmt", "yuv420p", "-movflags", "+faststart", video_nc])
TOTAL = ffprobe_dur(video_nc)
print("video-nocap duration:", TOTAL)

# ---------- narration audio: delayed chunks + loudnorm ----------
AUDIO = [  # (file, start seconds)
    ("seg-01-hook.mp3", 0.4),
    ("seg-02-problem.mp3", 6.4),
    ("seg-03-solution.mp3", 26.9),
    ("seg-04a-bad.mp3", 48.5),
    ("seg-04b-good.mp3", 80.9),
    ("seg-04c-init.mp3", 97.0),
    ("seg-05a-rules.mp3", 113.6),
    ("seg-05b-nodeps.mp3", 119.1),
    ("seg-05c-ci.mp3", 123.6),
    ("seg-06-cta.mp3", 129.6),
]
cmd = ["ffmpeg", "-y", "-v", "error"]
for fn, _ in AUDIO:
    cmd += ["-i", os.path.join(BASE, fn)]
filt = []
for k, (_, start) in enumerate(AUDIO):
    filt.append(f"[{k}:a]adelay={int(start*1000)}|{int(start*1000)}[a{k}]")
filt.append("".join(f"[a{k}]" for k in range(len(AUDIO))) +
            f"amix=inputs={len(AUDIO)}:normalize=0,apad,atrim=0:{TOTAL:.3f}[am]")
filt.append("[am]loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
cmd += ["-filter_complex", ";".join(filt), "-map", "[aout]",
        "-c:a", "aac", "-b:a", "128k", os.path.join(BASE, "narration.m4a")]
run(cmd)
print("narration duration:", ffprobe_dur(os.path.join(BASE, "narration.m4a")))

# ---------- captions (.ass, PlayResY=1080) ----------
# (audio_file, audio_start, [(text_line1, text_line2, rel_start, rel_end)])
CUES = [
 ("seg-01-hook.mp3", 0.4, [
   (("Your code compiles on Linux.",), 0.0, 2.0),
   (("Then QNX says no.",), 2.4, 4.0),
 ]),
 ("seg-02-problem.mp3", 6.4, [
   (("Porting to QNX usually fails late.",), 0.0, 2.6),
   (("A call that works on Linux does not", "exist on the target."), 3.34, 6.24),
   (("A server that never replies leaves", "its client waiting forever,"), 7.06, 10.44),
   (("And the image builder silently", "ignores a typo,"), 11.14, 13.96),
   (("so the board never boots.",), 13.96, 15.36),
   (("You find out after hours of work —", "not before."), 16.24, 19.24),
 ]),
 ("seg-03-solution.mp3", 26.9, [
   (("qnx-doctor checks your project", "on your laptop,"), 0.0, 2.7),
   (("before you ever touch a target.",), 2.7, 4.54),
   (("One command.",), 5.22, 6.22),
   (("It finds the Linux-only calls,",), 6.3, 7.92),
   (("the missing replies, the broken", "build files,"), 8.36, 11.0),
   (("and tells you the QNX way", "to fix each one."), 11.56, 13.96),
 ]),
 ("seg-04a-bad.mp3", 48.5, [
   (("Here is a real project", "with real bugs."), 0.0, 2.34),
   (("qnx-doctor finds five errors", "and twelve warnings."), 3.14, 6.26),
   (("Epoll and inotify do not", "exist on QNX —"), 7.04, 10.26),
   (("use ionotify instead.",), 10.84, 12.24),
   (("This server receives a message", "and never replies."), 13.22, 15.84),
   (("Its client would wait forever.",), 16.64, 18.02),
   (("The build file has no", "bootstrap section,"), 18.86, 21.12),
   (("and the image would never boot.",), 21.48, 22.94),
 ]),
 ("seg-04b-good.mp3", 80.9, [
   (("Now the same project, fixed.",), 0.0, 1.86),
   (("Zero errors, zero warnings.",), 2.36, 4.44),
 ]),
 ("seg-04c-init.mp3", 97.0, [
   (("And a fresh project, scaffolded", "in one command,"), 0.0, 2.98),
   (("audits clean too.",), 3.52, 4.54),
 ]),
 ("seg-05a-rules.mp3", 113.6, [
   (("Twenty-two rules, each linked", "to the QNX documentation."), 0.0, 3.5),
 ]),
 ("seg-05b-nodeps.mp3", 119.1, [
   (("No dependencies. Pure Python.",), 0.0, 2.54),
 ]),
 ("seg-05c-ci.mp3", 123.6, [
   (("And exit codes built for CI,",), 0.0, 1.92),
   (("so a bad port never merges.",), 2.44, 4.24),
 ]),
 ("seg-06-cta.mp3", 129.6, [
   (("qnx-doctor.",), 0.0, 1.5),
   (("Catch QNX porting bugs", "on your laptop,"), 1.88, 4.34),
   (("before you ever touch a target.",), 4.34, 6.1),
   (("Built for the QNX", "Global Hackathon."), 6.82, 9.04),
   (("Free and open source.",), 9.56, 11.08),
 ]),
]
def fmt(t):
    h = int(t // 3600); m = int((t % 3600) // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"

ass = ["[Script Info]",
       "ScriptType: v4.00+",
       "PlayResX: 1920",
       "PlayResY: 1080",
       "ScaledBorderAndShadow: yes",
       "",
       "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
       "Style: Default,DejaVu Sans,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,0,2,40,40,60,1",
       "",
       "[Events]",
       "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
ncues = 0
for _, start, cues in CUES:
    for lines, rs, re_ in cues:
        assert max(len(l) for l in lines) <= 42, lines
        assert re_ - rs >= 1.0, (lines, rs, re_)
        text = "\\N".join(lines)
        ass.append(f"Dialogue: 0,{fmt(start+rs)},{fmt(start+re_)},Default,,0,0,0,,{text}")
        ncues += 1
ass_path = os.path.join(BASE, "captions.ass")
with open(ass_path, "w") as f:
    f.write("\n".join(ass) + "\n")
print(f"captions: {ncues} cues -> {ass_path}")

# ---------- final: burn captions + mux narration ----------
run(["ffmpeg", "-y", "-v", "error", "-i", video_nc, "-i", os.path.join(BASE, "narration.m4a"),
     "-filter_complex", f"[0:v]ass={ass_path}[v]",
     "-map", "[v]", "-map", "1:a",
     "-c:v", "libx264", "-crf", "18", "-preset", "medium",
     "-r", str(FPS), "-pix_fmt", "yuv420p",
     "-c:a", "copy", "-t", f"{TOTAL:.3f}",
     "-movflags", "+faststart", OUT])
print("FINAL:", OUT, "duration:", ffprobe_dur(OUT))
print("size:", os.path.getsize(OUT))
