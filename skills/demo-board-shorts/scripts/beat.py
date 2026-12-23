"""beat.py RD SEG SRC_T0 SRC_T1: insert a short silent beat (source span SRC_T0-SRC_T1) after segment SEG of the cut.

Run it after reel_cut.py and before render_reel. Two retakes joined in the middle of a sentence ("we found that | orders
from regulars") can have no room between them, when the words on both sides run straight into other words in the source.
A pin can't make silence that isn't there, so this borrows a few frames of silence from a quiet moment
of the same take (look in env.txt for -45 dB or lower) and puts them between the two segments.

It edits edl.json (a new segment), words.json / words_asr.json (later words shift by the beat) and cuts.json (one more
jump cut, right after the old one). Hide both cuts in ONE move: fl.state(C[k] - 0.12, state) covers C[k] and C[k+1]
for a beat up to ~0.25 s. Every C index after k shifts by one in reel.py.
"""
import json, math, os, sys

RD, SEG, T0, T1 = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
edl = json.load(open(f"{RD}/edl.json"))
num, den = edl["frame"]
FR = num / den
segs = edl["segments"]
f0, f1 = round(T0 / FR), round(T1 / FR)
d_frames = f1 - f0
if d_frames <= 0: raise SystemExit("empty beat")
ins_frames = sum(s[1] - s[0] for s in segs[:SEG + 1])     # reel frame where the beat goes
t_ins, d = ins_frames * FR, d_frames * FR
new = [f0, f1] + list(segs[SEG + 1][2:]) if SEG + 1 < len(segs) else [f0, f1]
segs.insert(SEG + 1, new)
if "kinds" in edl: edl["kinds"].insert(SEG + 1, ["manual", "manual"])
json.dump(edl, open(f"{RD}/edl.json", "w"))

for name in ("words.json", "words_asr.json"):
    p = f"{RD}/{name}"
    if not os.path.exists(p): continue
    W = json.load(open(p))
    for w in W:
        if w["s"] >= t_ins - 0.01:
            w["s"] = round(w["s"] + d, 3); w["e"] = round(w["e"] + d, 3)
    json.dump(W, open(p, "w"))

cj = json.load(open(f"{RD}/cuts.json"))
cj["cuts"] = sorted([round(c + d, 3) if c > t_ins + 0.01 else c for c in cj["cuts"]] + [round(t_ins + d, 3)])
cj["total"] = round(cj["total"] + d, 3)
json.dump(cj, open(f"{RD}/cuts.json", "w"))
print(f"beat: {d:.3f} s of {T0:.2f}-{T1:.2f} after segment {SEG} (reel {t_ins:.3f} s); total {cj['total']:.2f} s")
print("cuts:", cj["cuts"])
