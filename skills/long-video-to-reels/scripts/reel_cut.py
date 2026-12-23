import json, math, os, re, sys
# reel_cut.py <work> <reel dir>
#
# Turns a list of kept word ranges into envelope-snapped cuts that never clip a word, with tightened pauses.
#   in:  <work>/words.jsonl, <work>/env.txt, <reel>/keep.json  {"keep": [[first_word, last_word(, start(, end))], ...]}
#        Ranges play in the order listed, so a reel may reorder lines. A third/fourth value pins a cut time
#        (source seconds) where the word timestamps are known to be off.
#        Lines from another recording: name it in "sources" and start its ranges with that name:
#          "sources": {"p2": {"work": "/path/to/its/work dir", "src": "/path/to/its video.mov"}},
#          "keep": [[985, 995], ..., ["p2", 313, 345]]
#        (ingest it first; its picture should be the same size and orientation as the main one).
#   out: <reel>/edl.json    frame segments for render_reel ([start, end] or [start, end, source number])
#        <reel>/words.json  every kept word on the reel timeline: [{"i", "w", "s", "e"}], for captions and beats
#        <reel>/cuts.json   reel times of every jump cut (auto punch-ins)
# "validation problems" must print 0. A clipped word ending is the most noticeable mistake a reel can have.
# Then retime.py re-times every word from the audio (the transcript stamps a word where the last one ended, so text
# would land before it is said). keep.json "retime": false skips it.
SP, RD = sys.argv[1], sys.argv[2]
KJ = json.load(open(f"{RD}/keep.json"))
FR = 1001 / 30000

GAP_MERGE = 30                # gaps under 0.30 s are inside a phrase
PAD_TAIL, PAD_LEAD = 0.24, 0.10   # reels: a little tighter than long-form (0.30 / 0.15), still after the full decay
MIN_SIL = 0.40                # pauses longer than this get shortened (long-form: 0.80)
END_HOLD = 0.35               # room after the last word (long-form holds 1 s for a fade; reels loop)
# keep.json "pace": {"pad_tail", "pad_lead", "min_sil"} tightens a reel that feels slow. Shorter tails also drop the
# inhale before the next line.
PACE = KJ.get("pace", {})
PAD_TAIL, PAD_LEAD, MIN_SIL = PACE.get("pad_tail", PAD_TAIL), PACE.get("pad_lead", PAD_LEAD), PACE.get("min_sil", MIN_SIL)


class Src:
    """one recording: its transcript, its loudness envelope and the speech phrases found in it"""
    def __init__(self, work, video=None, levels={}):
        self.work, self.video = work, video
        self.W = [json.loads(l) for l in open(f"{work}/words.jsonl") if l.strip()]
        RAW = self.RAW = [float(x) for x in open(f"{work}/env.txt")]
        n = self.n = len(RAW)
        self.end = n / 100 - 0.2
        # Levels are relative to this recording's own speech, so quiet and loud mics cut the same way: the reference is
        # the 90th percentile of the 10 ms envelope (loud speech). keep.json "levels": {"act": -44, "decay": -51} pins
        # them by hand (a source's own "levels" in "sources" does the same for that recording).
        srt = sorted(RAW)
        self.ACT = max(-60.0, min(-30.0, srt[int(0.9 * (n - 1))] - 20.0))      # clearly speaking
        self.ACT = levels.get("act", self.ACT)
        self.DECAY = levels.get("decay", self.ACT - 7.0)                       # the voice has faded into the room
        self.QUIET = self.ACT - 2.0                                            # a cut point must be at least this quiet
        ACT, DECAY = self.ACT, self.DECAY
        # ---------- speech phrases from the envelope ----------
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
        utts = [u for u in utts if u[1] - u[0] >= 7]
        core = [u[:] for u in utts]
        for k, u in enumerate(utts):
            lo = core[k - 1][1] if k > 0 else 0
            hi = core[k + 1][0] if k + 1 < len(core) else n
            while u[0] - 1 > lo and RAW[u[0] - 1] > DECAY: u[0] -= 1
            while u[1] < hi - 1 and RAW[u[1]] > DECAY: u[1] += 1
        self.U = [(a / 100, b / 100) for a, b in utts]

    def fr(self, t): return max(0, min(self.n - 1, int(round(t * 100))))
    def local_min(self, t0, t1): return min(range(self.fr(t0), self.fr(t1) + 1), key=lambda i: self.RAW[i]) / 100
    def utt_index_ending_after(self, t):
        for k, (a, b) in enumerate(self.U):
            if b > t: return k
        return len(self.U) - 1

    def dip_cut(self, j, horizon=0.5):
        """cut inside continuous speech after word j: first near-silent valley after the word's middle"""
        W, RAW, fr = self.W, self.RAW, self.fr
        t = W[j]["e"]
        if W[j]["w"].strip()[-1:] in ".?!":
            # a sentence-final word rings out with small dips in its tail, and cutting at the first dip clips the word.
            # Cut at the quietest point between the word's end and the next word instead.
            nxt = W[j + 1]["s"] if j + 1 < len(W) else t + horizon
            hi_ = fr(min(t + horizon, max(t + 0.1, nxt + 0.05)))
            return min(range(fr(t - 0.05), hi_ + 1), key=lambda i: RAW[i]) / 100
        lo = fr(max(W[j]["s"] + 0.5 * (W[j]["e"] - W[j]["s"]), t - 0.15)); hi = fr(t + horizon)
        peak = max(RAW[fr(W[j]["s"]):fr(t) + 1] or [RAW[fr(t)]])
        def valley(g):
            best = g
            for h in range(g, min(g + 15, hi)):
                if RAW[h] > RAW[g] + 8: break
                if RAW[h] < RAW[best]: best = h
            return best / 100
        for deep in (True, False):
            for g in range(lo + 1, hi):
                ok = RAW[g] <= self.QUIET if deep else RAW[g] <= peak - 9
                if ok and RAW[g] <= RAW[g - 1] and RAW[g] <= RAW[g + 1] and max(RAW[g + 1:g + 13]) >= RAW[g] + 6:
                    return valley(g)
        return min(range(lo, fr(t + 0.2)), key=lambda i: RAW[i]) / 100

    def dip_start(self, i):
        W, RAW, fr = self.W, self.RAW, self.fr
        mid = W[i]["s"] + 0.5 * (W[i]["e"] - W[i]["s"])
        lo, hi = fr(W[i]["s"] - 0.25), fr(min(mid, W[i]["s"] + 0.15))
        for deep in (True, False):
            c = [g for g in range(lo + 1, hi) if RAW[g] <= RAW[g - 1] and RAW[g] <= RAW[g + 1] and (RAW[g] <= self.QUIET if deep else True)]
            if c: return min(c[-3:], key=lambda g: RAW[g]) / 100
        return self.local_min(W[i]["s"] - 0.10, W[i]["s"] + 0.03)

    def keep_end(self, j):
        W, U = self.W, self.U
        t = W[j]["e"]
        final = W[j]["w"].strip()[-1:] in ".?!,"
        k = self.utt_index_ending_after(t - 0.03); a, b = U[k]
        if a > t - 0.05: k = max(0, k - 1); a, b = U[k]
        if b - t <= (0.65 if final else 0.35):
            nxt = U[k + 1][0] if k + 1 < len(U) else b + 5
            e_ = min(b + PAD_TAIL, b + (nxt - b) * 0.6)
            lo = min(max(b + 0.10, e_ - 0.05), e_)          # next phrase can start right after: keep the window non-empty
            return self.local_min(lo, max(lo, e_ + 0.02)), "pause"
        return self.dip_cut(j), "dip"

    def keep_start(self, i):
        t = self.W[i]["s"]
        k = self.utt_index_ending_after(t + 0.05); a, b = self.U[k]
        if a >= t - 0.10:
            prev = self.U[k - 1][1] if k > 0 else 0
            return max(a - PAD_LEAD, prev + (a - prev) * 0.4), "pause"
        return self.dip_start(i), "dip"


SRCS = {None: Src(SP, levels=KJ.get("levels", {}))}
for key, v in KJ.get("sources", {}).items():
    v = v if isinstance(v, dict) else {"work": v}
    video = v.get("src") or (json.load(open(f"{v['work']}/source.json"))["src"] if os.path.exists(f"{v['work']}/source.json") else None)
    if not video: raise SystemExit(f"source {key!r}: give its video as \"src\" (or a source.json in its work dir)")
    SRCS[key] = Src(os.path.expanduser(v["work"]), video, v.get("levels", {}))
EXTRA = [k for k in SRCS if k is not None]          # edl source numbers 1, 2, ... in this order

# every keep range as [source, first, last, pinned start, pinned end]
KEEP = []
for kk in KJ["keep"]:
    key = kk[0] if isinstance(kk[0], str) else None
    kk = list(kk[1:] if key else kk)
    KEEP.append([key] + kk + [None] * (4 - len(kk)))

# 0) fillers out, as long as the sentence still says the same thing.
#    "um" / "uh" / "er" / "hmm" inside a keep range are cut out, and so is the first copy of a stutter ("the, the
#    knowledge"). keep.json "fillers": false turns it off. A filler the recognizer turned into a real word ("uh until"
#    heard as "Intel") still needs a slice check by ear.
FILLERS = re.compile(r"^(um+|uh+|uhm|er+m?|hmm+|mm+)[,.]?$", re.I)
def _n(w): return re.sub(r"[^a-z0-9']", "", w.lower())
# only small words count as stutters: "very, very" and "really, really" are emphasis and stay
STUTTER = {"the", "a", "an", "i", "it", "to", "and", "that", "you", "we", "so", "is", "of", "in", "my", "this", "but", "if"}
dropped = []
if KJ.get("fillers", True):
    expanded = []
    for kk in KEEP:
        key, a, b = kk[0], kk[1], kk[2]
        W = SRCS[key].W
        out_i = [i for i in range(a, b + 1) if FILLERS.match(W[i]["w"].strip())
                 or (i < b and _n(W[i]["w"]) in STUTTER and _n(W[i]["w"]) == _n(W[i + 1]["w"]) and W[i]["w"].strip().endswith(",")
                     and W[i + 1]["s"] - W[i]["e"] < 0.6)]
        if (a in out_i and kk[3] is not None) or (b in out_i and kk[4] is not None):    # a pinned edge stays where it was set
            out_i = [i for i in out_i if not ((i == a and kk[3] is not None) or (i == b and kk[4] is not None))]
        if not out_i: expanded.append(kk); continue
        dropped += [f'{W[i]["w"].strip()}@{W[i]["s"]:.2f}' for i in out_i]
        runs_, cur = [], None
        for i in range(a, b + 1):
            if i in out_i:
                if cur: runs_.append(cur); cur = None
            elif cur is None: cur = [i, i]
            else: cur[1] = i
        if cur: runs_.append(cur)
        for k, (x, y) in enumerate(runs_):
            expanded.append([key, x, y, kk[3] if (k == 0 and x == a) else None, kk[4] if (k == len(runs_) - 1 and y == b) else None])
    KEEP = expanded

# 1) one segment per keep range (ranges that continue straight on are one piece)
MERGED = []
for kk in KEEP:
    if MERGED and kk[0] == MERGED[-1][0] and kk[1] == MERGED[-1][2] + 1 and MERGED[-1][4] is None and kk[3] is None:
        MERGED[-1][2] = kk[2]; MERGED[-1][4] = kk[4]
    else: MERGED.append(list(kk))
segs = []
for key, a, b, ps, pe in MERGED:
    S = SRCS[key]
    s_, sk = (ps, "manual") if ps is not None else S.keep_start(a)
    e_, ek = (pe, "manual") if pe is not None else S.keep_end(b)
    segs.append([s_, e_, sk, ek, key])

# 2) shorten pauses between phrases inside a segment (never inside a phrase)
tight = []
for s_, e_, sk, ek, key in segs:
    # phrases overlapping the segment, clipped to it: a segment that starts or ends on a dip cut sits inside a
    # phrase, and skipping that phrase would leave its following pause untouched
    inside = [(max(a, s_), min(b, e_)) for a, b in SRCS[key].U if b > s_ + 0.02 and a < e_ - 0.02]
    cur, ck = s_, sk
    for (a1, b1), (a2, b2) in zip(inside, inside[1:]):
        if a2 - b1 > MIN_SIL:
            tight.append([cur, b1 + PAD_TAIL, ck, "pause", key]); cur, ck = a2 - PAD_LEAD, "pause"
    tight.append([cur, e_, ck, ek, key])

# 3) frames: phrase ends round up, phrase starts round down. Pieces that sit back to back in the source
#    (a sliver of silence apart, same order) stay one continuous shot.
out = []
for s_, e_, sk, ek, key in tight:
    s2 = math.floor(s_ / FR) if sk == "pause" else round(s_ / FR)
    e2 = math.ceil(e_ / FR) if ek == "pause" else round(e_ / FR)
    if e2 - s2 < 4: continue
    if out and out[-1][4] == key and 0 <= s2 - out[-1][1] <= 6:
        out[-1][1] = max(out[-1][1], e2); out[-1][3] = ek; continue
    out.append([s2, e2, sk, ek, key])
# room after the last word, but only while the room stays quiet: a hold that runs into the next sentence leaks its
# first word. Stop 2 frames before the envelope rises past the decay level.
L = SRCS[out[-1][4]]
hold = 0
while hold < round(END_HOLD / FR) and out[-1][1] + hold + 3 < int(L.end / FR):
    t_ = (out[-1][1] + hold + 1) * FR
    if max(L.RAW[L.fr(t_):L.fr(t_ + 2 * FR) + 1]) > L.DECAY + 4: break
    hold += 1
out[-1][1] += hold

# 4) validate every cut against the waveform
problems = []
for k, (s2, e2, sk, ek, key) in enumerate(out):
    S = SRCS[key]
    def lvl(t0, t1): return max(S.RAW[S.fr(t0):max(S.fr(t0) + 1, S.fr(t1))])
    def inside_phrase(t): return any(a + 0.02 < t < b - 0.02 for a, b in S.U)
    te, ts = e2 * FR, s2 * FR
    tag = f"[{key}] " if key else ""
    if k < len(out) - 1 and ek == "pause" and (inside_phrase(te) or lvl(te - 0.04, te) > S.QUIET):
        problems.append(f"seg{k} {tag}END   {int(te // 60)}:{te % 60:05.2f} {lvl(te - .04, te):5.0f} dB inside={inside_phrase(te)}")
    if sk == "pause" and (inside_phrase(ts) or lvl(ts, ts + 0.04) > S.QUIET):
        problems.append(f"seg{k} {tag}START {int(ts // 60)}:{ts % 60:05.2f} {lvl(ts, ts + .04):5.0f} dB inside={inside_phrase(ts)}")

# 5) the reel timeline: every kept word with its reel time
cum, c = [], 0
for s2, e2, *_ in out: cum.append(c); c += e2 - s2
total = c * FR
kept = [(kk[0], i) for kk in MERGED for i in range(kk[1], kk[2] + 1)]
firsts = {(kk[0], kk[1]) for kk in MERGED}       # a range's first word may be stamped early, before a pinned start
words, missing = [], []
for key, i in kept:
    W = SRCS[key].W
    hit = None
    for (s2, e2, _, _, k2), c0 in zip(out, cum):
        if k2 != key: continue
        a_, b_ = s2 * FR, e2 * FR
        # SpeechTranscriber folds a pause into the next word's start, so a word can "start" before the shot
        # that holds it: if most of it lies inside the shot, it starts at the shot's first frame
        if a_ - 0.05 <= W[i]["s"] < b_ or (W[i]["s"] < a_ < W[i]["e"] - 0.08) or ((key, i) in firsts and W[i]["s"] < a_ < W[i]["e"] + 0.4):
            hit = c0 * FR + max(0.0, W[i]["s"] - a_); seg_end = c0 * FR + (e2 - s2) * FR; break
    if hit is None: missing.append(f"{key}:{i}" if key else i); continue
    words.append(dict(i=i, w=W[i]["w"].strip(), s=round(hit, 3), e=round(min(seg_end, hit + (W[i]["e"] - W[i]["s"])), 3)))
    if key: words[-1]["src"] = key
cuts = [round(c0 * FR, 3) for c0 in cum[1:]]
# soft cuts: a short forward jump inside a sentence (a trimmed pause or a removed filler). The camera doesn't punch
# on these (punches on tiny trims read as choppy); reelkit skips them in auto_punch.
soft = []
for k in range(1, len(out)):
    if out[k][4] != out[k - 1][4]: continue
    gap = (out[k][0] - out[k - 1][1]) * FR
    before = [w for w in words if w["s"] < cuts[k - 1] - 0.02]
    if 0 <= gap < 2.5 and before and before[-1]["w"][-1:] not in ".?!": soft.append(cuts[k - 1])

edl = {"frame": [1001, 30000], "segments": [[s, e] + ([EXTRA.index(key) + 1] if key else []) for s, e, _, _, key in out],
       "kinds": [[a, b] for _, _, a, b, _ in out]}
if EXTRA: edl["sources"] = [SRCS[k].video for k in EXTRA]
json.dump(edl, open(f"{RD}/edl.json", "w"))
json.dump(words, open(f"{RD}/words.json", "w"), indent=0)
json.dump({"total": round(total, 3), "cuts": cuts, "soft": soft}, open(f"{RD}/cuts.json", "w"))

FILL = re.compile(r"^(um|uh|uhm|hmm)[,.]?$", re.I)
fillers = [f"{w['w']}@{w['s']:.2f}" for w in words if FILL.match(w["w"])]
fillers += [f"you know@{a['s']:.2f}" for a, b in zip(words, words[1:]) if a["w"].lower() == "you" and b["w"].lower().startswith("know,")]
print(f"segments {len(out)}  reel length {total:.2f}s  jump cuts {len(cuts)} ({len(soft)} soft)  words {len(words)}"
      + (f"  sources {1 + len(EXTRA)}" if EXTRA else "") + f"  levels act {SRCS[None].ACT:.0f} / decay {SRCS[None].DECAY:.0f} dB")
if dropped: print("fillers cut out:", ", ".join(dropped))
print("validation problems:", len(problems))
for p in problems: print("  ", p)
dips = [(k, ek, sk) for k, (s2, e2, sk, ek, _) in enumerate(out) if ek == "dip" or sk == "dip"]
if dips:
    print("cuts inside continuous speech (word timestamps drift here; qa.py's re-transcription is the real check):")
    for k, ek, sk in dips:
        s2, e2 = out[k][0] * FR, out[k][1] * FR
        if sk == "dip": print(f"   seg{k} START {s2:.2f}  (pin with a 3rd value)")
        if ek == "dip": print(f"   seg{k} END   {e2:.2f}  (pin with a 4th value)")
if missing: print("words outside every segment (timestamps off? pin a cut):", missing[:20])
if fillers: print("fillers still in the reel:", ", ".join(fillers))
if total > 90: print("WARNING: over 90 s. Reels and TikToks land best at 25-60 s.")
print(" ".join(w["w"] for w in words))

# 6) re-time the words from the audio itself
if KJ.get("retime", True) and os.environ.get("REELS_RETIME", "1") != "0":
    import retime
    retime.run(RD, [(s2, e2, SRCS[key]) for s2, e2, _, _, key in out], words)
