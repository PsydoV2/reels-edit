#!/usr/bin/env python3
"""Write the music's volume automation from the voice lines.   python3 tools/ducks.py [--reveal 7.025] [--duck 0.5]

Silent until one bar before the reveal (the hook's dead air is real silence), a swell under the narrator's question,
full on the reveal, then about -6 dB under every voice passage after it (lines less than 1 s apart share one duck).
Run it after tools/vo_place.py whenever a line moves.
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
arg = lambda k, d: float(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
R, DUCK, BAR = arg("--reveal", 7.025), arg("--duck", 0.5), 60 / 128 * 4
VO = json.loads((ROOT / "assets" / "vo.js").read_text().split("window.VO = ", 1)[1].rstrip().rstrip(";"))["lines"]
iv = sorted((l["start"], l["end"]) for l in VO.values() if l["start"] > R - 0.05)
merged = []
for a, b in iv:
    if merged and a - merged[-1][1] < 1.0: merged[-1][1] = max(merged[-1][1], b)
    else: merged.append([a, b])
pts = [{"t": 0, "v": 0}, {"t": round(R - BAR, 3), "v": 0}, {"t": round(R - 0.6, 3), "v": 0.45}, {"t": R, "v": 1}]
for a, b in merged:
    pts += [{"t": round(a - 0.15, 3), "v": 1}, {"t": round(a, 3), "v": DUCK}, {"t": round(b, 3), "v": DUCK}, {"t": round(b + 0.35, 3), "v": 1}]
pts.sort(key=lambda q: q["t"])
p = ROOT / "index.html"; s = p.read_text()
auto = html.escape(json.dumps({"version": 1, "lanes": [{"target": "volume", "points": pts}]}, separators=(",", ":")), quote=True)
m = re.search(r'<audio id="music"[^>]*?>', s)
if not m: raise SystemExit("no <audio id=\"music\"> in index.html")
tag = re.sub(r'\s*data-automation="[^"]*"', "", m.group(0))
tag = tag[:-1] + f'\n        data-automation="{auto}">'
s = s[:m.start()] + tag + s[m.end():]
p.write_text(s); print("ducks:", [(round(a, 2), round(b, 2)) for a, b in merged])
