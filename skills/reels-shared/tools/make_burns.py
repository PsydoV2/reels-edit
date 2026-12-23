#!/usr/bin/env python3
"""Makes the film burns (light leaks) used on scene changes, from scratch, so nothing here needs a licence.

    python3 ~/.claude/skills/reels-shared/tools/make_burns.py [out folder, default the kit folder beside tools]

Screen blend them; each file's brightest frame is `peak_frame` in burns.json and goes on the cut. Real burn footage
looks richer. To use some, drop clips in with the same names, black background, peak on the same frame.
"""
import json, os, subprocess, sys
import numpy as np

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "kit")
FPS = "30000/1001"
# number: (frames, peak frame, seed, direction of travel)
CLIPS = {"02": (13, 6, 2, (1, .1)), "20": (13, 5, 20, (-1, .2)), "33": (17, 8, 33, (.6, .8)), "37": (17, 11, 37, (-.5, -1)), "40": (18, 4, 40, (1, -.4)), "43": (18, 12, 43, (-1, .7)), "44": (17, 5, 44, (.2, 1))}
W, H = 270, 480


def ramp(v):
    """Intensity to film colour: black, deep red, orange, amber, near white."""
    x = [0, .22, .5, .78, 1.05]; c = [(0, 0, 0), (96, 8, 2), (246, 74, 14), (255, 186, 64), (255, 252, 244)]
    return np.stack([np.interp(v, x, [k[i] for k in c]) for i in range(3)], -1)


def frames(n, pk, seed, way):
    g = np.random.default_rng(seed); Y, X = np.mgrid[0:H, 0:W]; X = X / W; Y = Y / H
    blobs = [(g.uniform(-.2, 1.2), g.uniform(-.1, 1.1), g.uniform(.16, .5), g.uniform(.12, .34), g.uniform(.35, 1), g.uniform(.6, 1.5)) for _ in range(9)]
    ang = g.uniform(-.5, .5); out = []
    for i in range(n):
        d = (i - pk); env = np.exp(-(d / (pk * .42)) ** 2) if d < 0 else np.exp(-(d / ((n - pk) * .36)) ** 2); v = np.zeros((H, W))
        for x, y, sx, sy, a, sp in blobs:
            cx = x + way[0] * d * .035 * sp; cy = y + way[1] * d * .035 * sp; v += a * np.exp(-((X - cx) / sx) ** 2 - ((Y - cy) / sy) ** 2)
        edge = .5 + way[0] * d * .07; line = (X - .5) * np.cos(ang) + (Y - .5) * np.sin(ang) + .5; v += .8 / (1 + np.exp(-(line - edge) * 16 * (1 if way[0] > 0 else -1)))
        v = v / 1.6 * env + 1.05 * env ** 6
        if i in (0, n - 1): v *= .15
        out.append(np.clip(ramp(np.clip(v, 0, 1.05)) + g.normal(0, 1.2, (H, W, 1)), 0, 255).astype(np.uint8))
    out[pk][:] = 252
    return out


def write(path, fr, w, h, turn):
    vf = ("transpose=1," if turn else "") + f"scale={w}:{h}:flags=bicubic,gblur=sigma=6,format=yuv420p"; os.makedirs(os.path.dirname(path), exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", FPS, "-i", "-", "-vf", vf, "-r", FPS, "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-g", "1", "-map_metadata", "-1", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    p.stdin.write(b"".join(f.tobytes() for f in fr)); p.stdin.close(); assert p.wait() == 0


if __name__ == "__main__":
    info = {}
    for k, (n, pk, seed, way) in CLIPS.items():
        fr = frames(n, pk, seed, way); y = [int(round((f @ np.array([.299, .587, .114])).mean())) for f in fr]; name = f"burn-{k}.mp4"
        write(f"{OUT}/burns/v/{name}", fr, 1080, 1920, False); write(f"{OUT}/burns/h/{name}", fr, 1920, 1080, True); info[name] = {"frames": n, "peak_frame": pk, "yavg": y}
    for d in "vh": json.dump(info, open(f"{OUT}/burns/{d}/burns.json", "w"), indent=1)
    print("wrote", ", ".join(info))
