#!/usr/bin/env python3
"""Render tmux capture snapshots to 1920x1080 PIL frames (DejaVu Sans Mono).
Text is byte-for-byte from `tmux capture-pane -p` (see tmux-*.txt).
Color is a rendering choice only: the tool emits no ANSI colors under a
pty (verified with `script`), so severity lines are tinted by content
([ERROR] red, [WARN] amber, [INFO] cyan, result OK / No findings green)
to match normal terminal convention. No text was altered.
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
BG = (10, 22, 40)
FG = (213, 226, 234)
WHITE = (255, 255, 255)
CYAN = (53, 196, 220)
RED = (255, 122, 122)
AMBER = (255, 197, 61)
GREEN = (123, 228, 149)

with open(os.path.join(BASE, "demo-snapshots.json")) as f:
    data = json.load(f)

COLS, ROWS = data["cols"], data["rows"]
CHAR_W, LINE_H, SIZE = data["char_w"], data["line_h"], data["font_size"]
font = ImageFont.truetype(FONT, SIZE)
font_b = ImageFont.truetype(FONT.replace("DejaVuSansMono.ttf", "DejaVuSansMono-Bold.ttf"), SIZE)

PAD_X = (1920 - COLS * CHAR_W) / 2
PAD_Y = (1080 - ROWS * LINE_H) / 2

def line_style(line):
    """Return (color, bold) for a captured line."""
    if line.startswith("$ "):
        return None  # prompt handled specially
    if "result: FAIL" in line:
        return (RED, True)
    if "result: OK" in line or line.startswith("No findings"):
        return (GREEN, True)
    if "[ERROR]" in line:
        return (RED, False)
    if "[WARN]" in line:
        return (AMBER, False)
    if "[INFO]" in line:
        return (CYAN, False)
    return (FG, False)

def render(lines):
    img = Image.new("RGB", (1920, 1080), BG)
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines[:ROWS]):
        y = PAD_Y + i * LINE_H
        if line.startswith("$ "):
            d.text((PAD_X, y), "$", font=font_b, fill=CYAN)
            d.text((PAD_X + CHAR_W, y), line[2:], font=font_b, fill=WHITE)
            continue
        color, bold = line_style(line)
        d.text((PAD_X, y), line, font=font_b if bold else font, fill=color)
    return img

os.makedirs(os.path.join(BASE, "frames"), exist_ok=True)
# last snapshot index per label (the settled frame)
last_idx = {}
for idx, s in enumerate(data["snaps"]):
    last_idx[s["label"]] = idx

for idx, s in enumerate(data["snaps"]):
    img = render(s["lines"])
    img.save(os.path.join(BASE, "frames", f"frame-{idx:04d}.png"))
print(f"rendered {len(data['snaps'])} frames")
for label, idx in last_idx.items():
    src = os.path.join(BASE, "frames", f"frame-{idx:04d}.png")
    dst = os.path.join(BASE, f"frame-{label}-full.png")
    import shutil; shutil.copy(src, dst)
    print(label, "settled frame ->", dst, f"(snap {idx})")
# row numbers of key lines in the bad settled capture
bad_lines = data["snaps"][last_idx["bad"]]["lines"]
for key in ["epoll_create1", "MsgReceive without MsgReply", "No .bootstrap", "result: FAIL"]:
    for i, ln in enumerate(bad_lines):
        if key in ln:
            print(f"bad row {i}: {key} (y~{PAD_Y + i*LINE_H:.0f}px)")
            break
