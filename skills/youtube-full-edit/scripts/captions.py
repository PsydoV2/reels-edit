"""captions.py <work> <out.srt>: the captions file for the edit, and the chapter times.

Optional <work>/captions.json fixes what the transcriber got wrong and names the chapters:

    {"fix":      {"2": "two", "1st": "first"},                    single words
     "phrases":  [["bean box", "BeanBox ''"]],                  same number of tokens on both sides; '' drops one
     "chapters": [[0, "Start"], [87, "Picking the beans"]]}         [word index, name]
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from timeline import load
SP, OUT = sys.argv[1], sys.argv[2]
cfg = json.load(open(f"{SP}/captions.json")) if os.path.exists(f"{SP}/captions.json") else {}
FIX, PH, CHAPTERS = cfg.get("fix", {}), cfg.get("phrases", []), cfg.get("chapters", [])
tm = load(SP)
KEEP, W, TOTAL, to_edit = tm.KEEP, tm.W, tm.total, tm.to_edit

# word list in edited order, with spoken-number and name fixes for captions
words = []
for k in KEEP:
    for i in range(k[0], k[1] + 1):
        w = W[i]['w'].strip()
        core = re.sub(r"[.,?!]+$", "", w); punct = w[len(core):]
        if core in FIX: w = FIX[core] + punct
        words.append([w, to_edit(W[i]['s']), to_edit(W[i]['e']), i])
# a word's start can absorb a pause; never let it start before the previous word ends
for a, b in zip(words, words[1:]):
    b[1] = max(b[1], a[2] - 0.3) if b[1] < a[2] - 0.3 else b[1]
# phrase fixes, token-aligned so timings stay attached ("" drops a token)
for pat, rep in PH:
    p = pat.split(' '); r = [x if x != "''" else "" for x in rep.split(' ')]
    if len(p) != len(r): sys.exit(f"captions.json: {pat!r} and {rep!r} need the same number of tokens")
    for k in range(len(words) - len(p) + 1):
        if [re.sub(r"[.,?!]+$", "", w[0]) for w in words[k:k+len(p)]] == [re.sub(r"[.,?!]+$", "", x) for x in p]:
            tail = words[k+len(p)-1][0][len(re.sub(r"[.,?!]+$", "", words[k+len(p)-1][0])):]
            for j, x in enumerate(r): words[k+j][0] = x
            last = max(j for j, x in enumerate(r) if x)
            if tail and not re.search(r"[.,?!]$", words[k+last][0]): words[k+last][0] += tail
for k in range(len(words) - 1):
    if words[k][0] == "": words[k+1][1] = min(words[k+1][1], words[k][1])
words = [w for w in words if w[0]]
if words[0][0][0].islower(): words[0][0] = words[0][0].capitalize()

# cues: up to 2 lines x 42 chars, break at sentence ends, pauses, or 5s
cues = []; cur = []
def flush():
    if cur: cues.append(list(cur)); cur.clear()
for k, w in enumerate(words):
    if cur:
        text = ' '.join(x[0] for x in cur + [w])
        if len(text) > 80 or w[1] - cur[0][1] > 5.0 or w[1] - cur[-1][2] > 0.7: flush()
    cur.append(w)
    n = len(' '.join(x[0] for x in cur))
    if (re.search(r"[.?!]$", w[0]) and n > 25) or (w[0].endswith(',') and n > 50): flush()
flush()
def lines(ws):
    t = ' '.join(x[0] for x in ws)
    if len(t) <= 42: return t
    best = min(range(1, len(ws)), key=lambda j: abs(len(' '.join(x[0] for x in ws[:j])) - len(t)/2))
    return ' '.join(x[0] for x in ws[:best]) + '\n' + ' '.join(x[0] for x in ws[best:])
def ts(t):
    t = max(0, t); h = int(t//3600); m = int(t%3600//60); s = t%60
    return f"{h:02d}:{m:02d}:{int(s):02d},{int(round((s-int(s))*1000)):03d}".replace(",1000", ",999")
with open(OUT, 'w') as f:
    for n, cu in enumerate(cues, 1):
        start = cu[0][1]
        nxt = cues[n][0][1] if n < len(cues) else TOTAL
        end = min(max(cu[-1][2] + 0.25, start + 0.8), nxt)
        f.write(f"{n}\n{ts(start)} --> {ts(end)}\n{lines(cu)}\n\n")
print("cues:", len(cues), "runtime", f"{int(TOTAL//60)}:{TOTAL%60:04.1f}")

# chapters (word index -> edited time)
pos = {w[3]: w[1] for w in words}
for idx, name in CHAPTERS:
    t = pos.get(idx)
    if t is None: print(f"  chapter {name!r}: word {idx} was cut")
    else: print(f"{int(t//60)}:{int(t%60):02d}  {name}")
