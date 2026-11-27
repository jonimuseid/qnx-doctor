#!/usr/bin/env python3
"""Capture the qnx-doctor demo in a REAL tmux pane (real pty, real shell,
real tool output). Polls `tmux capture-pane -p` while typing commands
char-by-char and saves every snapshot + the final settled transcript.

Method note (also in VIDEO_BUILD_LOG.md): xterm is not installed and apt
cannot install it on this VM, so instead of a screen recording the demo is
captured as tmux pane snapshots and each snapshot is rendered to a
1920x1080 PIL frame (DejaVu Sans Mono). The frames are a pixel-faithful
rendering of real output from a real terminal emulator; the raw transcripts
here let anyone verify the frames match real output byte-for-byte. No
output text was typed or faked by hand.
"""
import json, os, subprocess, sys, time

BASE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.expanduser("~/workspace/qnx-hackathon/repo")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_SIZE = 18
SESS = "qnxdemo"

from PIL import ImageFont
font = ImageFont.truetype(FONT, FONT_SIZE)
CHAR_W = font.getlength("M")
ASC, DESC = font.getmetrics()
LINE_H = ASC + DESC
COLS = int(1920 // CHAR_W)
ROWS = int(1080 // LINE_H)
print(f"font {FONT_SIZE}px char_w={CHAR_W:.2f} line_h={LINE_H} -> tmux {COLS}x{ROWS}")

def tmux(*args, check=True):
    r = subprocess.run(["tmux"] + list(args), capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"tmux {args} failed: {r.stderr}")
    return r.stdout

def capture():
    out = tmux("capture-pane", "-t", SESS, "-p")
    lines = out.split("\n")
    while lines and lines[-1] == "":
        lines.pop()
    return lines

def send_text(s):
    tmux("send-keys", "-t", SESS, "-l", "--", s)

def send_enter():
    tmux("send-keys", "-t", SESS, "Enter")

def type_command(cmd, snaps, chunk=3, sleep=0.12):
    """Type cmd char-by-char, snapshotting as we go. Returns nothing;
    appends snapshots (list-of-lines) to `snaps`."""
    for i in range(0, len(cmd), chunk):
        send_text(cmd[i:i+chunk])
        time.sleep(sleep)
        snaps.append(capture())
    send_enter()

def wait_settled(timeout=8.0):
    """Poll until two consecutive captures are identical."""
    prev = None
    stable = 0
    t0 = time.time()
    while time.time() - t0 < timeout:
        cur = capture()
        if cur == prev:
            stable += 1
            if stable >= 2:
                return cur
        else:
            stable = 0
        prev = cur
        time.sleep(0.25)
    return prev

def main():
    tmux("kill-session", "-t", SESS, check=False)
    tmux("new-session", "-d", "-s", SESS, "-x", str(COLS), "-y", str(ROWS))
    time.sleep(0.5)
    send_text(f"cd {REPO}\n")
    time.sleep(0.4)
    send_text("PS1='$ '\n")
    time.sleep(0.3)
    send_text("rm -rf /tmp/demo-hello-qnx\n")
    time.sleep(0.4)
    send_text("clear\n")
    time.sleep(0.4)

    all_snaps = []  # {"label":..., "kind":..., "lines":[...]}

    def clear_screen():
        send_text("clear")
        send_enter()
        time.sleep(0.5)

    def run(label, cmd):
        snaps = []
        type_command(cmd, snaps)
        # a couple of frames while the command runs
        for _ in range(2):
            time.sleep(0.25)
            snaps.append(capture())
        settled = wait_settled()
        snaps.append(settled)
        for s in snaps:
            all_snaps.append({"label": label, "lines": s})
        with open(os.path.join(BASE, f"tmux-{label}.txt"), "w") as f:
            f.write("\n".join(settled) + "\n")
        print(f"[{label}] settled lines={len(settled)}")
        for ln in settled:
            if "result:" in ln or "No findings" in ln:
                print(f"[{label}]   {ln.strip()}")
        return settled

    bad = run("bad", "python3 -m qnx_doctor check tests/fixtures/bad-qnx")
    clear_screen()
    good = run("good", "python3 -m qnx_doctor check tests/fixtures/good-qnx")
    clear_screen()
    init = run("init", "python3 -m qnx_doctor init /tmp/demo-hello-qnx --name demo-hello-qnx && python3 -m qnx_doctor check /tmp/demo-hello-qnx")

    # sanity: expected counts must match the brief, else STOP
    bad_text = "\n".join(bad)
    assert "result: FAIL  (5 errors, 12 warnings, 1 info)" in bad_text, "BAD counts differ!"
    assert "epoll_create1" in bad_text and "MsgReceive without MsgReply" in bad_text
    good_text = "\n".join(good)
    assert "result: OK  (0 errors, 0 warnings, 0 info)" in good_text, "GOOD counts differ!"
    init_text = "\n".join(init)
    assert "No findings" in init_text, "INIT not clean!"

    with open(os.path.join(BASE, "demo-snapshots.json"), "w") as f:
        json.dump({"cols": COLS, "rows": ROWS, "char_w": CHAR_W, "line_h": LINE_H,
                   "font_size": FONT_SIZE, "snaps": all_snaps}, f)
    print(f"total snapshots: {len(all_snaps)}")
    tmux("kill-session", "-t", SESS, check=False)

if __name__ == "__main__":
    main()
