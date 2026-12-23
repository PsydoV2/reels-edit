import json, os, re, sys
from types import SimpleNamespace
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import load_words
# timeline.load(<work>): maps source words to the edited timeline.
# Needs the transcript, <work>/keep.json and <work>/edl.json (edl.py).
FR = 1001 / 30000

def load(SP):
    KEEP = json.load(open(f'{SP}/keep.json'))["keep"]
    W = load_words(SP)
    segs = json.load(open(f'{SP}/edl.json'))['segments']
    cum, c = [], 0
    for s, e in segs: cum.append(c); c += e - s
    total = c * FR
    by_src = sorted(zip(segs, cum), key=lambda x: x[0][0])
    def to_edit(t):
        for (s, e), c0 in by_src:
            if s * FR <= t <= e * FR: return c0 * FR + (t - s * FR)
        for (s, e), c0 in by_src:
            if s * FR > t: return c0 * FR
        return total
    kept = [i for k in KEEP for i in range(k[0], k[1] + 1)]
    norm = lambda w: re.sub(r"[^a-z0-9%$']", "", w.lower())
    kw = [norm(W[i]['w']) for i in kept]
    def find(phrase, after=0):
        p = [norm(x) for x in phrase.split()]
        for k in range(len(kw) - len(p) + 1):
            if kw[k:k + len(p)] == p and kept[k] >= after: return kept[k]
        raise SystemExit(f"phrase not found: {phrase}")
    heard = lambda i: to_edit(W[i]['s'])
    return SimpleNamespace(KEEP=KEEP, W=W, segs=segs, total=total, to_edit=to_edit, kept=kept, find=find, heard=heard,
                           cut_times=[c0 * FR for c0 in cum[1:]])
