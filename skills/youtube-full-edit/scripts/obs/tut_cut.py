"""tut_cut.py <work>: the tutorial's cut list (minimal edit). Writes <work>/cuts.json.

Needs <work>/tutorial.json (config.py), the transcript and env.txt. Rules: keep everything that is said except false
starts and fumbles, trim dead air, and turn long waits where the screen is busy (agents writing, pages loading) into short
fast-forwards with a speed badge instead of cutting them out. Cuts land on the loudness envelope, with room
after each phrase so no word ending is clipped.
"""
import json, subprocess, sys
from config import load, load_words, FFMPEG

W = sys.argv[1]
CFG = load(W)
FR = 1 / 30                                    # OBS records at exactly 30 fps
ws = load_words(W)
E = [float(x) for x in open(f"{W}/env.txt")]   # 10 ms RMS, dBFS

def screen_motion():
    """changed pixels per 0.5 s in the app window (at 160 x 100), so a wait is only sped up when something is happening"""
    x, y, w, h = CFG["app"]
    raw = subprocess.run([FFMPEG, "-nostdin", "-v", "error", "-i", CFG["source"], "-vf", f"crop={w}:{h}:{x}:{y},fps=2,scale=160:100,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    n = 16000; fr = [raw[k:k + n] for k in range(0, len(raw) - n + 1, n)]
    return [0] + [sum(abs(p - q) > 12 for p, q in zip(a, b)) for a, b in zip(fr, fr[1:])]

if not __import__("os").path.exists(f"{W}/motion.txt"):
    open(f"{W}/motion.txt", "w").write("\n".join(map(str, screen_motion())))
M = [int(x) for x in open(f"{W}/motion.txt")]
SRC_END = len(E) / 100
ACT, DECAY = -44.0, -50.0
PAD_TAIL, PAD_LEAD = 0.30, 0.15

REMOVE = CFG["remove"]                         # word ranges that come out, inclusive
CLIP = CFG["open"]                             # a hand-cut opening: [start, end, speed]
CLIP_END = CLIP[-1][1] if CLIP else 0.0
PRIVATE = CFG["private"]                       # source ranges never shown, not even fast-forwarded

gone = set(i for a, b in REMOVE for i in range(a, b + 1))
keep = [i for i in range(len(ws)) if i not in gone and ws[i]["s"] >= CLIP_END - 0.05]

def env(t): return E[min(len(E) - 1, max(0, int(t * 100)))]

def end_of(t, limit):
    """where the voice after t has decayed into the room (+ tail), never past limit"""
    k = int(t * 100)
    while k < min(len(E) - 15, int(limit * 100)):
        if all(E[j] < DECAY for j in range(k, k + 15)): break
        k += 1
    return min(limit, k / 100 + PAD_TAIL)

def valley(a, b):
    """the quietest 30 ms point between a and b: where to cut when a removed word runs straight into a kept one"""
    k0 = int(a * 100); k1 = max(k0 + 1, int(b * 100))
    return min(range(k0, k1), key=lambda k: sum(E[max(0, k - 1):k + 2])) / 100

def start_of(t, floor):
    k = int(t * 100)
    while k > max(0, int(floor * 100)) and E[k - 1] > DECAY: k -= 1
    return max(floor, k / 100 - PAD_LEAD)

# phrases: kept words that run together (gap under 0.9 s and no removed word between them)
phrases, cur = [], [keep[0]]
for a, b in zip(keep, keep[1:]):
    if b != a + 1 or ws[b]["s"] - ws[a]["e"] > 0.9: phrases.append(cur); cur = [b]
    else: cur.append(b)
phrases.append(cur)
spans = []
for k, p in enumerate(phrases):
    prev_end = spans[-1][1] if spans else CLIP_END
    nxt = ws[phrases[k + 1][0]]["s"] if k + 1 < len(phrases) else SRC_END
    a, z = p[0], p[-1]
    # a removed word within 0.6 s: cut in the dip between the two words, not where the voice fades (it runs on).
    # Word starts run early, so the dip can sit up to ~0.4 s after a timestamp; the quietest 30 ms finds it.
    if a - 1 in gone and ws[a]["s"] - ws[a - 1]["e"] < 0.6:
        s = max(prev_end, CLIP_END, valley(max(ws[a - 1]["s"], ws[a]["s"] - 0.45), ws[a]["s"] + 0.35))
    else:
        s = start_of(ws[a]["s"], max(prev_end, CLIP_END, ws[a - 1]["e"] if a - 1 in gone else 0))
    if z + 1 in gone and ws[z + 1]["s"] - ws[z]["e"] < 0.6:
        e = min(nxt - 0.05, valley(ws[z]["e"] - 0.03, min(ws[z + 1]["e"], ws[z]["e"] + 0.45)))
    else:
        e = end_of(ws[z]["e"], min(nxt, ws[z + 1]["s"] if z + 1 in gone else nxt) - 0.05)
    spans.append([s, e])

def motion(a, b):
    xs = M[int(a * 2):int(b * 2) + 1]
    return sum(xs) / max(1, len(xs))

def private(a, b): return any(a < pe and b > ps for ps, pe in PRIVATE)

segs = [dict(s=a, e=b, speed=sp) for a, b, sp in CLIP]
if CLIP: segs.append(dict(s=CLIP_END, e=spans[0][0], speed=1))
else: segs.append(dict(s=spans[0][0], e=spans[0][0] + FR, speed=1))      # no opening: start on the first word
lapses = 0
for k, (s, e) in enumerate(spans):
    if segs[-1]["speed"] == 1 and segs[-1]["e"] >= s - 0.01: segs[-1]["e"] = e     # runs on: extend
    else: segs.append(dict(s=s, e=e, speed=1))
    if k + 1 == len(spans): break
    g0, g1 = e, spans[k + 1][0]
    g = g1 - g0
    if g <= 1.0:
        segs[-1]["e"] = g1                                       # a short breath stays
    elif g > 5.0 and motion(g0, g1) > 25 and not private(g0, g1):
        out = min(4.0, max(1.2, g / 8)) if g <= 60 else min(5.0, max(2.5, g / 30))
        sp = max(2, round(g / out))
        segs.append(dict(s=g0, e=g1, speed=sp, lapse=True)); lapses += 1

# nothing private on screen: a kept segment stops where a private range starts (and starts after it ends)
for sg in segs:
    for ps, pe in PRIVATE:
        if sg["s"] < ps < sg["e"]: sg["e"] = ps - 0.5
        if sg["s"] < pe < sg["e"]: sg["s"] = pe
# frame-snap, drop slivers
for s in segs:
    s["s"], s["e"] = round(round(s["s"] / FR) * FR, 4), round(round(s["e"] / FR) * FR, 4)
segs = [s for s in segs if s["e"] - s["s"] >= 2 * FR]
total = sum((s["e"] - s["s"]) / s["speed"] for s in segs)
json.dump(dict(fps=30, segments=segs, total=round(total, 3)), open(f"{W}/cuts.json", "w"), indent=1)

# validation: no kept word may be cut, and no cut may land on speech
problems = []
for i in keep:
    w = ws[i]
    s0 = w["s"] + 0.4 * (w["e"] - w["s"]) if i - 1 in gone else w["s"]     # word starts run early next to a cut
    if not any(s["s"] - 0.02 <= s0 and w["e"] <= s["e"] + 0.02 and s["speed"] == 1 for s in segs):
        problems.append(f"word {i} {w['w'].strip()!r} @{w['s']:.2f} not fully inside a real-time segment")
for i in sorted(gone):
    m = (ws[i]["s"] + ws[i]["e"]) / 2
    if any(s["s"] <= m <= s["e"] and s["speed"] == 1 for s in segs):
        problems.append(f"removed word {i} {ws[i]['w'].strip()!r} @{ws[i]['s']:.2f} is still audible")
for a, b in zip(segs, segs[1:]):
    if a["e"] < b["s"] - 0.01 and a["speed"] == 1 and env(a["e"] - 0.02) > ACT:
        problems.append(f"cut at {a['e']:.2f} lands on sound ({env(a['e'] - 0.02):.1f} dB)")
print(f"{len(segs)} segments, {lapses} fast-forwards, edit {int(total // 60)}:{total % 60:04.1f} (from {int(SRC_END // 60)}:{SRC_END % 60:04.1f})")
print("problems:", len(problems))
for p in problems[:20]: print("  ", p)
