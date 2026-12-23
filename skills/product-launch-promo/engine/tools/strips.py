#!/usr/bin/env python3
"""Motion strip: every Nth frame of a stretch of video, as one contact sheet read left to right, top to bottom.
This is how to SEE motion: how letters arrive, how long anything sits still, what a transition does.
Use it on a video whose motion you like, then on your own draft render, and compare the two.

    python3 tools/strips.py <video> <name> <start_s> <dur_s> [fps=7.5] [cols=8] [tile_width=300] [crop=w:h:x:y]
        → work/snap/<name>.jpg          (crop is for a reference filmed off a screen: cut to the screen area)
"""
import pathlib, subprocess, sys, math
root = pathlib.Path(__file__).resolve().parent.parent
video, name, start, dur = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
fps = float(sys.argv[5]) if len(sys.argv) > 5 else 7.5; cols = int(sys.argv[6]) if len(sys.argv) > 6 else 8
w = int(sys.argv[7]) if len(sys.argv) > 7 else 300; crop = sys.argv[8] if len(sys.argv) > 8 else None
rows = math.ceil(dur * fps / cols)
(root / "work" / "snap").mkdir(parents=True, exist_ok=True)
sheet = root / "work" / "snap" / f"{name}.jpg"
vf = (f"crop={crop}," if crop else "") + f"fps={fps},scale={w}:-1,tile={cols}x{rows}"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", video, "-vf", vf, "-frames:v", "1", str(sheet)], check=True)
print(f"{sheet}  ({start}-{start + dur} s at {fps} fps, {cols} per row: one row = {cols / fps:.2f} s)")
