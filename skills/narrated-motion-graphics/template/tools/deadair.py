#!/usr/bin/env python3
"""Find the dull stretches in a render: where nothing moves, and where the frame is nearly empty.
Five rejected versions of the first film all failed this without anyone measuring it.

    python3 tools/deadair.py <render.mp4> [--still 0.9] [--empty 0.8] [--width 192] [--change 0.22] [--lit 40]

It samples 10 frames a second at low resolution and reports
  STILL  stretches of at least --still seconds where almost nothing changes between frames
  EMPTY  stretches of at least --empty seconds where under 2.5 % of the frame is lit
with the second they start at, so you can open that scene. A hold on a finished big word is fine for
about a second; anything longer, or any EMPTY stretch, wants a reason or a fix.

What it can see: bright shapes moving on a dark ground (the loud style). What it can't:
  thin lines        a 2 px line disappears at 192 px wide, so a line drawing itself reads as STILL.
                    Sample wider (--width 640) and lower --change (0.05).
  light grounds     everything is "lit", so EMPTY never fires; raise --lit above the ground's brightness
                    or ignore EMPTY.
  grain or footage  every pixel changes every frame, so STILL never fires.
In those cases the motion strips (tools/strips.py) are the check, and this is a hint at most.
"""
import subprocess, sys
import numpy as np
video = sys.argv[1]
arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
STILL, EMPTY, CHANGE, LIT = arg("--still", 0.9), arg("--empty", 0.8), arg("--change", 0.22), arg("--lit", 40)
FPS, W = 10, int(arg("--width", 192)); H = W * 9 // 16
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
f = np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W).astype(np.float32)
change = np.concatenate([[9.0], np.abs(f[1:] - f[:-1]).mean(axis=(1, 2))])      # mean brightness change per frame, 0-255
lit = (f > LIT).mean(axis=(1, 2))                                                  # share of the frame that is lit
def runs(mask, least):
    out = []; i = 0
    while i < len(mask):
        if mask[i]:
            j = i
            while j < len(mask) and mask[j]: j += 1
            if (j - i) / FPS >= least: out.append((i / FPS, j / FPS))
            i = j
        else: i += 1
    return out
still, empty = runs(change < CHANGE, STILL), runs(lit < 0.025, EMPTY)
dur = len(f) / FPS
print(f"{video}: {dur:.1f} s; average change {change[1:].mean():.2f} per frame; average lit area {lit.mean() * 100:.1f} %")
for nm, rs in (("STILL", still), ("EMPTY", empty)):
    for a, b in rs: print(f"  {nm}  {a:6.1f} - {b:6.1f} s  ({b - a:.1f} s)")
tot = sum(b - a for a, b in still), sum(b - a for a, b in empty)
print(f"still {tot[0]:.1f} s ({tot[0] / dur * 100:.0f} %), empty {tot[1]:.1f} s ({tot[1] / dur * 100:.0f} %)" + ("" if still or empty else " : nothing flagged"))
