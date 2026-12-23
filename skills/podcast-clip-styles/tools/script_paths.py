"""A handwriting font as real outlines, so each letter can be drawn on (stroke first, then ink) instead of wiped.
   script_paths.py <font.ttf> <out.json> word [word ...]      (the gold-script look reads them from script.json)
   Per word: letters with an SVG path (1000 units per em, y down, x already advanced and kerned), its outline length, the word's box."""
import json, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen
font, dst, words = sys.argv[1], sys.argv[2], sys.argv[3:]
f = TTFont(font); gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm; k = 1000 / upm
kern = {}
if "kern" in f:
    for t in f["kern"].kernTables: kern.update(getattr(t, "kernTable", {}))
def tidy(p):          # one decimal, x and y joined by a comma
    p = re.sub(r"-?\d+\.\d+", lambda m: f"{float(m[0]):.1f}", p); return re.sub(r"(-?[\d.]+) (-?[\d.]+)", r"\1,\2", p)
def plen(rec):
    L = 0; cur = st = None
    def d(a, b): return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5
    for op, pts in rec.value:
        if op == "moveTo": cur = st = pts[0]
        elif op == "lineTo": L += d(cur, pts[0]); cur = pts[0]
        elif op in ("qCurveTo", "curveTo"):
            for p in pts:
                if p is not None: L += d(cur, p); cur = p
        elif op == "closePath" and cur and st: L += d(cur, st); cur = st
    return L
out = {}
for w in words:
    x = 0; letters = []; prev = None; x0 = y0 = 1e9; x1 = y1 = -1e9
    for ch in w:
        if ch == " ": x += 330 ; prev = None; continue
        g = cmap[ord(ch)]
        if prev: x += kern.get((prev, g), 0) * k
        sp = SVGPathPen(gs); gs[g].draw(TransformPen(sp, (k, 0, 0, -k, x, 0)))
        rp = RecordingPen(); gs[g].draw(TransformPen(rp, (k, 0, 0, -k, x, 0)))
        bp = BoundsPen(gs); gs[g].draw(TransformPen(bp, (k, 0, 0, -k, x, 0)))
        if bp.bounds: x0 = min(x0, bp.bounds[0]); y0 = min(y0, bp.bounds[1]); x1 = max(x1, bp.bounds[2]); y1 = max(y1, bp.bounds[3])
        letters.append({"c": ch, "d": tidy(sp.getCommands()), "len": round(plen(rp)), "x": round(x, 1)})
        x += gs[g].width * k; prev = g
    out[w] = {"letters": letters, "adv": round(x, 1), "box": [round(v, 1) for v in (x0, y0, x1, y1)]}
    print(w, "adv", round(x), "box", out[w]["box"], "outline", sum(l["len"] for l in letters))
json.dump(out, open(dst, "w"))
