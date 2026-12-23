#!/usr/bin/env python3
"""Loudness of a render and the balance of its three tracks. Measured, not heard: say so when reporting.

    python3 tools/levels.py renders/<file>.mp4

Targets: -16 to -13 LUFS integrated (aim for -14 to -15), true peak at or under -1 dBFS; the music 8 dB or
more under the voice while someone is speaking; effects under both.
  render too loud or quiet   change "voice_lufs" in project.json (default -15) and rerun src/voice.py
  music too close            lower "music_bed" in project.json, or QUIET / FULL in src/music.py
"""
import json, pathlib, subprocess, sys, re
import numpy as np
root = pathlib.Path(__file__).resolve().parent.parent
out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", sys.argv[1], "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
tail = out[out.rfind("Summary:"):]
found = {k: re.search(k + r"\s+(-?[\d.]+)", tail) for k in ("I:", "LRA:", "Peak:")}
print("render:", " | ".join(k + " " + m.group(1) + (" LUFS" if k == "I:" else " LU" if k == "LRA:" else " dBFS") for k, m in found.items() if m))
if found["I:"] and found["Peak:"]:
    I, P = float(found["I:"].group(1)), float(found["Peak:"].group(1)); cfg = json.load(open(root / "project.json"))
    if -16 <= I <= -13 and P <= -1.0: print("  loudness OK (target -16 to -13 LUFS, peak at or under -1 dBFS)")
    else:
        want = round(cfg.get("voice_lufs", -15) + (-14.5 - I), 1)
        print(f"  !! outside the target (-16 to -13 LUFS, peak at or under -1 dBFS)." + (f' Try "voice_lufs": {want} in project.json, then src/voice.py and a new render.' if not -16 <= I <= -13 else " Lower the loudest track."))
SR = 48000
def rms(p, a, b):
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout, dtype=np.float32)
    return 20 * np.log10(max(1e-6, float(np.sqrt((x ** 2).mean())))) if len(x) else -120
words = json.load(open(root / "work" / "words.json")); end = words[-1][2]
mp = root / "work" / "music.json"; ev = json.load(open(mp)) if mp.exists() else {}
cuts = sorted({0.0, end} | {v for k, v in ev.items() if (k.startswith("lift") or k.startswith("fall") or k == "stop") and 0 < v < end})
for a, b in zip(cuts, cuts[1:]):
    if b - a < 1: continue
    lv = {n: rms(root / "assets" / "audio" / f"{n}.wav", a, b) for n in ("vo", "music", "sfx") if (root / "assets" / "audio" / f"{n}.wav").exists()}
    gap = f"  music is {lv['vo'] - lv['music']:.1f} dB under the voice" if "vo" in lv and "music" in lv else ""
    print(f"  {a:5.1f}-{b:5.1f} s  " + "  ".join(f"{n} {v:6.1f}" for n, v in lv.items()) + gap)
