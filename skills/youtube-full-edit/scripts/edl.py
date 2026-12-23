"""edl.py <work>: the cut list. Reads <work>/keep.json, the transcript and env.txt; writes <work>/edl.json.

keep.json lists the word ranges you keep, inclusive, in final order (number the words of the transcript first):

    {"keep": [[0, 41], [55, 118], [131, 164, null, 61.20], [172, 240, 63.05]]}

A third or fourth value pins a range's start or end (source seconds) where the timestamps are off. Optional keys:
"min_sil" (0.80: pauses longer than this get shortened), "pad_tail" (0.30: room after the voice has decayed),
"pad_lead" (0.15: room before speech), "act" / "decay" / "dip" (dBFS thresholds, set from the room tone by default).

Speech comes from the loudness envelope, not from the timestamps: word times only say WHICH words. The last lines report
every cut that lands inside speech. That number must be 0.
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import load_words
SP = sys.argv[1]
W = load_words(SP)
E = [float(x) for x in open(f'{SP}/env.txt') if x.strip()]
FR = 1001/30000
CFG = json.load(open(f'{SP}/keep.json'))
KEEP = CFG["keep"]
for k in KEEP:
    if not (0 <= k[0] <= k[1] < len(W)): sys.exit(f"keep range {k} is outside the transcript (0 to {len(W) - 1})")

# ---------- speech phrases from the true envelope (word timestamps only say WHICH words) ----------
RAW = E[:]
n = len(RAW)
floor = sorted(RAW)[len(RAW) // 20]                    # the room: 5th percentile of the envelope
# clearly speaking / voice has faded into the room / quiet enough to cut inside a phrase. The fixed numbers suit a clean
# close mic (room at about -54 dB or lower); a louder room lifts all three.
ACT = CFG.get("act", max(-44.0, floor + 10))
DECAY = CFG.get("decay", max(-51.0, floor + 3))
DIP = CFG.get("dip", max(-46.0, floor + 8))
GAP_MERGE = 30                                          # gaps under 0.30 s are inside a phrase (stop consonants, quick breaths)
PAD_TAIL, PAD_LEAD = CFG.get("pad_tail", 0.30), CFG.get("pad_lead", 0.15)
MIN_SIL = CFG.get("min_sil", 0.80)                      # only pauses longer than this get shortened

runs, i = [], 0
while i < n:
    if RAW[i] > ACT:
        j = i
        while j < n and RAW[j] > ACT: j += 1
        runs.append([i, j]); i = j
    else: i += 1
utts = []
for r in runs:
    if utts and r[0] - utts[-1][1] < GAP_MERGE: utts[-1][1] = r[1]
    else: utts.append(list(r))
utts = [u for u in utts if u[1] - u[0] >= 7]          # drop clicks / taps
core = [u[:] for u in utts]
for k, u in enumerate(utts):                          # widen into the onset / decay tails
    lo = core[k-1][1] if k > 0 else 0
    hi = core[k+1][0] if k + 1 < len(core) else n
    while u[0] - 1 > lo and RAW[u[0] - 1] > DECAY: u[0] -= 1
    while u[1] < hi - 1 and RAW[u[1]] > DECAY: u[1] += 1
U = [(a / 100, b / 100) for a, b in utts]

def fr(t): return int(round(t * 100))
def local_min(t0, t1):
    a = min(fr(t0), n - 1); b = min(max(a, fr(t1)), n - 1)
    return min(range(a, b + 1), key=lambda i: RAW[i]) / 100
def utt_index_ending_after(t):
    for k, (a, b) in enumerate(U):
        if b > t: return k
    return len(U) - 1
def dip_cut(j, horizon=0.5):
    """Cut inside continuous speech after word j. Search from the middle of the word (timestamps run
    early or late by ~0.1s) for the first valley where the voice is near silence (DIP or lower) right
    before a new sound; syllable dips inside a word never get that quiet. Relative valleys only
    when there is no real gap."""
    t = W[j]['e']
    lo = fr(max(W[j]['s'] + 0.5 * (W[j]['e'] - W[j]['s']), t - 0.15))
    hi = fr(t + horizon)
    peak = max(RAW[fr(W[j]['s']):fr(t) + 1])
    def valley(g):
        best = g
        for h in range(g, min(g + 15, hi)):
            if RAW[h] > RAW[g] + 8: break
            if RAW[h] < RAW[best]: best = h
        return best / 100
    for deep in (True, False):
        for g in range(lo + 1, hi):
            ok = RAW[g] <= DIP if deep else RAW[g] <= peak - 9
            if ok and RAW[g] <= RAW[g - 1] and RAW[g] <= RAW[g + 1] and max(RAW[g + 1:g + 13]) >= RAW[g] + 6:
                return valley(g)
    return min(range(lo, fr(t + 0.2)), key=lambda i: RAW[i]) / 100

def dip_start(i):
    """Start inside continuous speech at word i: the last near-silent valley before the word's middle."""
    mid = W[i]['s'] + 0.5 * (W[i]['e'] - W[i]['s'])
    lo, hi = fr(W[i]['s'] - 0.25), fr(min(mid, W[i]['s'] + 0.15))
    for deep in (True, False):
        cands = [g for g in range(lo + 1, hi) if RAW[g] <= RAW[g - 1] and RAW[g] <= RAW[g + 1]
                 and (RAW[g] <= DIP if deep else True)]
        if cands: return min(cands[-3:], key=lambda g: RAW[g]) / 100
    return local_min(W[i]['s'] - 0.10, W[i]['s'] + 0.03)

def keep_end(j):
    """(time, kind) for the end of a kept range finishing on word j."""
    t = W[j]['e']
    final = W[j]['w'].strip()[-1:] in '.?!,'
    k = utt_index_ending_after(t - 0.03)
    a, b = U[k]
    if a > t - 0.05:                                  # word end fell in a pause: phrase ended before it
        k = max(0, k - 1); a, b = U[k]
    remaining = b - t
    if remaining <= (0.65 if final else 0.35):
        nxt = U[k + 1][0] if k + 1 < len(U) else b + 5
        e_ = min(b + PAD_TAIL, b + (nxt - b) * 0.6)
        return local_min(max(b + 0.12, e_ - 0.06), e_ + 0.02), "pause"   # land on the quietest frame
    return dip_cut(j), "dip"

def keep_start(i):
    t = W[i]['s']
    k = utt_index_ending_after(t + 0.05)
    a, b = U[k]
    if a >= t - 0.10:                                 # this word opens the phrase
        prev = U[k - 1][1] if k > 0 else 0
        return max(a - PAD_LEAD, prev + (a - prev) * 0.4), "pause"
    return dip_start(i), "dip"

# 1) rough segments from the keep list (manual overrides win). Ranges that continue straight on
#    (nothing dropped between them) are one piece: there's nothing to cut there.
MERGED = []
for kk in KEEP:
    kk = list(kk) + [None] * (4 - len(kk))
    if MERGED and kk[0] == MERGED[-1][1] + 1 and MERGED[-1][3] is None and kk[2] is None:
        MERGED[-1][1] = kk[1]; MERGED[-1][3] = kk[3]
    else:
        MERGED.append(kk)
segs = []
for kk in MERGED:
    s_, sk = (kk[2], "manual") if len(kk) > 2 and kk[2] is not None else keep_start(kk[0])
    e_, ek = (kk[3], "manual") if len(kk) > 3 and kk[3] is not None else keep_end(kk[1])
    segs.append([s_, e_, sk, ek])

# 2) shorten long pauses between phrases inside a segment (never inside a phrase)
tight = []
for s_, e_, sk, ek in segs:
    inside = [(a, b) for a, b in U if a >= s_ - 0.02 and b <= e_ + 0.02]
    cur, ck = s_, sk
    for (a1, b1), (a2, b2) in zip(inside, inside[1:]):
        if a2 - b1 > MIN_SIL:
            tight.append([cur, b1 + PAD_TAIL, ck, "pause"]); cur, ck = a2 - PAD_LEAD, "pause"
    tight.append([cur, e_, ck, ek])

# 3) snap to frames: phrase ends round UP, phrase starts round DOWN, so a cut never eats speech
out = []
for s_, e_, sk, ek in tight:
    s2 = math.floor(s_ / FR) if sk == "pause" else round(s_ / FR)
    e2 = math.ceil(e_ / FR) if ek == "pause" else round(e_ / FR)
    if e2 - s2 < 4: continue
    # overlapping, or only a sliver of silence apart in the source: one continuous shot, no jump cut
    if out and s2 >= out[-1][0] and s2 - out[-1][1] <= 9:
        out[-1][1] = max(out[-1][1], e2); out[-1][3] = ek; continue
    out.append([s2, e2, sk, ek])

# let the final shot breathe for up to a second so the fade-out lands after the last word
out[-1][1] = min(out[-1][1] + round(1.0 / FR), int(n / 100 / FR) - 1)

# 4) validate every cut against the waveform: a cut must not land inside a spoken phrase,
#    and phrase-type cuts must sit where the voice has clearly stopped (above DIP means voice or breath)
def lvl(t0, t1): return max(RAW[fr(t0):max(fr(t0) + 1, fr(t1))])
def inside_phrase(t): return any(a + 0.02 < t < b - 0.02 for a, b in U)
problems = []
for k, (s2, e2, sk, ek) in enumerate(out[:-1]):
    te, ts = e2 * FR, s2 * FR
    if ek == "pause" and (inside_phrase(te) or lvl(te - 0.04, te) > DIP):
        problems.append(f"seg{k} END   {int(te//60)}:{te%60:05.2f} {lvl(te-0.04,te):5.0f} dB inside={inside_phrase(te)}")
    if sk == "pause" and (inside_phrase(ts) or lvl(ts, ts + 0.04) > DIP):
        problems.append(f"seg{k} START {int(ts//60)}:{ts%60:05.2f} {lvl(ts,ts+0.04):5.0f} dB inside={inside_phrase(ts)}")

total = sum(e - s for s, e, _, _ in out) * FR
json.dump({"frame": [1001, 30000], "segments": [[s, e] for s, e, _, _ in out],
           "kinds": [[a, b] for _, _, a, b in out]}, open(f'{SP}/edl.json', 'w'))
kinds = [ek for _, _, _, ek in out[:-1]]
print(f"room {floor:.0f} dB, speech above {ACT:.0f}, faded below {DECAY:.0f}")
print("segments", len(out), "edited length", f"{int(total//60)}:{total%60:04.1f}",
      "| ends: pause", kinds.count("pause"), "dip", kinds.count("dip"), "manual", kinds.count("manual"))
print("validation problems:", len(problems))
gaps = [e2 * FR - max(b for a, b in U if b <= e2 * FR + 0.02) for s2, e2, sk, ek in out[:-1] if ek == "pause"]
if gaps: print("room kept after each phrase: median %.2fs, min %.2fs" % (sorted(gaps)[len(gaps)//2], min(gaps)))
for k, (s2, e2, sk, ek) in enumerate(out[:-1]):
    if ek == "dip" or sk == "dip":
        te, ts = e2 * FR, s2 * FR
        wb = [W[i]['w'].strip() for i in range(len(W)) if te - 0.9 < W[i]['e'] <= te + 0.05][-3:]
        wa = [W[i]['w'].strip() for i in range(len(W)) if ts - 0.05 <= W[i]['s'] < ts + 0.9][:3]
        print(f"  dip seg{k:3} end={ek:6} start-of-next={out[k+1][2]:6} | ...{' '.join(wb)} || {' '.join([W[i]['w'].strip() for i in range(len(W)) if out[k+1][0]*FR - 0.05 <= W[i]['s'] < out[k+1][0]*FR + 0.9][:3])}...")
for p in problems[:30]: print("  ", p)
