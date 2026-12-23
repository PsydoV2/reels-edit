"""Card layouts. In a reel's cards.py: from parts import *   Each returns one 700x394 card.
Pictures and logos are paths inside the project (assets/img/x.png) or a logo name (assets/logos/<name>.svg)."""
import os


def src(n): return n if "/" in n else f"assets/logos/{n}.svg"
def pill(t): return f'<div class="pill">{t}</div>' if t else ""
def img(n, x, y, w, h=None, css=""): return f'<img src="{src(n)}" style="left:{x}px;top:{y}px;width:{w}px;{f"height:{h}px;" if h else ""}{css}">'
def words(t, y, size, cls="", css=""): return f'<div class="words {cls}" style="top:{y}px;font-size:{size}px;{css}">{t}</div>'
def tile(n, cx, cy, box=172, bg="#17171a", mark=.62, css=""):
    """App-icon tile with a real logo in it, centred on cx, cy."""
    return f'<div class="tile" style="left:{cx - box / 2}px;top:{cy - box / 2}px;width:{box}px;height:{box}px;background:{bg};{css}"><img src="{src(n)}" style="width:{box * mark:.0f}px;height:{box * mark:.0f}px;object-fit:contain"></div>'
def card(body, bg="#121110", tag=""): return f'<div class="card" style="background:{bg}">{body}{pill(tag)}</div>'


# ---------- the layouts ----------
def pair(t, a, b, bg="#121110", tag="", size=112, bga="#17171a", bgb="#17171a", cls="pop"):
    """Words over two logo tiles joined by a plus: this + that."""
    return card(words(t, 34, size, cls) + tile(a, 199, 275, 172, bga) + '<div class="plus" style="left:350px;top:275px">+</div>' + tile(b, 501, 275, 172, bgb), bg, tag)


def lineup(t, items, bg="#ffffff", ink="#141414", tag="", size=74, top=30, base=352, tall=220):
    """Two to five things standing in a row under one line, on a plain ground. items: pictures, or (picture, height)."""
    n = len(items); step = 640 / n; h = ""
    for i, it in enumerate(items):
        p, q = it if isinstance(it, tuple) else (it, tall)
        h += f'<img src="{src(p)}" style="left:{30 + step * i + 8:.0f}px;top:{base - q}px;width:{step - 16:.0f}px;height:{q}px;object-fit:contain;object-position:center bottom">'
    return card(words(t, top, size, css=f"color:{ink}") + h, bg, tag)


def levels(cols, t="", bg="linear-gradient(180deg,#0b2fb8,#1d63f0 55%,#08123c)", tag="", size=78):
    """Side-by-side columns, one big number each: levels, scores, votes. cols: (number, small label)."""
    n = len(cols); w = 700 / n; h = ""; z = min(190, w * .95); y0 = (16 if tag else 26) if t else 74; y0 += (190 - z) * .35
    for i, (a, b) in enumerate(cols):
        h += (f'<div style="left:{w * i:.1f}px;top:0;width:{w:.1f}px;height:394px;background:rgba(255,255,255,{.10 if i % 2 else 0});border-left:{1.5 if i else 0}px solid rgba(255,255,255,.22)"></div>'
              f'<div class="words" style="left:{w * i:.1f}px;width:{w:.1f}px;top:{y0:.0f}px;font-size:{z:.0f}px;font-family:Serif;font-style:italic;font-weight:600">{a}</div>'
              f'<div class="words" style="left:{w * i:.1f}px;width:{w:.1f}px;top:{y0 + z * .95:.0f}px;font-size:32px;letter-spacing:-.01em;font-weight:700">{b}</div>')
    return card(h + (words(t, 262 if tag else 284, size) if t else ""), bg, tag)


def split(lines, right, bg="linear-gradient(120deg,#2b3038,#59616d)", tag="", size=86, box=1, boxbg="#fbe97a"):
    """Two or three short stacked lines on the left (one boxed), a picture or your own markup on the right."""
    n = len(lines); lh = size * 1.12; y0 = (394 - lh * n) / 2; h = ""
    for i, l in enumerate(lines):
        l = f'<span class="box" style="background:{boxbg};padding:.01em .12em .06em">{l}</span>' if i == box else l
        h += f'<div class="words" style="left:22px;width:380px;top:{y0 + lh * i:.0f}px;font-size:{size}px;font-weight:800">{l}</div>'
    r = right if right.lstrip().startswith("<") else f'<img class="pic" src="{src(right)}" style="left:400px;top:0;width:300px;height:394px">'
    return card(h + r, bg, tag)


def halo(t, centre, around, bg="#101014", tag="", size=84, w=330, y=132, cls="", ring="#fff"):
    """One real thing in the middle with smaller logos either side of it, words over the top. around: (logo, tile colour)."""
    spots = [(92, 210), (608, 210), (120, 322), (580, 322)][:len(around)] if len(around) != 3 else [(88, 236), (606, 178), (606, 290)]
    b = 104 if len(around) < 4 else 92
    h = "".join(tile(n, x, yy, b, c, .64) for (n, c), (x, yy) in zip(around, spots))
    return card(h + f'<img src="{src(centre)}" style="left:{350 - w / 2}px;top:{y}px;width:{w}px;border-radius:9px;box-shadow:0 0 0 3px {ring},0 14px 40px rgba(0,0,0,.5)">' + words(t, 28, size, cls), bg, tag)


def grid(pics, t, tag="", size=92, colour="#ffe08a"):
    """Six real pictures edge to edge with one line across the middle."""
    h = "".join(f'<img class="pic" src="{src(p)}" style="left:{(i % 3) * 700 / 3:.1f}px;top:{i // 3 * 197}px;width:{700 / 3 + 1:.1f}px;height:197px;filter:brightness(.62)">' for i, p in enumerate(pics[:6]))
    return card(h + words(t, 197 - size * .52, size, css=f"color:{colour};text-shadow:0 3px 18px rgba(0,0,0,.6)"), "#111", tag)


def photo(t, pic, tag="", size=88, y=292, css=""):
    """One full picture (a real screen or photo) with a line low across it."""
    return card(f'<img class="fill" src="{src(pic)}" style="{css}"><div style="left:0;right:0;bottom:0;height:210px;background:linear-gradient(transparent,rgba(0,0,0,.82))"></div>' + words(t, y, size), "#111", tag)
