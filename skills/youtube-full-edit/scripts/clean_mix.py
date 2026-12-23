"""clean_mix.py <audio.wav> <isolated.wav> <out.wav> [dry_dB]: put an AUSoundIsolation render back in sync.

isolate.swift's output (100% wet) runs a fixed latency behind its input. This measures the lag by cross-correlation, removes
it, and adds a little of the original underneath (default -24 dB) so pauses keep a faint, natural room instead of dead silence.
Run it with a Python that has numpy (~/.cache/reels-edit/venv/bin/python).
"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import FFMPEG as FF
if len(sys.argv) < 4: sys.exit(__doc__)
RAW, ISO, OUT = sys.argv[1:4]
DRY_DB = float(sys.argv[4]) if len(sys.argv) > 4 else -24
BAND = "highpass=f=300,lowpass=f=4000"
ld = lambda f, af="anull": np.frombuffer(subprocess.run([FF, "-v", "error", "-i", f, "-af", af, "-f", "f32le", "-ac", "1", "-ar", "48000", "-"], capture_output=True, check=True).stdout, np.float32)
raw, iso, rb, ib = ld(RAW), ld(ISO), ld(RAW, BAND), ld(ISO, BAND)
n = min(48000 * 8, len(rb) // 5)
lags = []
for c in (0.25, 0.5, 0.75):
    s = int(len(rb) * c); seg = slice(s, min(s + n, len(ib) - 4800, len(rb)))
    lags.append(max(range(0, 4800), key=lambda l: float(np.dot(rb[seg], ib[seg.start + l:seg.stop + l]))))
lag = int(np.median(lags))
al = np.zeros_like(raw); part = iso[lag:lag + len(raw)]; al[:len(part)] = part
out = al + raw * 10 ** (DRY_DB / 20)
pk = np.abs(out).max(); out = out / max(1.0, pk / .98)
subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", "48000", "-ac", "1", "-i", "-", "-c:a", "pcm_s16le", OUT], input=out.astype(np.float32).tobytes(), check=True)
print("latency samples", lags, "->", lag, "peak", round(float(pk), 3), "->", OUT)
