"""flow_srt.py <out.srt> <words.json> [offset <words.json> ...] [--fix fix.json]: captions from reel_cut.py's words.json files.

One file, or an intro and a body: `flow_srt.py out.srt intro/words.json 34.2 body/words.json` starts the body at 34.2 s
(the intro's length). fix.json corrects what the transcriber heard:

    {"words": {"2nd": "second", "late": "latte"}, "phrases": [["flat wide", ["flat", "white"]]]}

A phrase fix may change the number of words; the time is shared out and the last word keeps its punctuation.
"""
import json, re, sys

a = sys.argv[1:]
fix = {}
if "--fix" in a: k = a.index("--fix"); fix = json.load(open(a[k + 1])); del a[k:k + 2]
if len(a) < 2: sys.exit(__doc__)
out, parts, off = a[0], [], 0.0
for x in a[1:]:
    try: off = float(x)
    except ValueError: parts.append((off, json.load(open(x))))
WORD = {k.lower(): v for k, v in fix.get("words", {}).items()}
SEQ = [(p, r if isinstance(r, list) else r.split()) for p, r in fix.get("phrases", [])]


def merge(words):
    """multi-word fixes on the word stream (so a fix that spans two cues still lands); keeps the last word's punctuation"""
    out, i = [], 0
    norm = lambda w: re.sub(r"[^\w$']", "", w).lower()
    while i < len(words):
        for pat, rep in SEQ:
            p = pat.split()
            if [norm(x[0]) for x in words[i:i + len(p)]] == [norm(x) for x in p]:
                last = words[i + len(p) - 1]
                tail = re.sub(r"^.*?([.,?!]*)$", r"\1", last[0])
                n = len(rep); s0, e1 = words[i][1], last[2]
                for j, r in enumerate(rep):
                    out.append((r + (tail if j == n - 1 else ""), s0 + (e1 - s0) * j / n, s0 + (e1 - s0) * (j + 1) / n))
                i += len(p); break
        else:
            if out and norm(words[i][0]) == "inch" and re.fullmatch(r"\d+", out[-1][0]):   # 56 inch -> 56-inch
                out[-1] = (out[-1][0] + "-" + words[i][0], out[-1][1], words[i][2]); i += 1; continue
            out.append(words[i]); i += 1
    return out


def fix_word(w):
    core = re.sub(r"[^\w']", "", w)
    rep = WORD.get(core.lower())
    return w.replace(core, rep) if rep else w


words = [(x["w"], x["s"] + o, x["e"] + o) for o, ws in parts for x in ws]
words = merge([(fix_word(w), s, e) for w, s, e in words])

cues, cur = [], []
for w, s, e in words:
    if cur and (s - cur[-1][2] > 1.2 or len(" ".join(x[0] for x in cur + [(w, 0, 0)])) > 42 or e - cur[0][1] > 4.5):
        cues.append(cur); cur = []
    cur.append((w, s, e))
    if re.search(r"[.?!]$", w) and len(" ".join(x[0] for x in cur)) > 12:
        cues.append(cur); cur = []
if cur: cues.append(cur)


def ts(t):
    t = max(0.0, t); h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s - int(s)) * 1000)) % 1000:03d}"


lines = []
for i, c in enumerate(cues):
    txt = " ".join(x[0] for x in c)
    if i == 0 or re.search(r"[.?!]$", cues[i - 1][-1][0]): txt = txt[:1].upper() + txt[1:]
    end = min(c[-1][2] + .25, cues[i + 1][0][1] - .02) if i + 1 < len(cues) else c[-1][2] + .5
    lines.append(f"{i + 1}\n{ts(c[0][1])} --> {ts(end)}\n{txt}\n")
open(out, "w").write("\n".join(lines))
print(f"{len(cues)} cues -> {out}")
