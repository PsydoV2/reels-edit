#!/usr/bin/env python3
"""check.py: is the plan sound? Run it before every bake. Exits 1 on a problem."""
import subprocess, sys
from plan import *
BAD = []; NOTE = []; n = lambda t: round(t / FR); dur = {}
def D(f):
    if f not in dur: dur[f] = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout or 0)
    return dur[f]
full = [(n(r[0]), n(r[1])) for r in REFS if r[2] == "F"] + ([(MONT[0][0], MEND)] if MONT else [])
for j, why in JUMPS:                                                    # each jump: covered, burnt, or at the fastest frame of a move that also blends the two shots
    cov = any(a < j < b or a == j for a, b in full); burn = any(b[0] == j for b in BURNS); mv = [m for m in CAM if m[1] and abs(m[0] - j * FR) <= .034]
    if cov or burn: continue
    if mv:
        i = CAM.index(mv[0]); slide = LAY[CAM[i - 1][2]][3] != LAY[mv[0][2]][3]                # a split sliding in or out moves far enough to hide a jump on its own
        if j not in MORPH and slide: NOTE.append("jump %d (%.2f s) is hidden by the slide alone: look at it in qa/jumps.jpg" % (j, j * FR))
        elif j not in MORPH: BAD.append("jump %d (%.2f s) sits in a move but has no MORPH entry: the two shots will snap" % (j, j * FR))
    elif j in MORPH and j > n(END) - 30: pass
    else: BAD.append("jump %d (%.2f s) is bare: put a full-screen reference, a burn or a move exactly on it" % (j, j * FR))
    if not why: NOTE.append("jump %d has no note" % j)
for q in full:
    for b in (q[0], q[1]):
        for j, _ in JUMPS:
            if 0 < abs(b - j) <= 2: BAD.append("a full-screen picture starts or ends %d frame(s) from the jump at %d: the speaker would flash up" % (abs(b - j), j))
mv = [m for m in CAM if m[1]]
for a, b in zip(CAM, CAM[1:]):
    if b[0] < a[0]: BAD.append("CAM is out of order at %.2f" % b[0])
    if a[1] and b[1] and b[0] - a[0] < (a[1] + b[1]) / 2: BAD.append("two moves overlap at %.2f and %.2f" % (a[0], b[0]))
    if not b[1] and not any(x[0] == n(b[0]) for x in BURNS): BAD.append("the framing changes at %.2f with no move and no burn" % b[0])
for a, b in zip(mv, mv[1:]):
    if b[0] - a[0] < 1.2: NOTE.append("moves at %.2f and %.2f are close: calm is the point" % (a[0], b[0]))
sp = []; st = None                                                      # the splits: every one needs a picture from before it opens until after it has closed
for a, b in zip(CAM, CAM[1:] + [(END, 0, None)]):
    if LAY[a[2]][3] == 1: sp.append((a[0] - a[1] / 2, b[0] + b[1] / 2))
for a, b in sp:
    t = a
    for r in sorted((r for r in REFS if r[2] == "S"), key=lambda r: r[0]):
        if r[0] <= t + FR and r[1] > t: t = r[1]
    if t < b - FR: BAD.append("the split %.2f-%.2f has no picture from %.2f on" % (a, b, t))
for r in REFS:
    if r[3] in ("code", "wall"): continue
    if not os.path.exists(r[3]): BAD.append("missing " + r[3]); continue
    if r[3].endswith(".png"): continue
    need = r[4] + (r[1] - r[0] - r[7].get("wait", 0)) * r[5]
    if need > D(r[3]) + .05: BAD.append("%s runs out: needs %.2f s, has %.2f" % (os.path.basename(r[3]), need, D(r[3])))
    if r[2] == "F" and r[1] - r[0] > 3: NOTE.append("%s fills the screen for %.1f s (1 to 2.5 is enough)" % (os.path.basename(r[3]), r[1] - r[0]))
if any(r[3] == "wall" for r in REFS) and not (WALL and len(WALL) == 5 and all(len(q) == 5 for q in WALL)): BAD.append("the wall needs five rows of five clips")
for m in MONT:
    f = P + "/assets/ref/" + m[1][1:] + ".mp4" if m[1][0] == "@" else K + m[1] + ".mp4"
    if not os.path.exists(f): BAD.append("missing " + f)
for b in BURNS:
    if not os.path.exists(BURN + b[1] + ".mp4"): BAD.append("missing burn " + b[1])
used = set(); at = lambda t: LAY[[m for m in CAM if m[0] - m[1] / 2 <= t + 1e-3][-1][2]][3]
for a, b, pl in CAP:
    used |= set(range(a, b + 1)); t = WORDS[a]["s"]; F_ = any(r[2] == "F" and r[0] <= t < r[1] for r in REFS) or MONT and MONT[0][0] <= n(t) < MEND; s = " ".join(q["w"] for q in WORDS[a:b + 1])
    near = any(m[1] and abs(m[0] - t) < .5 for m in CAM)
    if not F_ and not near and (pl == "S") != (at(t) == 1): BAD.append('"%s" (%.2f) is placed "%s" but the speaker is %s' % (s, t, pl, "in a split: use S" if at(t) == 1 else "full frame: use F"))
for h in HOT: used |= set(range(h[0][0], h[1][1] + 1))
used |= set((HOOK or {}).get("covers", ())); miss = [i for i, x in enumerate(WORDS) if i not in used and not x.get("gone")]
if miss: BAD.append("said but in no caption: " + ", ".join("%d %s" % (i, WORDS[i]["w"]) for i in miss[:20]))
if len(HOT) > 4: NOTE.append("%d hot lines: four at most" % len(HOT))
if len(BURNS) > 4: NOTE.append("%d burns: three or four at most" % len(BURNS))
if not LOOP: NOTE.append("no LOOP burn: the reel will not join its own start")
if NF > n(D(CUT)) and not PATCH: NOTE.append("the cut is shorter than NF: its last picture will be held")
full_s = sum(b - a for a, b in full) * FR; sp_s = sum(b - a for a, b in sp); print("%.2f s: speaker full frame %.0f %%, split %.0f %%, full-screen pictures %.0f %%" % (END, 100 * (1 - (full_s + sp_s) / END), 100 * sp_s / END, 100 * full_s / END)); print("clips used:", ", ".join(sorted({os.path.basename(r[3]).split(".")[0] for r in REFS} | {m[1] for m in MONT} | {c for q in (WALL or []) for c, _ in q})) or "none")
print("\n".join(["note: " + x for x in NOTE] + ["FIX:  " + x for x in BAD]) or "nothing to note"); print("plan:", "%d to fix" % len(BAD) if BAD else "ok"); sys.exit(bool(BAD))
