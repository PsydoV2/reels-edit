"""codewall.py: for a line like "it is only markup and scripts": a wall of this project's own code, five panes, each scrolling at its own speed. at(t) -> 1080x1920 float RGB, t = seconds since the shot began.
Lines that hold a path, a name, a mail address or a link are left out."""
import os, re, functools, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from plan import P, HERE, FR
W, H = 1080, 1920; BG = (13, 14, 18)
C = dict(kw=(226, 122, 255), st=(158, 236, 106), nu=(255, 176, 92), cm=(126, 140, 168), fn=(92, 190, 255), tg=(255, 104, 124), at=(255, 214, 110), op=(74, 226, 232), tx=(236, 240, 250))
KW = r"\b(?:def|return|for|in|if|elif|else|import|from|as|with|while|yield|lambda|not|and|or|None|True|False|class|const|let|new|function|cd|set|exit|echo|then|fi|do|done)\b"
RX = re.compile(r"(?P<cm>\s#\s.*$|^#[ !-].*$|//\s.*$|/\*.*?\*/|\"\"\".*$)|(?P<st>\"[^\"]*\"|'[^']*')|(?P<tg></?[a-z][a-z0-9]*|/?>(?=<|$))|(?P<at>\b[a-z-]+(?=[=:]))|(?P<nu>#[0-9a-fA-F]{3,8}\b|\b\d*\.?\d+(?:px|em|s|%)?\b)|(?P<kw>" + KW + r")|(?P<fn>\b[A-Za-z_]\w*(?=\())|(?P<op>[-+*/=<>|&!:{}\[\]();,]+)")
BAD = re.compile(r"/Users|/Volumes|~/|@\w+\.|https?:|token|secret|passw|" + re.escape(os.path.basename(os.path.expanduser("~"))), re.I)
def src(f, a=0, b=None):
    L = [l.rstrip() for l in open(f, errors="ignore")][a:b]; return [l for l in L if l.strip() and not BAD.search(l)]
def pane(lines, size, cols, rows):
    """one tall picture of soft-wrapped, coloured code"""
    ft = ImageFont.truetype(P + "/assets/fonts/JetBrainsMono-Bold.ttf", size); cw = ft.getlength("M"); lh = round(size * 1.52); out = []; n = 0
    while len(out) < rows:
        for l in lines:
            n += 1; spans = []; p = 0
            for m in RX.finditer(l):
                if m.start() > p: spans.append((l[p:m.start()], "tx"))
                spans.append((m[0], m.lastgroup)); p = m.end()
            spans.append((l[p:], "tx")); ch = [(c, k) for s, k in spans for c in s]
            for i in range(0, max(1, len(ch)), cols): out.append((n if i == 0 else None, ch[i:i + cols]))
            if len(out) >= rows: break
    g = round(cw * 4.4); im = Image.new("RGB", (round(cw * cols) + g + 14, lh * len(out)), BG); d = ImageDraw.Draw(im)
    for r, (no, ch) in enumerate(out):
        y = r * lh + 3
        if no: d.text((g - 14, y), str(no % 1000), font=ft, fill=(92, 102, 126), anchor="ra")
        i = 0
        while i < len(ch):
            j = i
            while j < len(ch) and ch[j][1] == ch[i][1]: j += 1
            d.text((g + i * cw, y), "".join(c for c, _ in ch[i:j]), font=ft, fill=C[ch[i][1]]); i = j
    return np.asarray(im).astype(np.float32)
@functools.lru_cache(None)
def panes():
    h = src(P + "/index.html"); j = next(i for i, l in enumerate(h) if l.startswith("<audio")); css = h[1:next(i for i, l in enumerate(h) if "</style>" in l)]; css = [x for l in css for x in re.sub(r"([;{}])", r"\1\n", l).split("\n") if x.strip()]
    # (x, y, w, h, source, type size, px per second, start)
    L = [(0, 0, 612, 1010, src(HERE + "/light.py", 28), 27, 380, 0), (0, 1016, 612, 904, [l for l in h[:j] if l.lstrip().startswith("<") and "{" not in l], 21, 560, 300), (618, 0, 462, 610, css, 21, 470, 40), (618, 616, 462, 700, src(HERE + "/pic.py", 100), 19, 690, 500), (618, 1322, 462, 598, h[j + 2:] + src(HERE + "/finish.sh"), 21, 420, 100)]
    o = []
    for x, y, w, hh, s, z, v, y0 in L:
        cw = ImageFont.truetype(P + "/assets/fonts/JetBrainsMono-Bold.ttf", z).getlength("M"); cols = int((w - cw * 4.4 - 4) / cw) + 1; rows = int((hh + v * 1.9 + y0) / round(z * 1.52)) + 4; o.append((x, y, w, hh, v, y0, pane(s, z, cols, rows)))
    return o
def at(t):
    out = np.zeros((H, W, 3), np.float32) + (30, 32, 39)
    for x, y, w, h, v, y0, im in panes():
        acc = 0; m = 6; blur = .30 * v * FR                          # a short shutter, so lines stay readable while they fly
        for k in range(m):
            q = y0 + v * t + blur * ((k + .5) / m - .5); q = max(0, q); a = int(q); f = q - a; acc = acc + im[a:a + h, :w] * (1 - f) + im[a + 1:a + 1 + h, :w] * f
        out[y:y + h, x:x + w] = acc / m
    return out / 255
