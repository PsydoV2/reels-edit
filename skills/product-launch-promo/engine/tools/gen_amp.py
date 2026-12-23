#!/usr/bin/env python3
"""Write src/scenes/00b_amp.js: the voice's loudness, 20 values a second, for waveCard() / ampBars().
With no voice yet (draft timings) it writes a stand-in shaped by the words, so the film still builds."""
import json, pathlib, subprocess
import numpy as np
root = pathlib.Path(__file__).resolve().parent.parent
RATE = 20
words = json.load(open(root / "work" / "words.json"))
vo = root / "assets" / "audio" / "vo.wav"
dur = words[-1][2] + 0.5
if vo.exists():
    sr = 16000
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(vo), "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True, check=True).stdout, dtype=np.int16).astype(float)
    hop = sr // RATE
    amp = np.array([np.sqrt((x[i:i + hop] ** 2).mean()) if i < len(x) else 0.0 for i in range(0, int(dur * sr), hop)])
    amp = amp / max(amp.max(), 1e-9)
else:
    t = np.arange(0, dur, 1 / RATE); amp = np.full(len(t), 0.04)
    rng = np.random.default_rng(7)
    for _, a, b in words:
        m = (t >= a) & (t < b); amp[m] = 0.45 + 0.55 * rng.random(m.sum())
(root / "src" / "scenes" / "00b_amp.js").write_text(f"        const AMP_RATE = {RATE}, AMP_ALL = " + json.dumps([round(float(v), 3) for v in amp]) + ";\n")
print(f"amp: {len(amp)} values" + ("" if vo.exists() else " (stand-in: no voice yet)"))
