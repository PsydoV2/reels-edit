#!/usr/bin/env python3
"""jumps.py <clip.mp4 | project>: the frames where an already-cut talking clip jump-cuts (29.97 fps frame numbers).

A cut clip still has its own jump cuts (where a pause or a retake came out). In this style nothing may jump bare,
so every one of them must sit exactly on a scene change (which is buffered by defocus or a burn). Put the scene
cuts on these frames: `const C2 = fr(194)`. A jump that cannot be a scene change needs its own buffer (a 0.3 s
defocus dip on the scene, or a slow punch that starts on it).

It reads the frame-to-frame luma difference (ffmpeg signalstats YDIF) and reports the spikes.
"""
import os, re, statistics, subprocess, sys

FR = 1001 / 30000


def find(path, k=5.0):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", "scale=480:-2,signalstats,metadata=print:key=lavfi.signalstats.YDIF:file=-", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    y = [float(v) for v in re.findall(r"YDIF=([0-9.]+)", r.stdout)]
    if len(y) < 30:
        return []
    out = []
    for i in range(2, len(y) - 1):
        lo, hi = max(1, i - 15), min(len(y), i + 16)
        near = statistics.median(y[lo:i] + y[i + 1:hi])
        if y[i] > k * max(near, 0.15) and y[i] > 1.2:
            out.append(i)
    return out


if __name__ == "__main__":
    p = sys.argv[1]
    if os.path.isdir(p):
        p = os.path.join(p, "src", "base.mp4")
    J = find(p)
    for f in J:
        print("f%-5d %7.3f s" % (f, f * FR))
    if not J:
        print("no jump cuts found")
