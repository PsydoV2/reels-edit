#!/usr/bin/env python3
"""Sound effects, placed automatically from what the picture does. tools/events.py logs every pop(), rise(),
typeInto(), scene change and sfx() call with its time; this script turns them into one effects track.

    python3 src/mix_sfx.py          -> assets/audio/sfx.wav

Defaults: pop -> a soft UI pop, rise -> a short swish, typing -> key clicks, a scene change -> an airy whoosh.
Scenes change a sound with o.sfx / o.gain on the move, silence one with o.sfx: false, and add one by hand with
sfx(t, kind, gain). Kinds: pop up whoosh swish ding shutter marker scribble tick impact riser type, or any file name
in the library without .wav ("whoosh-2"). Hand-placed sounds are always kept; automatic ones are thinned so no more
than three land within any 0.45 s, and none lands within 0.07 s of another.
"""
import json, pathlib, subprocess
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
cfg = json.load(open(ROOT / "project.json"))
lib = pathlib.Path(cfg.get("sfx_library") or "assets/sfx")
LIB = lib if lib.is_absolute() else (ROOT / lib).resolve()
SR = 48000
words = json.load(open(ROOT / "work" / "words.json"))
DUR = round(words[-1][2] + cfg["tail"], 1)
FRAME = 1 / cfg["fps"]
evp = ROOT / "work" / "events.json"
out = ROOT / "assets" / "audio" / "sfx.wav"
if not evp.exists() or not LIB.exists():
    out.unlink(missing_ok=True)
    print("no effects: " + ("run tools/events.py first" if not evp.exists() else f"no sound library at {LIB}")); raise SystemExit(0)
EV = json.load(open(evp))["sfx"]

FILES = {"pop": ["pop-1", "pop-2", "pop-3"], "up": ["swish-2"], "whoosh": ["whoosh-1"], "swish": ["swish-1"], "ding": ["ding-1", "ding-2"],
         "shutter": ["shutter"], "marker": ["marker-1", "marker-2"], "scribble": ["scribble-1", "scribble-2"], "tick": ["tick-1", "tick-2", "tick-3"],
         "impact": ["impact-2"], "riser": ["riser-2"]}
# peak level per kind, dBFS, under a voice at about -15 LUFS
LEVEL = {"pop": -18, "up": -21, "whoosh": -19, "swish": -18, "ding": -21, "shutter": -21, "marker": -22, "scribble": -24, "tick": -27,
         "impact": -12, "riser": -14}
cache, turn = {}, {}
bus = np.zeros((int(DUR * SR), 2), dtype=np.float32)
missing = set()

def load(name):
    if name not in cache:
        f = LIB / f"{name}.wav"
        if not f.exists(): missing.add(name); cache[name] = None; return None
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).copy(); m = np.abs(x).max(axis=1)
        cache[name] = (x, int(m.argmax()), float(m.max()) or 1.0)
    return cache[name]

def hit(t, kind, gain=0.0):
    """Place a sound so its loudest moment lands one frame after picture time t (a riser therefore ENDS at t)."""
    if kind in FILES:
        names = FILES[kind]; name = names[turn.get(kind, 0) % len(names)]; turn[kind] = turn.get(kind, 0) + 1; base = LEVEL[kind]
    else:
        name = kind; base = LEVEL.get(kind.split("-")[0], -20)
    s = load(name)
    if s is None: return
    x, pk, mx = s
    y = x * (10 ** ((base + gain) / 20) / mx)
    start = int(round((t + FRAME) * SR)) - pk
    if start < 0: y = y[-start:]; start = 0
    end = min(len(bus), start + len(y))
    if end > start: bus[start:end] += y[: end - start]

kept = []
for e in sorted(EV, key=lambda e: (e[0], -e[3])):
    t, kind, gain, manual = e[0], e[1], e[2], e[3]
    if t >= DUR: continue
    if not manual:
        if any(abs(t - k[0]) < 0.07 for k in kept): continue
        if sum(1 for k in kept if t - 0.45 < k[0] <= t) >= 3: continue
    kept.append(e)
n_type = 0
for e in kept:
    t, kind, gain = e[0], e[1], e[2]
    if kind == "type":
        dur, n = (e[4], e[5]) if len(e) > 5 else (0.5, 6)
        clicks = max(3, min(9, round(n * 0.45)))
        for k in range(clicks): hit(t + dur * k / clicks, "tick", gain - 1)
        n_type += 1
    else:
        hit(t, kind, gain)

peak = float(np.abs(bus).max())
if peak > 0.8: bus *= 0.8 / peak
out.parent.mkdir(parents=True, exist_ok=True)
if peak == 0:
    out.unlink(missing_ok=True); print("no effects placed")
else:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", str(out)], input=bus.tobytes(), check=True)
    print(f"sfx: {len(kept)} of {len(EV)} events placed ({n_type} typing runs), peak {20 * np.log10(max(peak, 1e-9)):.1f} dBFS -> {out.relative_to(ROOT)}")
if missing: print("   not in the library:", ", ".join(sorted(missing)))
