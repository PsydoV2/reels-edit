"""Fit a music bed under the clip: the track's drop lands on a chosen moment, with a short gap right before it,
the bed sits a set number of LU under the voice and dips a little more while someone talks, and it rings out at the end.

    music.py <run_dir> <track> --drop-at T [--track-drop X] [--under 10] [--ffmpeg ffmpeg]

  --drop-at      film time (s) for the drop: the speaker's turn, a reveal, the first graphic beat
  --track-drop   where the drop is in the track (s). clip.py passes it for the shared beds (the start of bar five);
                 for your own track, listen for it or let the script guess (the biggest rise in loudness).
Writes <run_dir>/assets/audio/music.wav (48 kHz stereo, film length). The next build picks it up.
"""
import argparse, re, subprocess, sys, pathlib
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("run"); ap.add_argument("track")
ap.add_argument("--drop-at", type=float, required=True); ap.add_argument("--track-drop", type=float)
ap.add_argument("--under", type=float, default=10.0); ap.add_argument("--ffmpeg", default="ffmpeg")
a = ap.parse_args()
R = pathlib.Path(a.run); SR = 48000; FF = a.ffmpeg


def load(f):
    raw = subprocess.run([FF, "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def lufs(x):
    p = R / "work" / "_lufs.wav"; save(p, x)
    o = subprocess.run([FF, "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    p.unlink(); v = re.findall(r"I:\s+(-?[\d.]+) LUFS", o); return float(v[-1]) if v else -70.0


def save(p, x):
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(p)], input=np.clip(x, -1, 1).astype(np.float32).tobytes(), check=True)


voice = load(R / "assets" / "audio" / "voice.wav"); N = len(voice); END = N / SR
x = load(a.track)
td = a.track_drop
if td is None:   # guess: the biggest jump in loudness between two 1 s windows after the first 3 s
    h = SR // 10; e = np.sqrt((x[: len(x) // h * h].reshape(-1, h, 2) ** 2).mean((1, 2)) + 1e-9); db = 20 * np.log10(e)
    jump = [db[i:i + 10].mean() - db[i - 10:i].mean() for i in range(30, len(db) - 10)]
    td = (int(np.argmax(jump)) + 30) / 10; print(f"guessed the drop at {td:.1f} s in the track (pass --track-drop to fix it)")
off = int((td - a.drop_at) * SR)
m = np.zeros((N, 2))
src0 = max(0, off); dst0 = max(0, -off); n = min(N - dst0, len(x) - src0)
if n > 0: m[dst0:dst0 + n] = x[src0:src0 + n]
t = np.arange(N) / SR
g = np.ones(N)
g[t < a.drop_at] = 10 ** (-5 / 20)                                       # the build-up sits lower than the drop
gap = (t > a.drop_at - 0.3) & (t < a.drop_at - 0.02); g[gap] = 0.0      # a breath of silence right before the drop
g = np.convolve(g, np.ones(480) / 480, mode="same")                     # 10 ms ramps, no clicks
fi = int(0.35 * SR); g[:fi] *= np.linspace(0, 1, fi)
fo = int(min(1.4, END * 0.1) * SR); g[-fo:] *= np.linspace(1, 0, fo) ** 1.5
# dip a little more while someone talks (a slow follower on the voice level)
h = SR // 50; ve = np.sqrt((voice[: N // h * h].reshape(-1, h, 2) ** 2).mean((1, 2)))
on = (20 * np.log10(ve + 1e-9) > -38).astype(float); c = 0; d = np.zeros_like(on)
for i, v in enumerate(on): c += (v - c) * (0.35 if v > c else 0.04); d[i] = c
duck = np.interp(np.arange(N) / h, np.arange(len(d)), d)
m *= (g * 10 ** (-3.5 * duck / 20))[:, None]
vI = lufs(voice); after = m[int(a.drop_at * SR):] if a.drop_at < END - 2 else m; mI = lufs(after)
m *= 10 ** (((vI - a.under) - mI) / 20)
save(R / "assets" / "audio" / "music.wav", m)
print(f"music.wav: drop at {a.drop_at:.2f} s (track {td:.2f} s), voice {vI:.1f} LUFS, bed {vI - a.under:.1f} LUFS after the drop")
