"""safecut.py <part> [--write]   rebuild <part>/edl.json so every cut sits inside a real pause.
Starts from sel.json (source-second ranges in play order; made from the current edl the first time), repairs each
boundary (extend to the pause outside it, or retract to the pause inside it), merges touching ranges, then shortens
long pauses inside ranges. Overrides in <part>/sc_over.json: {"in@1012.98": "retract" | "extend" | <seconds>, ...}"""
import sys, os, json, re, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sc_lib import *
part = sys.argv[1]; RD = f"{W}/{part}"
LEAD, TAIL = 0.10, 0.24          # room kept before a phrase and after it at a cut
MAXP, P_TAIL, P_LEAD = 0.70, 0.28, 0.14   # pauses longer than MAXP inside a range shrink to P_TAIL + P_LEAD
GLUE = {"um","uh","uhm","and","so","but","you","know","like","well","right","i","mean","okay","now","or","the","a","to"}
def n_(w): return re.sub(r"[^a-z0-9']", "", w.lower())
selp = f"{RD}/sel.json"
if not os.path.exists(selp): json.dump(segs(part), open(selp, "w"))
SEL = [list(x) for x in json.load(open(selp))]
OVER = json.load(open(f"{RD}/sc_over.json")) if os.path.exists(f"{RD}/sc_over.json") else {}
manual = []

def fix(t, side):
    """returns the repaired time for an in-point ('in') or out-point ('out')"""
    key = f"{side}@{t:.2f}"
    r = run_at(t)
    if r is not None and key not in OVER:
        return (max(r[0] / 100 + .02, r[1] / 100 - LEAD) if side == "in" else min(r[1] / 100 - .02, r[0] / 100 + TAIL)), "ok"
    rb, ra = run_before(t), run_after(t)
    if side == "in":
        ext_t, ret_t = rb[1] / 100, ra[1] / 100
        adds, drops = words_between(ext_t - .05, t + .02), words_between(t - .02, ra[0] / 100 + .05)
        ext_run, ret_run = rb, ra
    else:
        ext_t, ret_t = ra[0] / 100, rb[0] / 100
        adds, drops = words_between(t - .02, ext_t + .05), words_between(rb[1] / 100 - .05, t + .02)
        ext_run, ret_run = ra, rb
    def glue(txt): return all(n_(x) in GLUE for x in txt.split())
    ch = OVER.get(key)
    if isinstance(ch, (int, float)): return float(ch), "pinned"
    if ch is None and r is None:
        na, nd = len(adds.split()), len(drops.split())
        if na == 0 and nd == 0: ch = "extend" if abs(ext_t - t) <= abs(ret_t - t) else "retract"
        elif nd == 0 and abs(ret_t - t) <= 1.2: ch = "retract"          # the cut sat inside the NEXT sound: pull back to the pause
        elif na == 0 and abs(ext_t - t) <= 1.2: ch = "extend"
        elif abs(ext_t - t) <= 1.3 and glue(adds) and na <= 3: ch = "extend"
        else:
            manual.append(f'"{key}": ""   # extend {abs(ext_t - t):.2f}s adds [{adds}] | retract {abs(ret_t - t):.2f}s drops [{drops}]'); ch = "extend"
    run = ext_run if ch == "extend" else ret_run
    if side == "in": return max(run[0] / 100 + .02, run[1] / 100 - LEAD), ch
    return min(run[1] / 100 - .02, run[0] / 100 + TAIL), ch

out, log = [], []
for ts, te in SEL:
    a, ka = fix(ts, "in"); b, kb = fix(te, "out")
    if b - a < 0.25: log.append(f"dropped {ts:.2f}-{te:.2f} (nothing left)"); continue
    if ka not in ("ok",) or kb not in ("ok",): log.append(f"{ts:8.2f}-{te:8.2f} -> {a:8.2f}-{b:8.2f}  in:{ka} out:{kb}")
    if out and -3.0 <= a - out[-1][1] <= 0.05 and a > out[-1][0]:
        if b > out[-1][1]: out[-1][1] = b; out[-1][3] = kb == "pinned"
        continue    # touching or overlapping: one shot
    out.append([a, b, ka == "pinned", kb == "pinned"])

# ---- long pauses inside a range
def quiet_spans(a, b):
    f0, f1 = int(round(a * 100)), int(round(b * 100)); sp = []; f = f0
    while f < f1:
        if RAW[f] >= Q: f += 1; continue
        g = f
        while g < f1 and RAW[g] < Q: g += 1
        if g - f >= 6: sp.append([f, g])
        f = g
    return sp
mids = sorted((w["s"] + w["e"]) / 2 for w in WORDS if not re.match(r"^(um+|uh+|uhm)[,.]?$", w["w"].strip(), re.I))
def word_in(x0, x1):
    j = bisect.bisect_left(mids, x0); return j < len(mids) and mids[j] <= x1
final, saved = [], 0.0
for a, b, pa, pb in out:
    sp = quiet_spans(a, b); merged = []
    for q in sp:
        if merged:
            b0, b1 = merged[-1][-1][1], q[0]
            if b1 - b0 <= 45 and max(RAW[b0:b1]) <= VOICE and not word_in(b0 / 100 - .1, b1 / 100 + .1): merged[-1].append(q); continue
        merged.append([q])
    cur = a; pcur = pa
    for grp in merged:
        p0, p1 = grp[0][0] / 100, grp[-1][1] / 100
        if p1 - p0 <= MAXP or p0 <= a + .05 or p1 >= b - .05: continue
        c1 = min(p0 + P_TAIL, grp[0][1] / 100 - .03); c2 = max(p1 - P_LEAD, grp[-1][0] / 100 + .03)
        if c2 - c1 < .12: continue
        final.append([cur, c1, pcur, False]); cur = c2; pcur = False; saved += c2 - c1
    final.append([cur, b, pcur, pb])
# frames: a pinned cut goes to the nearest frame; the others round inward, toward the quiet side of the pause
fr_ = [[round(a / FR) if pa else math.ceil(a / FR - 1e-6), round(b / FR) if pb else math.floor(b / FR + 1e-6)] for a, b, pa, pb in final]
for (s, e), (a, b, pa, pb) in zip(fr_, final):
    for t, side in ((s * FR, "in"), (e * FR, "out")):
        lv = max(RAW[int(round(t * 100)) - 2:int(round(t * 100)) + 3])
        if lv > Q + 2: print(f"   CHECK {side} {t:.3f}: {lv:.0f} dB at the cut")
tot = sum(e - s for s, e in fr_) * FR
print(f"{part}: {len(SEL)} ranges -> {len(out)} shots -> {len(fr_)} segments, {tot:.2f} s ({tot/60:.2f} min); pauses trimmed {saved:.1f} s")
print("repairs:", len(log)); 
if "-v" in sys.argv:
    for l in log: print("  ", l)
print("NEEDS A DECISION:", len(manual))
for m in manual: print("  ", m)
if "--write" in sys.argv:
    json.dump({"frame": [1001, 30000], "segments": fr_, "kinds": [["pause", "pause"]] * len(fr_)}, open(f"{RD}/edl.json", "w"))
    json.dump([[round(a, 3), round(b, 3)] for a, b, *_ in out], open(f"{RD}/shots.json", "w"))
    print("wrote edl.json")
