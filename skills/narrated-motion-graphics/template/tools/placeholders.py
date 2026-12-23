#!/usr/bin/env python3
"""Stand-in footage: a soft moving gradient (and its poster) for every clip src/plates.json names that isn't there yet.
Lets the scenes be built and checked before the real clips exist. Save the real clip under the same name to replace it.

    python3 tools/placeholders.py
"""
import json, pathlib, subprocess
root = pathlib.Path(__file__).resolve().parent.parent
W, H = json.load(open(root / "project.json"))["size"]
PALETTES = [("0xb9cfe6", "0xf6dcc0"), ("0xe9dcc9", "0xcfb79a"), ("0xf3e3d3", "0xd9cfe3"), ("0x9fbfdf", "0xf2e6d8")]
made, plates = {}, root / "src" / "plates.json"
for pl in json.load(open(plates)) if plates.exists() else []:
    clip = root / pl["src"]
    if not clip.exists():
        a, b = PALETTES[len(made) % len(PALETTES)]; made[pl["src"]] = 1; clip.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"gradients=s={W}x{H}:r=30:d={pl.get('length', 10)}:c0={a}:c1={b}:n=2:speed=0.008:seed={len(made)}",
                        "-c:v", "libx264", "-crf", "20", "-g", "15", "-pix_fmt", "yuv420p", str(clip)], check=True)
    if pl.get("poster") and not (root / pl["poster"]).exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-frames:v", "1", "-q:v", "3", str(root / pl["poster"])], check=True)
print("placeholder clips:", ", ".join(made) or "none needed")
