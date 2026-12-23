"""Dreamscape scene kit. scenes.py calls these parts; each part draws itself, moves itself and logs its own sounds.
Positions are the centre of the part, in the 1080 x 1920 frame. Times are seconds in the finished video."""
import html as H, os, re
SK = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
ARROW = '<svg viewBox="0 0 40 40" fill="none" stroke="#fff" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 33V8M9.5 18.5 20 8l10.5 10.5"/></svg>'
CURSOR = '<svg viewBox="0 0 58 72" width="58" height="72"><path d="M5 4v50l12.500-11.500 8.200 19.500 10.300-4.400-8.200-19.100L45 37z" fill="#fff" stroke="#222" stroke-width="3.500" stroke-linejoin="round"/></svg>'
MARK = '<!--typed-->'
SPIN = '<svg viewBox="0 0 44 44" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"><path d="M22 4a18 18 0 1 1-15.600 9"/></svg>'
_f = {}


def width(text, size, font="Inter", weight=650, track=-.015):
    """Width in pixels, so parts can size themselves and long headlines can shrink."""
    from PIL import ImageFont
    k = (font, weight)
    if k not in _f:
        f = ImageFont.truetype(f"{SK}/assets/fonts/" + {"Inter": "Inter-Variable.ttf", "Lora": "Lora-Italic.ttf"}[font], 100)
        if font == "Inter": f.set_variation_by_axes([32 if b"ptical" in (a["name"] if isinstance(a["name"], bytes) else a["name"].encode()) else weight for a in f.get_variation_axes()])
        _f[k] = f
    return (_f[k].getlength(text) / 100 + track * len(text)) * size


def esc(t): return H.escape(t, quote=False)
def chars(t): return "".join(f"<i style='font-style:inherit;display:none'>{esc(c)}</i>" for c in t)


class El:
    """One moving part. State: x, y offset from its place, s scale, r rotation, o opacity."""
    def __init__(self, sc, html, x, y, w, h, cls="", style="", z=2):
        self.sc, self.id, self.x, self.y, self.w, self.h, self.busy, self.gone = sc, sc.R.nid(), x, y, w, h, 0, False
        self.st = dict(x=0, y=0, s=1, r=0, o=1)
        sc.html.append(f'<div class="el {cls}" id="{self.id}" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion style="left:{x - w / 2:.1f}px;top:{y - h / 2:.1f}px;width:{w:.1f}px;height:{h:.1f}px;z-index:{z};{style}">{html}</div>'); sc.els.append(self)

    def _mv(self, a, b, t, d, ease, blur=1):
        if t < self.busy - .02: print(f"  note: {self.id} in scene '{self.sc.name}' starts a move at {t:.2f} before the last one ends at {self.busy:.2f}")
        j = lambda s: "{" + ",".join(f"{k}:{round(v, 3)}" for k, v in s.items()) + "}"
        self.sc.js(f'mv("{self.id}",{j(a)},{j(b)},{t:.3f},{d:.3f},{ease},{blur});'); self.st = dict(b); self.busy = t + d; return self

    def rise(self, t, d=.55, by=None, snd="swish"):
        """fly up from below the frame, fast, with a long settle"""
        self.sc.R.sfx(snd, t + .02); return self._mv({**self.st, "y": by or (1960 - self.y + self.h / 2)}, self.st, t, d, "E.settle")

    def drop(self, t, d=.45, snd="swish"): self.sc.R.sfx(snd, t); return self._mv({**self.st, "y": -(self.y + self.h / 2 + 40)}, self.st, t, d, "E.settle")
    def slide(self, t, side=1, d=.5, snd="swish"): self.sc.R.sfx(snd, t); return self._mv({**self.st, "x": side * (1080 + self.w) / 1.6}, self.st, t, d, "E.settle")
    def lift(self, t, by=46, d=.34, snd=None): self.sc.R.sfx(snd, t); return self._mv({**self.st, "y": self.st["y"] + by, "o": 0}, self.st, t, d, "E.settle", 0)
    def popin(self, t, d=.4, snd="pop"): self.sc.R.sfx(snd, t); return self._mv({**self.st, "s": .5, "o": 0}, self.st, t, d, '"back.out(1.7)"', 0)

    def to(self, t, x=None, y=None, s=None, r=None, d=.5, ease="E.settle", blur=1, snd=None):
        """move the centre to x, y; scale s; rotation r"""
        b = dict(self.st)
        if x is not None: b["x"] = x - self.x
        if y is not None: b["y"] = y - self.y
        if s is not None: b["s"] = s
        if r is not None: b["r"] = r
        self.sc.R.sfx(snd, t); return self._mv(self.st, b, t, d, ease, blur)

    def out(self, t, d=.2): self.gone = True; self.sc.js(f'out("{self.id}",{t:.3f},{d});'); return self
    def fall(self, t, d=.4): self.gone = True; self._mv(self.st, {**self.st, "y": 1960 - self.y + self.h / 2}, t, d, "E.in"); self.sc.js(f'out("{self.id}",{t + d - .02:.3f},.02);'); return self
    def at(self, fx=0, fy=0): return self.x + self.st["x"] + fx * self.st["s"], self.y + self.st["y"] + fy * self.st["s"]


class Scene:
    def __init__(self, R, name, world, a, b, digits=True, cream=False, hold=False, first=False):
        self.R, self.name, self.a, self.b, self.hold, self.world, self.cream = R, name, a, b, hold, world, cream
        self.id = f"s{len(R.scenes)}"; self.z = len(R.scenes) + 1; self.html = []; self.els = []; self.J = []; self.heads = []; self.reveal = None
        self.digits = digits and not cream and "silk" not in (world or ""); R.scenes.append(self)
        if not first: R.cut(a)

    def js(self, s): self.J.append(s)

    # ---- type ----
    def headline(self, line1, line2, t=None, y=350, out=None, size=96, step=.08):
        """line 1 bold, line 2 peach serif italic. y is the baseline of line 1. Words arrive one by one."""
        t = self.a + .08 if t is None else t; i = self.R.nid(); n = 0
        s1 = min(size, size * 880 / width(line1, size, "Inter", 700, -.04)); s2 = min(size * 1.07, size * 1.07 * 880 / width(line2, size * 1.07, "Lora", 400, -.02)); gap = size * 1.08
        sp = lambda s: "".join(f"<span>{esc(w)}&nbsp;</span>" if k < len(s.split()) - 1 else f"<span>{esc(w)}</span>" for k, w in enumerate(s.split()))
        self.html.append(f'<div class="oval" id="{i}o" style="top:{y - 350:.0f}px"></div>' if not self.cream else "")
        for k, (cls, txt, s, yy, tt) in enumerate((("a", line1, s1, y - .864 * s1, t), ("b", line2, s2, y + gap - .867 * s2, t + step * len(line1.split())))):
            self.html.append(f'<div class="hl {cls}" id="{i}{cls}" style="font-size:{s:.1f}px;top:{yy:.1f}px;z-index:6">{sp(txt)}</div>'); self.js(f'words("{i}{cls}",{tt:.3f},{step});')
        if not self.cream: self.js(f'fade("{i}o",1,{t:.3f},.3);')
        self.R.sfx("air", t); self.heads.append((i, out)); return i

    def small(self, text, y, t, size=30):
        w = width(text, size, "Inter", 500) + 20; return El(self, f'<div class="abs" style="left:0;width:100%;text-align:center;font-size:{size}px;font-weight:500;line-height:{size * 1.3}px;{"color:#8b8780" if self.cream else "color:rgba(255,255,255,.86);text-shadow:0 1px 8px rgba(6,14,24,.5)"}">{esc(text)}</div>', 540, y, w, size * 1.3, z=7).lift(t, 20)

    # ---- small parts ----
    def pill(self, text, x, y, t, kind="glass", num=None, icon=None, snd="tick", size=40, h=86):
        """kind: glass (a thing), lime (the good one / done), white (named tools)"""
        w = width((num + "  " if num else "") + text, size) + (62 if icon else 0) + h * .95
        inner = (f'<img src="{icon}">' if icon else "") + (f"<b style='font-weight:650;margin-right:2px'>{num}</b>" if num else "") + f"<span>{esc(text)}</span>"
        e = El(self, f'<div style="display:flex;align-items:center;gap:{size * .45:.0f}px">{inner}</div>', x, y, w, h, f"pill {kind}", f"font-size:{size}px;border-radius:{h / 2}px", z=5)
        self.js(f'unroll("{e.id}",{t:.3f});'); self.R.sfx(snd, t + .04); e.busy = t + .42; return e

    def icon(self, src, x, y, t, size=248, label=None, ripple=True, rise=True, bg="#fff"):
        i = self.R.nid(); r = size * .225
        e = El(self, f'<div class="ring" id="{i}r" style="inset:0;border-radius:{r}px"></div><div class="app" style="position:absolute;inset:0;border-radius:{r}px;background:{bg}"><img src="{src}"><div class="fl" id="{i}f"></div></div>', x, y, size, size, z=4)
        e.rise(t, .55, by=620) if rise else e.popin(t)
        if ripple:
            self.js(f'ring("{i}r",{t + .3:.3f});fade("{i}f",.75,{t + .26:.3f},.06);fade("{i}f",0,{t + .32:.3f},.3);'); self.R.sfx("low", t + .28)
        if label: e.label = self.label(label, x, y + size / 2 + 52, t + .22)
        return e

    def label(self, text, x, y, t, size=38): w = width(text, size) + 30; return El(self, f'<div class="cap" style="width:100%;font-size:{size}px;line-height:{size * 1.3}px">{esc(text)}</div>', x, y, w, size * 1.3, z=4).lift(t, 24)

    def chip(self, text, x, y, icon=None, size=29, z=8):
        w = width(text, size) + (58 if icon else 0) + 50; return El(self, (f'<img src="{icon}">' if icon else "") + f"<span>{esc(text)}</span>", x, y, w, 76, "chip", f"font-size:{size}px", z)

    def folder(self, label, x, y, t, icon=None, tint="#cfd6da"):
        svg = f'''<svg viewBox="0 0 320 240" width="320" height="240"><path d="M14 40q0-20 20-20h84q12 0 20 9l16 17h132q20 0 20 20v138q0 20-20 20H34q-20 0-20-20z" fill="#23282b"/>
<rect x="36" y="22" width="226" height="150" rx="14" fill="#fff" transform="rotate(-4 150 90)"/><rect x="60" y="30" width="226" height="150" rx="14" fill="#e9ecee" transform="rotate(3 170 100)"/>
<path d="M4 96q0-20 20-20h150q14 0 24 8l12 9q9 7 22 7h64q20 0 20 20v94q0 22-22 22H26q-22 0-22-22z" fill="{tint}" fill-opacity=".93"/><path d="M4 170h312v44q0 22-22 22H26q-22 0-22-22z" fill="#000" fill-opacity=".10"/><path d="M5 97q0-20 20-20h150q14 0 24 8l12 9q9 7 22 7h62q20 0 20 20" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="2"/></svg>'''
        ic = f'<img src="{icon}" style="position:absolute;left:128px;top:128px;width:64px;height:64px">' if icon else ""
        e = El(self, svg + ic, x, y, 320, 240, "", "filter:none", 3).rise(t, .55, by=700); e.label = self.label(label, x, y + 160, t + .25, 36); return e

    # ---- the glass card that takes a prompt ----
    def prompt(self, app, icon, y, placeholder, tag=None, w=880, h=440, x=540, plus=True, send=True):
        i = self.R.nid(); hd = f'<div class="abs head txt"><img src="{icon}"><span>{esc(app)}</span></div>' + (f'<div class="abs tag">{esc(tag)}</div>' if tag else "")
        fs = 42; e = El(self, "", x, y, w, h, "glass", z=4); e.i, e.fs, e.app = i, fs, app; e.ty = h - 178
        e.body = f'''{hd}<div class="abs txt" id="{i}p" style="left:48px;top:{e.ty}px;font-size:{fs}px;font-weight:450;color:rgba(255,255,255,.62)">{esc(placeholder)}</div>{MARK}
{'<div class="abs plus" style="left:40px;bottom:32px"></div>' if plus else ""}{f'<div class="abs send" id="{i}s" style="right:34px;bottom:28px"><div class="hot" id="{i}sh"></div><div class="ring" id="{i}sr" style="inset:0;border-radius:50%"></div>{ARROW}</div>' if send else ""}'''
        self.html[-1] = self.html[-1].replace("></div>", f">{e.body}</div>", 1); e.slot = len(self.html) - 1; self._fill(e, ""); return e

    def _fill(self, e, s): self.html[e.slot] = self.html[e.slot].replace(MARK, s + MARK) if s else self.html[e.slot]

    def typing(self, e, text, t, cps=26, lead=None):
        """types into a prompt card. text may hold one @tag, shown in peach."""
        i = f"{e.i}t{len(self.J)}"; d = len(text) / cps; m = re.match(r"(@\S+(?:\s\w+)?)(\s.*)?$", text); s = f'<span class="at">{chars(m[1])}</span>{chars(m[2] or "")}' if m else chars(text)
        fs = min(e.fs, e.fs * (e.w - 110) / width(text, e.fs, "Inter", 500))
        self._fill(e, f'<div class="abs txt" style="left:48px;top:{e.ty}px;font-size:{fs:.1f}px;font-weight:480"><span id="{i}">{s}</span><span class="caret" id="{i}c"></span></div>')
        self.js(f'fade("{e.i}p",0,{t - .02:.3f},.04);type("{i}",{t:.3f},{d:.3f});'); self.R.keys(t, d); return t + d

    def send(self, e, t): self.js(f'press("{e.i}s",{t:.3f});ring("{e.i}sr",{t + .06:.3f},1.9,.5);'); self.R.sfx("click", t); self.R.sfx("pop", t + .06)

    def glass(self, inner, y, w=880, h=440, x=540, z=4): return El(self, inner, x, y, w, h, "glass", z=z)      # an empty glass card for your own layout

    def mark(self, id, t, d=.28): self.js(f'grow("{id}",0,1,{t:.3f},{d});'); self.R.sfx("tick", t)             # a highlighter bar (an element with transform-origin left) sweeps in

    # ---- cursor ----
    def cursor(self, x, y, t, frm=(1150, 1500), d=.5):
        c = El(self, CURSOR, x + 24, y + 32, 58, 72, "cursor", z=20); c._mv({**c.st, "x": frm[0] - x, "y": frm[1] - y}, c.st, t, d, "E.grab", .5); return c

    def goto(self, c, x, y, t, d=.4): c.to(t, x + 24, y + 32, d=d, ease="E.grab", blur=.5)
    def click(self, c, t): c._mv(c.st, {**c.st, "s": .82}, t - .07, .07, "E.in", 0); c._mv(c.st, {**c.st, "s": 1}, t, .22, '"back.out(2)"', 0); self.R.sfx("click", t)

    def drag(self, c, e, x, y, t, d=.45, s=1, grab=(0, 14)):
        """the cursor carries e to x, y; e may shrink on the way"""
        self.R.sfx("swish", t + .05, .6); e.to(t, x, y, s=s, d=d, ease="E.grab", blur=.7); self.goto(c, x + grab[0] * s, y + grab[1] * s, t, d); self.R.sfx("pop", t + d - .03)

    def button(self, text, x, y, w=300, h=96, bg="#121212", z=6):
        i = self.R.nid(); e = El(self, f'<div class="btn" id="{i}" style="position:absolute;inset:0;border-radius:{h / 2}px;background:{bg}"><div class="hot" id="{i}h"></div><span>{esc(text)}</span></div><div class="ring" id="{i}r" style="inset:0;border-radius:{h / 2}px"></div>', x, y, w, h, z=z); e.i = i; return e

    def pressb(self, e, t): self.js(f'press("{e.i}",{t:.3f});ring("{e.i}r",{t + .06:.3f},1.35,.5);'); self.R.sfx("pop", t + .05)

    # ---- things that finish ----
    def terminal(self, title, lines, y, t, w=880, h=430, x=540, cps=48):
        """lines: [text, start, done]. done=None: no dot. The last line may be ["text", start, "end"]: lime, no typing."""
        b = f'<div class="abs d3"></div><div class="abs ti">{esc(title)}</div>'; j = []
        for k, (s, a, d) in enumerate(lines):
            i = self.R.nid(); yy = 96 + k * 78; end = d == "end"
            b += f'<div class="abs ln {"end" if end else ""}" style="top:{yy}px"><span id="{i}">{chars(("" if end else "> ") + s)}</span></div>'
            j.append(f'type("{i}",{a:.3f},{(len(s) + 2) / (90 if end else cps):.3f},0);'); self.R.keys(a, (len(s) + 2) / cps, .55) if not end else self.R.sfx("ding", a)
            if d and not end: b += f'<div class="abs dot" id="{i}d" style="right:52px;top:{yy}px;opacity:0"></div>'; j.append(f'pop("{i}d",{d:.3f});'); self.R.sfx("pop", d, .8)
        e = El(self, b, x, y, w, h, "term", z=3).rise(t, .6); self.js("".join(j)); return e

    def progress(self, title, icon, rows, y, t, w=880, x=540, h=None, rowh=100, bar=True, extra=0):
        """rows: [text, start, done]: a spinner while it works, a lime dot when it is done."""
        h = h or 150 + rowh * len(rows) + (70 if bar else 0) + extra; b = f'<div class="abs head txt"><img src="{icon}"><span>{esc(title)}</span></div>'; j = []; n = len(rows); bid = self.R.nid()
        for k, (s, a, d) in enumerate(rows):
            i = self.R.nid(); yy = 124 + k * rowh
            b += f'<div class="abs txt" id="{i}" style="left:62px;top:{yy}px;font-size:40px;font-weight:480;opacity:0">{esc(s)}</div><div class="abs spin" id="{i}s" style="right:56px;top:{yy + 3}px;opacity:0">{SPIN}</div><div class="abs dot" id="{i}d" style="right:55px;top:{yy + 2}px;opacity:0"></div>'
            j.append(f'fade("{i}",1,{a:.3f},.14);fade("{i}s",1,{a + .05:.3f},.08);spin("{i}s",{a:.3f},{d - a:.3f});fade("{i}s",0,{d - .04:.3f},.05);pop("{i}d",{d:.3f});'); self.R.sfx("tick", a); self.R.sfx("pop", d, .8)
            if bar: j.append(f'grow("{bid}",{max(.02, k / n):.3f},{(k + 1) / n:.3f},{d - .3:.3f},.34);')
        if bar: b += f'<div class="abs bar" style="left:62px;right:62px;bottom:{44 + extra}px"><i id="{bid}"></i></div>'
        e = El(self, b, x, y, w, h, "glass", z=4).rise(t, .55); self.js("".join(j)); return e

    # ---- cards ----
    def card(self, inner, x, y, w=330, h=None, z=3, r=0):
        """a picture card. inner is drawn at 1080 x 1920 and scaled down, so it can also grow to the full frame."""
        h = h or w * 16 / 9; e = El(self, f'<div class="in" style="transform:scale({w / 1080:.5f})">{inner}</div>', x, y, w, h, "card", f"border-radius:{w * .105:.0f}px", z); e.st["r"] = r; return e

    def fan(self, cards, y, t, w=330, spread=168, x=540, gap=.07, front=2):
        """four (or three) cards fly up from below into a hand of cards"""
        n = len(cards); E = []
        for k, c in enumerate(cards):
            u = k - (n - 1) / 2; z = 3 + (n - abs(k - front)) ; e = self.card(c, x + u * spread, y + abs(u) ** 1.7 * 30, w, z=z, r=u * 6.4)
            e._mv({**e.st, "y": 1500, "r": e.st["r"] * 2.2}, e.st, t + k * gap, .55, "E.settle"); E.append(e); self.R.sfx("swish", t + k * gap, .7)
        return E

    def fill(self, e, t, d=.3):
        """a card grows until it is the whole frame (the next scene should open on the same picture)"""
        self.js(f'tl.set(q("{e.id}"),{{zIndex:40}},{t:.3f});tl.to(q("{e.id}"),{{borderRadius:0,duration:{d},ease:"power2.in"}},{t:.3f});'); s = 1092 / e.w; e.to(t, 540, 960, s=s, r=0, d=d, ease="E.io", blur=0); self.R.sfx("air", t); self.hold = True; e.gone = True

    def phones(self, a, b, la, lb, y, ta, tb, w=400, h=620):
        L = self.card(a, 315, y, w, h); R = self.card(b, 765, y, w, h); L.slide(ta, -1); R.slide(tb, 1)
        self.pill(la, 315, y - h / 2 - 50, ta + .3, "glass", size=32, h=66); self.pill(lb, 765, y - h / 2 - 50, tb + .3, "lime", size=32, h=66); return L, R

    def wheel(self, items, times, y, t, gap=80, size=58):
        """a list rolls between corner brackets. times: when it rolls on to item 2, 3, ..."""
        i = self.R.nid(); w = max(width(s, size) for s in items) + 60; W = w + 130
        br = "".join(f'<div class="brk" style="{v}:0;{h}:0;border-{v}-width:7px;border-{h}-width:7px"></div>' for v in ("top", "bottom") for h in ("left", "right"))
        b = br + f'<div class="wheel" id="{i}">' + "".join(f'<div class="it" style="font-size:{size}px;line-height:110px;top:0;color:#fff">{esc(s)}</div>' for s in items) + "</div>"
        e = El(self, b, 540, y, W, 110, z=5).popin(t, .4, "tick"); self.js(f'wheel("{i}",{len(items)},{[round(v, 3) for v in times]},{gap},{t:.3f});'); [self.R.sfx("tick", v + .1) for v in times]; return e

    def curve(self, tag, y, t, d=1.1, w=760, h=460, x=540):
        i = self.R.nid(); g = "".join(f'<path d="M{k * w / 8:.0f} 0V{h}" stroke="#fff" stroke-opacity=".07"/>' for k in range(1, 8)) + "".join(f'<path d="M0 {k * h / 5:.0f}H{w}" stroke="#fff" stroke-opacity=".07"/>' for k in range(1, 5))
        b = f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}">{g}<path id="{i}p" d="M60 {h - 70}C{w * .45:.0f} {h - 70} {w * .38:.0f} 70 {w - 60} 70" fill="none" stroke="#c5f334" stroke-width="7" stroke-linecap="round"/><circle id="{i}c" r="17" fill="#fff" stroke="#c5f334" stroke-width="7" opacity="0"/></svg>'
        e = El(self, b, x, y, w, h, "term", z=4).rise(t, .5); self.js(f'draw("{i}p",{t + .35:.3f},{d});ride("{i}c","{i}p",{t + .35:.3f},{d});'); self.R.sfx("air", t + .35); self.pill(tag, x, y + h / 2 + 70, t + .35 + d, "lime", snd="ding"); return e

    # ---- leaving ----
    def iris(self, prev, x, y, t, d=.38):
        """this scene opens as a circle from the point that was just clicked in the scene before. Give this scene a = t."""
        self.reveal = (x, y, t, d); prev.b = t + d; prev.hold = True

    def close(self):
        """end of a scene: the words blur away, the parts fade, a moment of empty world, then the cut"""
        for i, o in self.heads:
            if self.hold and o is None: continue
            o = self.b - .42 if o is None else o
            self.js(f'wordsOut("{i}a",{o:.3f});wordsOut("{i}b",{o + .03:.3f});' + ("" if self.cream else f'fade("{i}o",0,{o + .05:.3f},.2);'))
        if not self.hold:
            for e in self.els:
                if not e.gone: self.js(f'out("{e.id}",{min(max(e.busy, self.b - .33), self.b - .2):.3f},.18);')

    def render(self):
        i, d = self.id, self.b - self.a
        w = "" if self.cream else f'<div class="world" id="{i}w"><img src="assets/worlds/{self.world}.jpg">' + (f'<img class="dg" id="{i}wa" src="assets/worlds/digits-a.png"><img class="dg" id="{i}wb" src="assets/worlds/digits-b.png">' if self.digits else "") + "</div>"
        self.close(); pre = []
        if not self.cream: pre.append(f'cam("{i}w",{self.a:.3f},{d:.3f});' + (f'digits("{i}w",{self.a:.3f},{d:.3f});' if self.digits else ""))
        ring = ""
        if self.reveal: x, y, t, dd = self.reveal; ring = f'<div class="irisring" id="{i}q" style="z-index:{self.z + 50}"></div>'; pre.append(f'iris("{i}","{i}q",{x},{y},{t:.3f},{dd});')
        return f'<section class="sc clip {"cream" if self.cream else ""}" id="{i}" data-start="{self.a:.4f}" data-duration="{d:.4f}" data-track-index="{1 + self.z % 2}" data-layout-allow-overlap style="z-index:{self.z};{"background:var(--cream)" if self.cream else ""}">{w}{"".join(self.html).replace(MARK, "")}</section>{ring}\n', "\n".join(pre + self.J)


class Reel:
    def __init__(self, voice): self.scenes = []; self.snd = []; self.n = 0; self.V = voice; self.speech = voice["dur"]; self.end = voice["dur"]
    def nid(self): self.n += 1; return f"e{self.n}"
    def scene(self, name, world, a, b, **k): return Scene(self, name, world, a, b, first=not self.scenes, **k)
    def line(self, i): return tuple(self.V["lines"][i])

    def w(self, word, line=None, edge=0, n=1):
        """when a word is said. line: which line of the script (0 = first). edge=1: when it ends. n: which time it comes up"""
        z = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
        for q in self.V["words"]:
            if (line is None or q[3] == line) and z(q[0]) == z(word):
                n -= 1
                if not n: return q[1 + edge]
        raise SystemExit(f"STOP: the word '{word}' is not in line {line}. Heard: " + " ".join(q[0] for q in self.V["words"] if line is None or q[3] == line))

    def sfx(self, name, t, g=1):
        if name: self.snd.append((name, round(max(0, t), 3), g))

    def keys(self, t, d, g=1):
        k = 0
        while k * .068 < d: self.sfx("key", t + k * .068 + (.013 if k % 3 == 1 else 0), g); k += 1

    def cut(self, t): self.sfx("hit", t); self.sfx("whoosh", t)
