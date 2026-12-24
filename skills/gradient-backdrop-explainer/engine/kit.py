"""Parts for a gradient backdrop reel. A project's film.py does `from kit import *`, makes one Film and calls its parts in order.

Times are film seconds; f.w("harness") is the moment it is said (f.w("harness", 2) the second time, f.e(...) the end).
Positions are screen pixels on the 1080x1920 page. Anything put on the canvas uses the same numbers when the camera is home.
"""
import html, json, os, re, subprocess as sp

SK = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
F = 1001 / 30000
CHROME = os.environ.get("CHROME", os.path.join(os.path.dirname(SK), "reels-shared", "tools", "chrome"))
SAFE = (100, 980, 270)


def img(name, invert=False): return f'<img{" class=inv" if invert else ""} src="assets/logos/{name}.svg" alt="">'
TICK = '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.6 4.6L19 7.4"/></svg>'
FILE = '<svg viewBox="0 0 24 24" fill="none" stroke="#8d8a94" stroke-width="1.7" stroke-linejoin="round"><path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/></svg>'
FOLDER = '<svg viewBox="0 0 24 24" fill="#5a86c9"><path d="M3 6.5A1.5 1.5 0 0 1 4.5 5h5l2 2.2h8A1.5 1.5 0 0 1 21 8.7v9.8a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 18.5z"/></svg>'
PTR = '<svg viewBox="0 0 26 32" width="52" height="64"><path d="M3 2l19 17.5-8.6.9 5 9.4-4.1 2.1-4.8-9.6L3 28z" fill="#111" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"/></svg>'
def marker(w, h, width, turn=1.13):
    """A felt pen circle as a line of (x, y, half width): starts top right, goes round against the clock like a right hand does,
    drifts outwards so the end passes outside the start, thick and thin from a slanted nib, and lifts off at the end."""
    from math import cos, sin, pi, atan2
    n = 150; P = []
    for i in range(n + 1):
        u = i / n; a = -1.02 - u * turn * 2 * pi; r = .955 + .085 * u + .014 * sin(3.1 * u * pi + .6)
        c, q = cos(a), sin(a); sq = (abs(c) ** 2.3 + abs(q) ** 2.3) ** (-1 / 2.3)      # a touch squarer than an ellipse: hugs a word
        x, y = c * sq * r * w / 2, q * sq * r * h / 2; t = -.055; P.append((x * cos(t) - y * sin(t), x * sin(t) + y * cos(t)))
    out = []
    for i, (x, y) in enumerate(P):
        (a, b), (c, d) = P[max(0, i - 1)], P[min(n, i + 1)]; g = atan2(d - b, c - a); u = i / n
        out.append((round(x, 1), round(y, 1), round(width / 2 * (.70 + .42 * abs(sin(g + .75)) + .035 * sin(i * .55)) * min(1, .72 + u * 9) * (1 if u < .86 else 1 - .62 * ((u - .86) / .14) ** 1.4), 2)))
    return out


def row(label, icon=FILE, right="", id=None, on=False): return f'<div class="row{" on" if on else ""}"{f" id={id}" if id else ""}>{icon}<span>{label}</span>' + (f'<span class="r">{right}</span>' if right else "") + "</div>"
def bar(title, dots=True): return '<div class="bar">' + ('<i class="dot" style="background:#ec6a5e"></i><i class="dot" style="background:#f4bf4f"></i><i class="dot" style="background:#61c554"></i>' if dots else "") + f"<span>{title}</span></div>"
def check(id=None): return f'<span class="chk"><span style="opacity:0"{f" id={id}" if id else ""}>{TICK}</span></span>'


def width(text, size, wght=900, wdth=102, track=-.03):
    "How wide a grotesk word comes out, in pixels, and its cap height. For boxes and loops that must fit it."
    from PIL import ImageFont
    q = ImageFont.truetype(f"{SK}/assets/fonts/Archivo-Variable.ttf", 400); ax = [a["name"] for a in q.get_variation_axes()]; q.set_variation_by_axes([wdth if b"idth" in (n if isinstance(n, bytes) else n.encode()) else wght for n in ax])
    return (q.getlength(text) / 400 + track * len(text)) * size


class Film:
    def __init__(s, palette="navy", ground="#121114", view=None, **grad):
        c = json.load(open("film.json")); cj = json.load(open("work/cut.json")); s.c = c; s.words = cj["words"]; p = s.p = cj["plate"]; s.dur = round(p["frames"] * F, 4)
        import gradient; s.pal = gradient.PALETTES[palette]; s.grad = dict(palette=palette, **grad); s.ground = ground
        s.H, s.J, s.S, s.world, s.front, s.behind, s.boxes = [], [], [], [], [], [], []; s.n = 0; s._caps = []; s.quiet = []; s.cy = []
        # the speaker's two sizes. room: the whole height of the clip. stage: a touch bigger, cap where the layout wants it
        k = p["h"] / 1920; fx, fy, fw = p["face"]; cap = p["cap_top"]; v = dict(room=1 / k, stage=1.07 / k, stage_cap=745, fade=(760, 1780)); v.update(c.get("view", {})); v.update(view or {}); s.v = v
        def pose(sc, top): y = top - cap * sc if top is not None else 1920 - p["h"] * sc; return dict(s=sc, x=540 - fx * sc, y=y, py=y + fy * sc)
        s.view_ = dict(room=pose(v["room"], v.get("room_cap")), stage=pose(v["stage"], v["stage_cap"]))
        for n, q in s.view_.items():
            if q["y"] > (.5 if n == "room" else v["fade"][0] - 60) or q["y"] + p["h"] * q["s"] < 1919: raise SystemExit(f"STOP: the {n} view runs past the picture (y {q['y']:.0f}, bottom {q['y'] + p['h'] * q['s']:.0f}); change view in film.json")
        s.cap_room = q0 = s.view_["room"]["y"] + cap * v["room"]; s.capy = {"room": round(q0 - 92), "stage": v["stage_cap"] - 88}

    # ---- time
    def w(s, word, nth=1, end=False):
        t = [x for x in s.words if re.sub(r"[^a-z0-9']", "", x[0].lower()) == word.lower()]
        if len(t) < nth: raise SystemExit(f"STOP: '{word}' is said {len(t)} times, film.py asks for number {nth}")
        return t[nth - 1][2 if end else 1]
    def e(s, word, nth=1): return s.w(word, nth, True)
    def id(s, p="p"): s.n += 1; return f"{p}{s.n}"
    def cut(s, t):
        "The clean place for a scene change near t: on a join of the footage if one is within 0.12 s, else on a whole frame."
        j = [q for q in (*s.p["joins"], *s.c.get("jumps", [])) if abs(q - t) < .12]; return round(round((min(j, key=lambda q: abs(q - t)) if j else t) / F) * F, 4)
    def js(s, fn, *a):
        a = list(a); ix = dict(view=(0, 3), swap=(0, 3), cam=(0,), drift=(0,), fan=(1, 2)).get(fn, (1,) if fn != "card" else ())      # everything starts on a whole frame: a cut inside a frame shows as a double exposure
        for i in ix:
            if i < len(a) and isinstance(a[i], (int, float)): a[i] = round(round(a[i] / F) * F, 4)
        s.J.append(f"K.{fn}({','.join(json.dumps(round(x, 4) if isinstance(x, float) else x) for x in a)});")
    def sfx(s, name, t, vol=.3): s.S.append((name, t, vol))

    # ---- the speaker
    def view(s, t, name, how="swap", till=None, d=.5):
        """Switch the speaker between 'room' (the real wall) and 'stage' (the backdrop behind them). how: swap (the board slides down behind them, or lifts away,
        and the whole picture whips if the footage jumps there), still (how a film starts) or reveal (from under the paper, settling from a push)."""
        V = s._views = getattr(s, "_views", []); old = V[-1][1] if V else None
        if how == "swap":
            if old in (None, name): raise SystemExit(f"STOP: the speaker is already in the {name} at {t:.2f}; a swap goes from one to the other")
            j = any(abs(t - q) < .02 for q in (*s.p["joins"], *s.c.get("jumps", []))); s.js("swap", t, old, name, till or t, j, d); s.sfx("whoosh_soft", t - .36, .5); j and s.sfx("whoosh1", t - .3, .2)
        elif how == "reveal": s.js("view", t - .2, name, "pull", till or t); s.sfx("whoosh1", t - .3, .26); s.sfx("thump", t + .06, .34)
        elif V: raise SystemExit("STOP: a hard cut between backgrounds looks like a glitch; use swap")
        else: s.js("view", t, name, how, till or t)
        V.append((t, name))

    # ---- words
    def caps(s, y=None, skip=(), big=(), heavy=()):
        """The spoken words above the head, one to three at a time, swapped hard on the word. skip: [(from, to)] where a lockup says it.
        big / heavy: words that stand alone, in the serif / in the heavy grotesk. f.cy.append((from, to, y)) moves the line for a while."""
        solo = (*big, *heavy)
        W = [x for x in s.words if not any(a <= x[1] < b for a, b in skip)]; G = []; cur = []
        for i, x in enumerate(W):
            cur.append(x); nx = W[i + 1] if i + 1 < len(W) else None; t = " ".join(q[0] for q in cur); key = re.sub(r"[^a-z0-9']", "", x[0].lower())
            gap = nx and nx[1] - x[2] > .3; ns = nx and re.sub(r"[^a-z0-9']", "", nx[0].lower()) in solo
            if not nx or len(cur) == 3 or len(t) > 11 or re.search(r"[.,?!]$", x[0]) or gap or key in solo or ns:
                G.append(cur); cur = []
                while nx and not gap and not ns and len(G[-1]) > 1 and G[-1][-1][0].lower() in ("the", "a", "an", "to", "and", "of", "is", "so"): cur.insert(0, G[-1].pop())       # never end a line on a small word
        for i, g in enumerate(G):
            a = g[0][1] if i or skip else 0; b = min(G[i + 1][0][1] if i + 1 < len(G) else s.dur, g[-1][2] + .45); b = min([b] + [q[0] for q in skip if q[0] > a])
            t = re.sub(r"[.,]$", "", " ".join(q[0] for q in g)); k = re.sub(r"[^a-z0-9']", "", t.lower()); s.cap(t, a, b, y, "it" if k in big else "hv" if k in heavy else "sm")
    def cap(s, text, a, b, y=None, style="sm", size=None):
        "One caption line. style: sm (light grotesk), it (serif), hv (heavy)."
        if b - a < .05: return
        v = [n for t, n in s._views if t <= a + .01][-1]; y = y or next((q for t0, t1, q in s.cy if t0 <= a < t1), s.capy[v]); size = size or {"sm": 58, "it": 104, "hv": 100}[style]
        V = s._views; sw = next((t for (t, n), (_, o) in zip(V[1:], V) if n != o and a < t - .2 and t - .22 < b < t + .3), None)      # a line never hangs over a change of background
        i = s.id("c"); s.front.append(f'<div class="cap" id="{i}" style="top:{y - size * .5:.0f}px;font-size:{size}px"><span class="{style}">{html.escape(text)}</span></div>')
        s.js("hide", "#" + i, b) if sw is None else s.js("leave", "#" + i, min(b, sw - .06)); s.js("slam" if style != "sm" else "fade", "#" + i, a, *([1.09] if style != "sm" else [1, .001])); s.boxes.append((text, style, size, y))

    def lockup(s, lines, x=540, y=430, size=190, at=None, out=None, where="front", knock=26, gap=None, enter="slam", fill="#fdfbff"):
        """The two-voice lockup: a heavy grotesk word with a serif word lapped over its lower edge, cutting its own outline out of it.
        lines: [("hv","TEXT"),("it","layer"),("sm","small tail")]; "St|ro|ke" draws the letters between the bars as outlines. With one start time each in `at`. gap: extra pixels between the first
        and second line (0 = lapped). where: front, world (on the canvas, behind the head) or card. Returns ids to move with f.js("move", ...)."""
        g = s.id("l"); o = []; ids = []; m = ""; cy = y; prev = None; at = at or [0] * len(lines); defs = ""
        for i, (st, tx) in enumerate(lines):
            z = {"hv": size, "it": size * 1.02, "sm": size * .30}[st]
            if prev is not None: cy += {("hv", "it"): .56, ("it", "hv"): .66, ("it", "sm"): .36, ("hv", "sm"): .36, ("sm", "hv"): .80, ("sm", "it"): .78, ("hv", "hv"): .74, ("it", "it"): .8, ("sm", "sm"): .33}[(prev, st)] * size + (gap or 0) * (i == 1)
            q = f"{g}_{i}"; ids.append("#" + q); prev = st; t = "".join(f'<tspan fill="none" stroke="{fill}" stroke-width="{z * .022:.1f}">{html.escape(q_)}</tspan>' if k_ % 2 else html.escape(q_) for k_, q_ in enumerate(tx.split("|"))); tx = tx.replace("|", ""); sx = ' transform="scale(.86,1)"' if st == "it" else ""
            txt = lambda extra="", cl=st: f'<g transform="translate({x},{cy:.1f})"><text class="{cl}" text-anchor="middle" font-size="{z:.0f}"{sx}{extra}>{t}</text></g>'
            o.append([q, st, txt(f' fill="{fill}"'), txt(f' fill="#000" stroke="#000" stroke-width="{knock}" stroke-linejoin="round"')]); s.boxes.append((tx, st, z, cy, x, where))
        out_ = ""
        for i, (q, st, vis, blk) in enumerate(o):
            over = [k for k in (i - 1, i + 1) if 0 <= k < len(o) and o[k][1] == "it" and st != "it"]      # serif lines cut their outline out of the grotesk next to them
            a = ""
            if over:
                a = f' mask="url(#{q}m)"'; defs += f'<mask id="{q}m" maskUnits="userSpaceOnUse" x="-600" y="-400" width="2300" height="2700"><rect x="-600" y="-400" width="2300" height="2700" fill="#fff"/>' + "".join(f'<g class="{o[k][0]}" opacity="0">{o[k][3]}</g>' for k in over) + "</mask>"
            out_ += f'<g{a}><g class="{q}" opacity="0">{vis}</g></g>'
        h = f'<svg class="lk" id="{g}" viewBox="0 0 1080 1920"><defs>{defs}</defs>{out_}</svg>'; {"front": s.front, "world": s.world, "card": getattr(s, "card_", None)}[where].append(h)
        for i, (q, st, _, _) in enumerate(o):
            if at[i] is None: s.js("fade", "." + q, 0.0, 1, .001); continue
            if enter == "slam" and st != "sm": s.js("slam", "." + q, at[i], 1.1 if st == "hv" else 1.05)
            elif enter == "drop" and st != "sm": s.js("drop", "." + q, at[i])
            elif enter == "stack": s.js("slide", "." + q, at[i], -26, -12)
            else: s.js("fade", "." + q, at[i])
        if out is not None: s.js("leave", "#" + g, out)
        return ["." + i[1:] for i in ids]

    # ---- the canvas behind the speaker
    def panel(s, x, y, w, h, body, win=True):
        "An app window on the canvas. Returns its id, for f.js('move', id, t, dx, dy, seconds, ease)."
        i = s.id("w"); s.world.append(f'<div id="{i}" class="panel{" win" if win else ""}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">{body}</div>'); return "#" + i
    def put(s, body): s.world.append(body)
    def cam(s, t, x=540, y=480, zoom=1, d=.42, tilt=2.2, sound=True):
        "Point the canvas camera at (x, y) as the word is said. d=0 cuts. A move this fast smears; keep the target still after it."
        s.js("cam", t, x, y, zoom, d, tilt if d else 0); d and sound and s.sfx("whoosh_soft", t - .38, .45)
    def drift(s, t, x, y, zoom, d): s.js("drift", t, x, y, zoom, d)
    def select(s, cls, x, y, w, h, t, out=None, where="world", dy=None):
        "The editor's selection box round a word, with handles and the centre mark."
        i = s.id("b"); k = min(1, w / 420); d = "".join(f'<circle cx="{x + w * a}" cy="{y + h * b}" r="{8 * (.6 + .4 * k):.1f}" fill="#9fb4cf" stroke="{s.pal[4]}" stroke-width="3"/>' for a in (0, .5, 1) for b in (0, .5, 1) if (a, b) != (.5, .5))
        c = f'<g stroke="{s.pal[4]}" stroke-width="2.5" fill="none"><circle cx="{x + w / 2}" cy="{y + h - 14}" r="16"/><path d="M{x + w / 2 - 24} {y + h - 14}h48M{x + w / 2} {y + h - 38}v48"/></g>'
        (s.world if where == "world" else s.front).append(f'<svg class="lk {i}" viewBox="0 0 1080 1920" style="opacity:0"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{s.pal[4]}" stroke-width="3"/>{d}{c}</svg>'); s.js("fade", "." + i, t, 1, .07)
        if out is not None: s.js("fade", "." + i, out - .07, 0, .07)
        return "." + i
    def ink(s, x, y, w, t, color=None, width=20, out=None, where="world", d=.36, h=None, blend="normal"):
        "A marker circle drawn right round something in one stroke: w by h pixels, centred on (x, y). It must hold the whole word or row."
        i = s.id("k"); b = f'<path data-pen="{json.dumps(marker(w, h or w * .5, width))}" fill="{color or s.pal[3]}" opacity=".93"/>'
        s.front_card = getattr(s, "front_card", []); dict(world=s.world, front=s.front, card=s.front_card)[where].append(f'<svg class="lk {i}" viewBox="0 0 1080 1920" style="mix-blend-mode:{blend}"><g transform="translate({x},{y})">{b}</g></svg>'); s.js("ink", "." + i, t, d)
        if out is not None: s.js("hide", "." + i, out)
        return "." + i
    def box(s, text, x, y, size, t, out=None, pad=(26, 30), **k):
        "select() fitted to a heavy word set at (x, y) in a lockup of that size."
        w = width(text, size); up = any(c.isupper() or c in "bdfhklt" for c in text); lo = any(c in "gjpqy" for c in text); a = size * (.70 if up else .54); b = size * (.2 if lo else .02)
        return s.select(None, x - w / 2 - pad[0], y - a - pad[1], w + 2 * pad[0], a + b + 2 * pad[1], t, out, **k)
    def cursor(s, pts, out=None):
        "A mouse pointer: [(t, x, y), ...]. The first point is where it appears."
        i = s.id("u"); t, x, y = pts[0]; s.world.append(f'<div class="ptr" id="{i}" style="left:0;top:0;opacity:0">{PTR}</div>'); s.J.append(f'tl.set("#{i}",{{x:{x},y:{y}}},0);'); s.js("fade", "#" + i, t, 1, .001)
        for t, x, y in pts[1:]: s.js("cursor", "#" + i, t, x, y, .38)
        if out is not None: s.js("hide", "#" + i, out)
        return "#" + i
    def tick(s, id, t): s.js("slam", "#" + id, t, 1.5); s.sfx("tick1", t, .9)

    # ---- behind the head, in the room
    def fan(s, cards, t0, t1, radius=455, y=None):
        "Cards that open round the head from the right and close to the left. cards: html for a 144x256 face, 7 to 9 of them."
        i = s.id("f"); cy = y or round(s.view_["room"]["py"] + 10); s.behind.append(f'<div class="fan" id="{i}" style="left:540px;top:{cy}px">' + "".join(f'<div class="fcard" style="opacity:0;top:-256px">{c}</div>' for c in cards) + "</div>")
        s.J.append(f"FANR={radius - 256};"); s.js("fan", "#" + i, t0, t1, len(cards)); s.sfx("swish1", t0, .30); s.sfx("swish2", t1 - .15, .16)
    def tile(s, logo, t, out, bg="#f3efe6", up=8, y=None):
        "An app tile that swings up from behind the shoulder and rests behind the head."
        i = s.id("t"); cy = s.view_["room"]["py"]; r = cy - (s.cap_room - up); s.behind.append(f'<div class="tile" id="{i}" style="left:0;top:0;background:{bg};box-shadow:inset 0 3px 0 rgba(255,255,255,.7),inset 0 -10px 16px rgba(0,0,0,.22),0 8px 34px rgba(0,0,0,.45)">{img(logo)}</div>')
        s.js("orbit", "#" + i, t, 540, cy, r); s.js("tuck", "#" + i, out, 540, cy, r); s.sfx("whoosh1", t - .2, .24); s.sfx("pop1", t + .2, .8); s.sfx("thump", t + .16, .32)

    # ---- the opener
    def card(s, out, top, sub, up=.17, dive=.75, k=2.3, aim=(0, .22), size=208, land=600):
        """Coloured paper with a cream lockup: tiny, jumps to size at `up`, and at `dive` the camera dives into the lockup.
        aim: which part of the lockup the dive lands on, from its centre, in widths of the page. Follow it with ink() and stack()."""
        s.card_ = []; s.cardout = out; ids = s.lockup([("hv", top), ("it", sub)], 540, 900, size, [None, None], where="card", knock=18, fill="url(#cream)")
        out = s.cut(out); s.js("card", dict(up=up, dive=dive, k=k, x=540 + aim[0] * 540, y=880 + aim[1] * 540, sy=land, out=out)); s.sfx("swish1", up - .04, .30); s.sfx("whoosh1", dive - .12, .42); s.sfx("thump", dive + .02, .5); s.sfx("riser1", 0, .10); return ids
    def stack(s, lines, at, x=760, y=1330, size=150): "The words that pile up on the card after the dive."; s.front_card = getattr(s, "front_card", []); f = s.front; s.front = s.front_card; r = s.lockup(lines, x, y, size, at, enter="stack", knock=14, fill="url(#cream)"); s.front = f; [s.sfx("pop2", t, .7) for t in at]; return r

    # ---- write the page
    def save(s, music=None, music_from=0, music_lufs=-31):
        import gradient; p, v = s.p, s.v; os.makedirs("assets", exist_ok=True); gradient.make("assets/stage.png", **s.grad); gradient.paper("assets/paper.jpg", s.pal[2])
        rd = lambda q: open(f"{SK}/engine/{q}").read(); a, b = v["fade"]; ss = lambda u: 1 - u * u * (3 - 2 * u); st = ",".join(f"rgba(0,0,0,{ss(u / 16):.4f}) {a + (b - a) * u / 16:.0f}px" for u in range(17))
        cream = '<defs><pattern id="cream" patternUnits="userSpaceOnUse" x="-200" y="-200" width="1100" height="700"><image href="assets/cream.jpg" width="1100" height="700" preserveAspectRatio="none"/></pattern></defs>'
        vid = lambda i, f, top, h: f'<div class="plate" id="{i}" data-layout-allow-occlusion style="width:{p["w"]}px;height:{p["h"]}px"><video id="{i}v" class="clip" src="assets/v/{f}" muted playsinline data-start="0" data-duration="{s.dur}" data-track-index="{1 if i == "plate" else 2}" data-layout-allow-occlusion style="top:{top}px;width:{p["w"]}px;height:{h}px"></video></div>'
        card = f'<div class="fill" id="card" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion><div id="cardcam"><img id="paper" src="assets/paper.jpg" alt=""><svg width="0" height="0" style="position:absolute">{cream}</svg>{"".join(s.card_)}</div>{"".join(getattr(s, "front_card", []))}</div>' if hasattr(s, "card_") else ""
        dur = lambda n: float(sp.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"assets/audio/{n}.wav"], capture_output=True, text=True).stdout)
        D = {n: dur(n) for n in {q[0] for q in s.S}}; au = "".join(f'<audio id="fx{i}" src="assets/audio/{n}.wav" data-start="{max(0, t):.3f}" data-duration="{min(D[n], s.dur - max(0, t)):.3f}" data-volume="{g}" data-track-index="{20 + i % 8}"></audio>\n' for i, (n, t, g) in enumerate(sorted(s.S, key=lambda q: q[1])) if t < s.dur - .05)
        if music:
            from footage import ff, lufs; src = music if os.path.exists(music) else f"{os.path.dirname(SK)}/reels-shared/kit/music/{music}"
            ff("-ss", music_from, "-t", s.dur, "-i", src, "-ar", 48000, "-ac", 2, "work/bed.wav"); ff("-i", "work/bed.wav", "-af", f"volume={music_lufs - lufs('work/bed.wav')[0]:.2f}dB,afade=t=in:d=0.05,afade=t=out:st={s.dur - .5}:d=0.5", "assets/audio/bed.wav")
            au += f'<audio id="bed" src="assets/audio/bed.wav" data-start="0" data-duration="{s.dur}" data-volume="1" data-track-index="11"></audio>'
        o = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=1080, height=1920"><title>{html.escape(s.c["title"])}</title><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>:root{{--ground:{s.ground};--line:{s.pal[4]};--fade:linear-gradient(180deg,{st})}}
{rd("backdrop.css")}</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="{s.dur}" data-width="1080" data-height="1920">
<div class="fill" id="scene">{vid("plate", "me.mp4", 0, p["h"])}<div class="topshade" id="topshade" data-layout-allow-occlusion></div>
<div class="fill" id="behind" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion>{"".join(s.behind)}</div>
<div class="fill" id="stage" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion><div class="fill" id="lens"><div id="world"><div id="grad"><img src="assets/stage.png" alt=""></div>{"".join(s.world)}</div></div></div>
{vid("head", "head.webm", p["top"][0], p["top"][1])}<svg width="0" height="0" style="position:absolute"><filter id="smear" color-interpolation-filters="sRGB" x="0" y="0" width="1" height="1"><feGaussianBlur id="smearb" stdDeviation="0 0" edgeMode="duplicate"/></filter><filter id="smearA" color-interpolation-filters="sRGB" x="0" y="0" width="1" height="1"><feGaussianBlur id="smearAb" stdDeviation="0 0" edgeMode="duplicate"/></filter><filter id="smearC" color-interpolation-filters="sRGB" x="0" y="-.1" width="1" height="1.2"><feGaussianBlur id="smearCb" stdDeviation="0 0"/></filter></svg><div class="shade" id="shade" data-layout-allow-occlusion></div>
<div class="fill" id="front" data-layout-allow-overflow data-layout-allow-overlap data-layout-allow-occlusion>{"".join(s.front)}</div></div>{card}
<audio id="vo" src="assets/audio/voice.wav" data-start="0" data-duration="{s.dur}" data-volume="1" data-track-index="10"></audio>
{au}</div><script>const VIEW={json.dumps(s.view_)},FY=480,FC=900,END={s.dur};let FANR=200;
{rd("backdrop.js")}
{chr(10).join(s.J)}
tl.set({{}},{{}},END);window.__timelines=window.__timelines||{{}};window.__timelines.main=tl;</script></body></html>'''
        open("index.html", "w").write(o); json.dump(dict(boxes=s.boxes, sfx=sorted(s.S, key=lambda q: q[1]), views=s._views), open("work/film.json", "w"), indent=0); print(f"built {s.dur:.2f} s: {len(s.J)} moves, {len(s.S)} sounds")
