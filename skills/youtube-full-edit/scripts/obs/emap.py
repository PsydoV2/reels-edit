"""emap: source time <-> edit time for the tutorial (reads <work>/edit_map.json from build.py; <work> is argv[1])."""
import json, sys
_M = json.load(open(f"{sys.argv[1]}/edit_map.json"))
FPS = _M["fps"]; SEGS = _M["segments"]; TOTAL = _M["frames"] / FPS

def edit(t, strict=True):
    """edit time of source time t (real-time segments; fast-forwards scale)"""
    for sg in SEGS:
        if sg["s"] - 1e-3 <= t <= sg["e"] + 1e-3:
            return sg["f0"] / FPS + (t - sg["s"]) / sg["speed"]
    if strict: raise ValueError(f"source {t:.2f}s was cut")
    return None

def source(te):
    for sg in SEGS:
        a = sg["f0"] / FPS; b = a + sg["n"] / FPS
        if a <= te < b: return sg["s"] + (te - a) * sg["speed"]
    return None

def fmt(t): return f"{int(t // 60)}:{t % 60:05.2f}"
