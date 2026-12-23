#!/usr/bin/env python3
"""Even out assets/audio/music.wav after src/music.py: a slow gain rider that pulls the track's loud
stretches down and lifts its quiet intro, so the bed sits at one distance under the voice the whole film.
    python3 tools/even_music.py [target_db_under_loud=5.5]
Run it after every src/music.py (that script rewrites music.wav from the source)."""
import pathlib, subprocess, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
f = ROOT / "assets" / "audio" / "music.wav"; SR = 48000
x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, dtype=np.float32).reshape(-1, 2).copy()
hop = SR // 10; win = SR * 2
m = (x ** 2).mean(axis=1); c = np.concatenate([[0], np.cumsum(m)])
cent = np.arange(0, len(x), hop)
lo = np.clip(cent - win // 2, 0, len(x)); hi = np.clip(cent + win // 2, 0, len(x))
db = 10 * np.log10((c[hi] - c[lo]) / np.maximum(hi - lo, 1) + 1e-12)
act = db > db.max() - 40                       # ignore the fade-in/out silence
target = np.percentile(db[act], 75) - float(sys.argv[1] if len(sys.argv) > 1 else 5.5)
gdb = np.where(act, np.clip(target - db, -10, 6), 0.0)
k = 15; gdb = np.convolve(np.pad(gdb, k, mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), mode="same")[k:-k]   # ~3 s smoothing
g = (10 ** (np.interp(np.arange(len(x)), cent, gdb) / 20)).astype(np.float32)[:, None]
y = x * g; pk = np.abs(y).max()
if pk > 0.89: y *= 0.89 / pk
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(f)], input=y.tobytes(), check=True)
print(f"evened music.wav: gain {gdb.min():+.1f} to {gdb.max():+.1f} dB")
