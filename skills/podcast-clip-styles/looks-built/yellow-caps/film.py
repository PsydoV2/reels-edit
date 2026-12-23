"""The "yellow caps" look on an invented house painter's transcript (words.json): 9:16, 60 fps, 16.33 s.
One footage scene on the kit; the sub-scenes and their changes are in film.js.

CLOCK: every time written in this file and in film.js is S = 1/3 s later than the film's own time: written 2.62 is film 2.287.
W(), the sounds and film.js subtract S. words.json is in film time. For a new film set S = 0 here and T0 = 0 in film.js.

The camera slides that make room for the torn photographs are baked into the footage (project.json "media" -> "slide"),
because a slide has to move the room and not only the speaker. assets/v/olda.mp4 is the shot before the first paper sweep.

    python3 clip.py template yellow-caps        copies this into a project with stand-in footage and builds it
"""
import math, os, random, sys, pathlib
sys.path.insert(0, os.environ.get("CLIP_KIT") or str(pathlib.Path.home() / ".claude/skills/podcast-clip-styles"))
from kit.page import Film

f = Film(__file__)
f.opening = "none"
f.font("Arch", "Archivo-Variable.ttf", weight="100 900")      # Archivo variable (Google Fonts, OFL): width 125 for the captions
f.font("Bebas", "BebasNeue-Regular.ttf")                      # Bebas Neue (in the kit): labels on the pictures

Y = "#F4E21C"; INK = "#141416"; S = 1 / 3


def W(pairs, cls="w"):
    """words that each appear on the frame they are said: [("need", 1.47), ("any", 1.73)]"""
    return " ".join(f'<span class="{cls}" data-t="{t - S:.3f}">{w}</span>' for w, t in pairs)


def torn(ctrl, side, seed, H=1060, Wd=620):
    """a torn paper edge down a picture: ctrl = [(y, x)] in the panel's own px. Returns (photo polygon, paper polygon);
    the paper shows past the photo by a ragged white strip on the side that faces the speaker."""
    R = random.Random(seed); ys = list(range(0, H + 1, 9)); ph = []; pa = []; slow = 0; lip = 16
    for y in ys:
        i = max(j for j in range(len(ctrl)) if ctrl[j][0] <= y); a, b = ctrl[i], ctrl[min(i + 1, len(ctrl) - 1)]
        q = 0 if b[0] == a[0] else (y - a[0]) / (b[0] - a[0]); q = q * q * (3 - 2 * q); x = a[1] + (b[1] - a[1]) * q
        slow = 0.8 * slow + 0.2 * R.uniform(-22, 22); lip = min(30, max(8, lip + R.uniform(-5, 5)))
        xp = x + slow + R.uniform(-2.5, 2.5); ph.append((xp, y)); pa.append((xp - side * (lip + R.uniform(-3, 3)), y))
    far = Wd if side > 0 else 0
    poly = lambda pts: "polygon(" + ",".join(f"{x:.1f}px {y}px" for x, y in pts + [(far, H), (far, 0)]) + ")"
    return poly(ph), poly(pa)


def edge(L, seed, lean=0.0, lip=(18, 50), step=10):
    """a torn line L px long for a full-frame paper sweep: [(s, d, w)] = distance along it, sideways wander, width of the white paper lip there"""
    R = random.Random(seed); p1, p2 = R.uniform(0, 6.28), R.uniform(0, 6.28); slow = 0.0; w = sum(lip) / 2; out = []
    for sx in range(-30, L + 31, step):
        slow = 0.82 * slow + 0.18 * R.uniform(-30, 30); w = min(lip[1], max(lip[0], w + R.uniform(-7, 7)))
        d = lean * (sx / L - 0.5) + 26 * math.sin(sx / 150 + p1) + 12 * math.sin(sx / 61 + p2) + slow + R.uniform(-3, 3)
        out.append((sx, d, w + R.uniform(-4, 4)))
    return out

OV = 26          # the paper lip also laps this far back over the edge it leads, so the edge under it never shows as a hard line when the sweep is fast
P = lambda pts: "polygon(" + ",".join(f"{x:.1f}px {y:.1f}px" for x, y in pts) + ")"
def sweep_v(seed, lean, side):
    """vertical torn edge at local x = 0 of the 1262 x 2282 overscan box. Returns (region on the left of it, paper lip on `side`: +1 right, -1 left)"""
    e = edge(2282, seed, lean)
    return P([(-9000, -40)] + [(d, y) for y, d, w in e] + [(-9000, 2330)]), P([(d - side * OV, y) for y, d, w in e] + [(d + side * w, y) for y, d, w in reversed(e)])
def sweep_h(seed, lean):
    """horizontal torn edge at local y = 0. Returns (region below it, paper lip above it)"""
    e = edge(1262, seed, lean)
    return P([(-40, 9000)] + [(x, d) for x, d, w in e] + [(1300, 9000)]), P([(x, d + OV) for x, d, w in e] + [(x, d - w) for x, d, w in reversed(e)])
R1, S1 = sweep_v(41, 170, -1); R2, S2 = sweep_v(57, -150, 1); R3, S3 = sweep_h(73, 110)


def panel(pid, left, img, imgleft, ctrl, side, seed, label, lx, ly, uw):
    photo, paper = torn(ctrl, side, seed)
    return f'''<div class="sld" id="{pid}s"><div class="pan" style="left:{left}px"><div class="panm">
  <div class="paper" style="clip-path:{paper}"></div>
  <div class="photo" style="clip-path:{photo}"><img id="{pid}i" src="assets/img/{img}" style="left:{imgleft}px" alt=""></div></div>
  <div class="plab" style="left:{lx}px;top:{ly}px">{label}<i class="ul" id="{pid}u" style="width:{uw}px"></i></div></div></div>'''


# ---------------- the list of neighbours (first names only, made up; no numbers, prices or claims)
ROWS = [("Maya", "Maple St · exterior"), ("Owen", "Birch Ave · interior"), ("Priya", "Cedar Ln · cabinets"), ("Leo", "Oak Ct · exterior"), ("Hannah", "Willow Rd · trim"),
        ("Marcus", "Aspen Way · deck"), ("Elena", "Juniper Dr · interior"), ("Theo", "Linden Pl · fence"), ("Nora", "Poplar St · exterior"), ("Sam", "Hazel Ave · interior"), ("Ivy", "Alder Ct · trim")]
LIT = 3


def row(i, lit=False):
    n, s = ROWS[i]; y = 520 + 154 * i
    thumb = '<img class="avh" id="avh" src="assets/img/house-model.webp" alt="">' if i == 0 and not lit else ""      # the scanned house lands in the first row
    return (f'<div class="row{" litrow" if lit else ""}" {"id=litrow" if lit else f"id=row{i}"} style="top:{y}px"><div class="av">{n[0]}{thumb}</div><div class="nm">{n}</div><div class="sb">{s}</div>'
            f'<div class="pill"><span class="p0"{"" if lit else f" id=p0_{i}"}>New</span><span class="p1"{"" if lit else f" id=p1_{i}"}>Booked</span></div></div>')


def brackets(bid, x0, y0, x1, y1, L=64, w=5):
    """four corner brackets that draw on stroke by stroke (film.js: K.draw)"""
    c = [f"M{x0},{y0 + L} L{x0},{y0} L{x0 + L},{y0}", f"M{x1 - L},{y0} L{x1},{y0} L{x1},{y0 + L}", f"M{x1},{y1 - L} L{x1},{y1} L{x1 - L},{y1}", f"M{x0 + L},{y1} L{x0},{y1} L{x0},{y1 - L}"]
    return f'<svg id="{bid}" class="bksvg" width="10" height="10">' + "".join(f'<path class="bk" pathLength="1" d="{d}" stroke-width="{w}"/>' for d in c) + "</svg>"


BROWSER = f'''<div class="bbar"><i></i><i></i><i></i><div class="addr"><b></b></div></div>
<div class="bhero"><img class="heroimg" src="assets/img/painted-house.jpg" alt=""></div>
<div class="bh1"></div><div class="bl" style="top:596px;width:560px"></div><div class="bl" style="top:626px;width:470px"></div>
<div class="btn"><b></b></div><div class="btn2"></div>
<div class="tile" style="left:44px"></div><div class="tile" style="left:276px"></div><div class="tile" style="left:508px"></div>'''
CURSOR = '<svg id="cur" width="46" height="60" viewBox="0 0 23 30"><path d="M2 2 L2 24 L8 18.5 L12.2 28 L16 26.3 L11.8 17 L20 17 Z" fill="#141416" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg>'

# the three cards over the chest: 246 x 305, 14 px apart, inside the phone safe area (x 112-878). The first is the website window itself, shrunk.
CW, CH, CTOP, CL = 246, 305, 1172, (112, 372, 632); CS = CW / 794; BWX, BWY = 160, 456
BWFIN = (CL[0] + CW / 2 - BWX - 380 * CS, CTOP + 984 * CS / 2 - BWY - 475 * CS)       # where the window group ends up (translate, at scale CS)
CARD2 = '<img src="assets/img/phone.jpg" alt="">'; CARD3 = '<img src="assets/img/cards.jpg" alt="">'
TAG = lambda x, html, cls="", tid="": f'<div class="tag {cls}" {f"id={tid}" if tid else ""} style="left:{x}px"><b>{html}</b></div>'
WTAG = lambda html, tid="": f'<div class="tag tagw" {f"id={tid}" if tid else ""}><b>{html}</b></div>'      # the WEBSITE label rides on the window from the word on, and stays as the card's label
YL = lambda pairs, gid, cls="cy": f'<span class="yw"><span class="ln {cls}">{W(pairs)}</span><span class="ln {cls} glw" id="{gid}">' + " ".join(f'<span class="g">{w}</span>' for w, _ in pairs) + "</span></span>"

# the same three cards and caption once more, cut into horizontal slices: they leave in a slice glitch at the end
NS = 10; Y0, Y1 = 1108, 1580
def glitch_copy():
    inner = (f'<div class="bwg" style="transform:translate({BWFIN[0]:.2f}px,{BWFIN[1]:.2f}px) scale({CS:.5f})">{WTAG("WEBSITE")}<div class="bw" style="border-radius:64px;box-shadow:0 0 0 17px #fff,0 58px 140px rgba(0,0,0,.42)">{BROWSER}</div></div>'
             f'<div class="card" style="left:{CL[1]}px;opacity:1">{CARD2}</div><div class="card" style="left:{CL[2]}px;opacity:1">{CARD3}</div>'
             + TAG(CL[1], "PHONE NUMBER") + TAG(CL[2], "BUSINESS CARDS")
             + '<div class="cap" style="top:1492px;left:-20px"><span class="ln cy cy2">REALLY NICE</span></div>')
    h = (Y1 - Y0) / NS
    return "".join(f'<div class="gs" id="gs{i}" style="clip-path:inset({Y0 + i * h:.1f}px -200px {1920 - (Y0 + (i + 1) * h):.1f}px -200px)">{inner}</div>' for i in range(NS))

RM = random.Random(5)
MOTES = "".join(f'<i class="mote" id="mo{i}" style="left:{RM.uniform(40, 1040):.0f}px;top:{RM.uniform(200, 2600):.0f}px;width:{(d := RM.uniform(4, 11)):.1f}px;height:{d:.1f}px;opacity:{RM.uniform(0.35, 0.85):.2f};filter:blur({RM.uniform(0.6, 2.4):.1f}px);background:{"#fff" if i % 3 else "rgba(120,120,132,.55)"}"></i>' for i in range(20))

f.css(f'''
:root{{--accent:{Y}}}
#FG{{position:absolute;left:0;top:0;width:1080px;height:1920px}}
/* ---- captions: a light white line in wide caps, the key words under it in heavy yellow */
.cap{{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap;line-height:1;font-family:Arch;text-transform:uppercase}}
.ln{{display:inline-block}} .w{{display:inline-block;opacity:0}} .g{{display:inline-block}}
.cw{{font-size:48px;font-variation-settings:"wdth" 125,"wght" 340;letter-spacing:.012em;color:#fff;text-shadow:0 3px 14px rgba(0,0,0,.6),0 1px 2px rgba(0,0,0,.5)}}
.cy{{font-size:72px;font-variation-settings:"wdth" 125,"wght" 860;letter-spacing:-.01em;color:{Y};text-shadow:0 5px 22px rgba(0,0,0,.62),0 2px 3px rgba(0,0,0,.5),0 0 30px rgba(244,226,28,.26)}}
.cy2{{font-size:70px}}
.yw{{position:relative;display:inline-block}}
.glw{{position:absolute;left:0;top:0;color:#FFFEEA;text-shadow:none;opacity:0}}       /* the light that crosses the yellow words once: the same words in near-white, shown through a moving band */
.cgrp{{position:absolute;inset:0}}
#shade{{position:absolute;left:90px;top:1040px;width:900px;height:380px;background:radial-gradient(ellipse 50% 50% at 50% 50%,rgba(0,0,0,.36),rgba(0,0,0,.2) 45%,rgba(0,0,0,0) 100%);opacity:0}}
/* ---- the pictures behind the speaker: a photograph with a torn white paper edge on the side that faces the speaker */
.sld{{position:absolute;left:0;top:0;width:1080px;height:1920px;opacity:0}}
.pan{{position:absolute;top:-20px;width:620px;height:1060px;filter:drop-shadow(0 10px 26px rgba(0,0,0,.46))}}
.panm{{position:absolute;inset:0;-webkit-mask-image:linear-gradient(to bottom,#000 60%,transparent 86%);mask-image:linear-gradient(to bottom,#000 60%,transparent 86%)}}
.paper{{position:absolute;inset:0;background:url(assets/img/paper.jpg) 0 0/360px 360px}}
.photo{{position:absolute;inset:0;background:#222}} .photo img{{position:absolute;top:0;width:700px;height:933px;transform-origin:50% 40%}}
.plab{{position:absolute;font-family:Bebas;font-size:78px;line-height:.92;color:#fff;white-space:nowrap;text-shadow:0 3px 16px rgba(0,0,0,.7),0 1px 3px rgba(0,0,0,.55)}}
.ul{{display:block;height:5px;margin-top:8px;border-radius:3px;background:{Y};transform-origin:0 50%;transform:scaleX(0);box-shadow:0 2px 10px rgba(0,0,0,.45)}}
#cutw{{position:absolute;inset:-181px -91px;overflow:hidden;opacity:0}}
#cutc,#oac{{position:absolute;left:91px;top:181px;width:1080px;height:1920px;transform-origin:0 0}}
#cut,#olda{{position:absolute;left:-91px;top:-181px;width:1262px;height:2282px;object-fit:cover;object-position:50% 50%}}
/* ---- the full-frame paper sweeps: a clip region with a torn edge slides across (.swc), what is inside it stays put (.swi slides back) */
.swc{{position:absolute;inset:-181px -91px;opacity:0}} .swi{{position:absolute;inset:0}}
.strip{{position:absolute;inset:0}} .strip i{{position:absolute;inset:-340px;background:url(assets/img/paper.jpg) 0 0/420px 420px}}      /* the paper itself is larger than the box, so the lip can lie outside it */
.shw{{position:absolute;inset:0}}      /* its shadow and its motion blur are set in film.js */
/* ---- the cutaway ground: a light grey studio */
.gnd{{position:absolute;inset:0;overflow:hidden;transform-origin:50% 45%;background:radial-gradient(ellipse 80% 60% at 50% 40%,#F6F6F7 0%,#E9E9EA 52%,#D6D6D9 100%)}}
#vig{{position:absolute;inset:0;background:radial-gradient(ellipse 78% 62% at 50% 45%,rgba(0,0,0,0) 52%,rgba(38,38,52,.17) 100%)}}
#motes{{position:absolute;left:91px;top:181px;width:1080px;height:1920px}} .mote{{position:absolute;border-radius:50%}}
.fr{{position:absolute;left:91px;top:181px;width:1080px;height:1920px}}
#LW,#LW2{{position:absolute;inset:0}} #rows,#rows2{{position:absolute;inset:0}}
#hdr{{top:384px;font-size:74px;font-variation-settings:"wdth" 125,"wght" 860;letter-spacing:-.01em;color:{INK}}}
.row{{position:absolute;left:150px;width:750px;height:132px;border-radius:30px;background:#fff;box-shadow:0 8px 26px rgba(24,24,40,.09),0 1px 2px rgba(24,24,40,.06);font-family:Arch}}
.av{{position:absolute;left:28px;top:28px;width:76px;height:76px;border-radius:50%;background:#E4E4E7;color:{INK};font-size:31px;font-variation-settings:"wdth" 112,"wght" 700;line-height:76px;text-align:center;overflow:hidden}}
.avh{{position:absolute;left:5px;top:10px;width:66px;height:56.5px;opacity:0}}
.nm{{position:absolute;left:128px;top:30px;font-size:32px;font-variation-settings:"wdth" 110,"wght" 700;color:{INK};line-height:1}}
.sb{{position:absolute;left:128px;top:77px;font-size:24px;font-variation-settings:"wdth" 104,"wght" 430;color:#8C8C93;line-height:1}}
.pill{{position:absolute;right:28px;top:40px;width:154px;height:52px}}
.pill span{{position:absolute;inset:0;border-radius:26px;font-size:22px;font-variation-settings:"wdth" 108,"wght" 650;line-height:52px;text-align:center}}
.p0{{background:#EFEFF1;color:#8C8C93}} .p1{{background:#DDF6E4;color:#17994A;opacity:0}}
.litrow .p0{{opacity:0}} .litrow .p1{{opacity:1}}
#dk{{position:absolute;inset:0;background:radial-gradient(ellipse 75% 55% at 50% 45%,rgba(14,14,17,.80),rgba(5,5,7,.95));opacity:0}}
#LW2{{opacity:0}}
/* ---- the house model at the start of the cutaway: brackets draw on, thin scan lines pass down it, then it shrinks into the first row */
#HS{{position:absolute;left:240px;top:640px;width:600px;height:514px;transform-origin:50% 50%}}
#hp{{position:absolute;inset:0;transform-origin:50% 60%}} #house{{position:absolute;left:0;top:0;width:600px;height:514px}}
#hsh{{position:absolute;left:30px;top:452px;width:540px;height:74px;border-radius:50%;background:radial-gradient(ellipse 50% 50% at 50% 50%,rgba(20,20,34,.34),rgba(20,20,34,.14) 55%,rgba(20,20,34,0) 100%);filter:blur(6px)}}
#hscan{{position:absolute;inset:0;-webkit-mask:url(assets/img/house-model.webp) 0 0/100% 100% no-repeat;mask:url(assets/img/house-model.webp) 0 0/100% 100% no-repeat}}
#hlines{{position:absolute;inset:0;background:repeating-linear-gradient(to bottom,rgba(244,226,28,0) 0 9px,rgba(244,226,28,.95) 9px 11px,rgba(96,84,0,.34) 11px 12px)}}
#hbar{{position:absolute;left:0;top:0;width:600px;height:110px;background:linear-gradient(to bottom,rgba(244,226,28,0),rgba(244,226,28,.2) 60%,rgba(244,226,28,.5));border-bottom:4px solid {Y}}}
.bksvg{{left:0;top:0}} .bk{{fill:none;stroke:{Y};stroke-linecap:square;stroke-linejoin:miter}}
#wsh{{position:absolute;left:170px;top:1392px;width:740px;height:90px;border-radius:50%;background:radial-gradient(ellipse 50% 50% at 50% 50%,rgba(20,20,34,.30),rgba(20,20,34,.12) 55%,rgba(20,20,34,0) 100%);filter:blur(8px);opacity:0}}
/* ---- the website: a browser window with no address and no words; it shrinks into the first card */
.bwg,#BWg{{position:absolute;left:{BWX}px;top:{BWY}px;width:760px;height:950px;transform-origin:0 0}}
#BWt{{position:absolute;inset:0;transform-origin:50% 50%}}
.bw{{position:absolute;left:0;top:0;width:760px;height:950px;background:#fff;border-radius:28px;overflow:hidden;box-shadow:0 30px 90px rgba(20,20,34,.22),0 2px 6px rgba(20,20,34,.1)}}
.bbar{{position:absolute;left:0;top:0;width:760px;height:66px;background:#F1F1F2;border-bottom:2px solid #E2E2E5}}
.bbar i{{position:absolute;top:26px;width:14px;height:14px;border-radius:50%;background:#CFCFD4}} .bbar i:nth-child(1){{left:26px}} .bbar i:nth-child(2){{left:50px}} .bbar i:nth-child(3){{left:74px}}
.addr{{position:absolute;left:122px;right:34px;top:16px;height:34px;border-radius:17px;background:#fff;border:2px solid #E2E2E5}} .addr b{{position:absolute;left:22px;top:11px;width:170px;height:8px;border-radius:4px;background:#D3D3D8}}
.bhero{{position:absolute;left:0;top:66px;width:760px;height:428px;overflow:hidden}} .heroimg{{position:absolute;left:0;top:0;width:760px;height:428px;transform-origin:50% 60%}}
.bh1{{position:absolute;left:44px;top:536px;width:400px;height:34px;border-radius:8px;background:{INK}}}
.bl{{position:absolute;left:44px;height:14px;border-radius:7px;background:#D8D8DC}}
.btn{{position:absolute;left:44px;top:676px;width:250px;height:74px;border-radius:37px;background:{Y};box-shadow:0 8px 20px rgba(200,180,0,.28)}} .btn b{{position:absolute;left:70px;top:31px;width:110px;height:12px;border-radius:6px;background:rgba(20,20,22,.62)}}
.btn2{{position:absolute;left:314px;top:676px;width:190px;height:74px;border-radius:37px;border:3px solid #D8D8DC}}
.tile{{position:absolute;top:794px;width:208px;height:170px;border-radius:18px;background:#EDEDF0}}
#scan{{position:absolute;left:0;top:0;width:760px;height:260px;background:linear-gradient(to bottom,rgba(244,226,28,0),rgba(244,226,28,.07) 40%,rgba(244,226,28,.18) 75%,rgba(244,226,28,.38));border-bottom:5px solid {Y};box-shadow:0 0 26px rgba(244,226,28,.8);opacity:0}}
#tint{{position:absolute;inset:0;background:rgba(244,226,28,.13);opacity:0}}
#cur{{position:absolute;left:0;top:0;opacity:0}}
#rip{{position:absolute;left:149px;top:693px;width:40px;height:40px;border-radius:50%;border:4px solid {Y};box-shadow:0 0 0 1.5px rgba(20,20,22,.14);opacity:0}}
.gl{{position:absolute;left:0;top:-10%;width:55%;height:120%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.78) 50%,rgba(255,255,255,0));opacity:0;pointer-events:none}}
/* ---- the three cards over the chest */
#cardsG{{position:absolute;inset:0}}
.card{{position:absolute;top:{CTOP}px;width:{CW}px;height:{CH}px;border-radius:20px;border:5px solid #fff;overflow:hidden;background:#fff;box-shadow:0 18px 44px rgba(0,0,0,.44);opacity:0}}
.card img{{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover}}
.tag{{position:absolute;top:{CTOP - 52}px;width:{CW}px;height:40px;text-align:center;transform-origin:50% 100%}}
.tag b{{display:inline-block;height:40px;padding:0 13px;border-radius:11px;background:#111113;color:#fff;font-family:Arch;font-weight:normal;font-size:19px;font-variation-settings:"wdth" 118,"wght" 700;line-height:40px;letter-spacing:.03em;white-space:nowrap;box-shadow:0 4px 12px rgba(0,0,0,.35)}}
.tagw{{left:{380 - CW / CS / 2:.1f}px;top:{-17 - 52 / CS:.1f}px;width:{CW / CS:.1f}px;height:{40 / CS:.1f}px}}        /* the same label in the window's own (larger) units */
.tagw b{{height:{40 / CS:.1f}px;padding:0 {13 / CS:.1f}px;border-radius:{11 / CS:.1f}px;font-size:{19 / CS:.2f}px;line-height:{40 / CS:.1f}px;box-shadow:0 {4 / CS:.0f}px {12 / CS:.0f}px rgba(0,0,0,.35)}}
.tagl{{opacity:0}} .tag .w{{opacity:0}}
#shade2{{position:absolute;left:60px;top:1050px;width:900px;height:620px;background:radial-gradient(ellipse 50% 50% at 50% 50%,rgba(0,0,0,.3),rgba(0,0,0,.16) 50%,rgba(0,0,0,0) 100%);opacity:0}}
#GL{{position:absolute;inset:0;opacity:0}} .gs{{position:absolute;inset:0}} .gs .tag{{opacity:1}}
#endl{{position:absolute;left:0;top:0;width:1080px;height:3px;background:{Y};box-shadow:0 0 10px 1px rgba(244,226,28,.5);opacity:0;z-index:8}}
#endl::before{{content:"";position:absolute;left:0;right:0;bottom:3px;height:64px;background:linear-gradient(to bottom,rgba(244,226,28,0),rgba(244,226,28,.13))}}      /* a faint trail above the line */
''')

f.scene("A", f'''
<div id="FG">
  <div id="BH">
    {panel("pR", 520, "brushes.jpg", 20, [(0, 80), (170, 120), (420, 192), (720, 180), (1060, 135)], 1, 11, W([("PAINT", 2.62)]) + "<br>" + W([("BRUSHES", 2.90)]), 222, 316, 208)}
    {panel("pL", -140, "truck.jpg", 35, [(0, 610), (170, 572), (420, 502), (720, 512), (1060, 550)], -1, 23, W([("A", 4.70), ("TRUCK", 4.86)]), 262, 316, 196)}
  </div>
  <div id="cutw"><div id="cutc"><video id="cut" class="clip" src="assets/v/cut.webm" muted playsinline data-start="{2.20 - S - 0.0007:.4f}" data-duration="4.08" data-media-start="0" data-track-index="2"></video></div></div>
  <!-- the first paper sweep: the old shot stays on the far side of a torn edge that crosses the frame -->
  <div class="swc" id="oa" style="clip-path:{R1}"><div class="swi" id="oai"><div id="oac"><video id="olda" class="clip" src="assets/v/olda.mp4" muted playsinline data-start="{2.10 - S - 0.0007:.4f}" data-duration="0.98" data-media-start="0" data-track-index="3"></video></div></div></div>
  <div class="swc" id="sw1"><div class="shw"><div class="strip" style="clip-path:{S1}"><i></i></div></div></div>

  <div id="shade"></div>
  <div class="cgrp" id="c1">
    <div class="cap" style="top:1130px"><span class="ln cw">{W([("YOU", 0.40), ("REALLY", 0.50), ("DON&rsquo;T", 0.73)])}</span></div>
    <div class="cap" style="top:1184px">{YL([("NEED", 1.47), ("ANY", 1.73), ("NEW", 1.98)], "gy1")}</div>
  </div>
  <div class="cgrp" id="c2">
    <div class="cap" style="top:1130px"><span class="ln cw">{W([("NOT", 5.50), ("IN", 5.72)])}</span></div>
    <div class="cap" style="top:1184px">{YL([("WEEK", 5.92), ("ONE", 6.06)], "gy2")}</div>
  </div>
  <div class="cgrp" id="c3">
    <div class="cap" style="top:1130px"><span class="ln cw">{W([("WHAT", 6.73), ("I&rsquo;D", 6.83), ("DO", 7.00)])}</span></div>
    <div class="cap" style="top:1184px">{YL([("IS", 7.60), ("SIMPLE", 7.90)], "gy3")}</div>
  </div>

  <!-- the grey studio: it comes in behind a torn paper edge (Gc2, left to right) and leaves behind another (Gc3, top to bottom) -->
  <div class="swc" id="Gc2" style="clip-path:{R2}"><div class="swi" id="Gi2"><div class="swi" id="Gc3" style="clip-path:{R3}"><div class="swi" id="Gi3">
  <div class="gnd" id="G">
    <div id="vig"></div><div id="motes">{MOTES}</div>
    <div class="fr">
      <div id="wsh"></div>
      <div id="LW">
        <div id="rows"><div class="cap" id="hdr">{W([("MEET", 8.84), ("NEIGHBORS", 9.26)])}</div>{"".join(row(i) for i in range(len(ROWS)))}</div>
      </div>
      <div id="HS"><div id="hsh"></div><div id="hp"><img id="house" src="assets/img/house-model.webp" alt=""><div id="hscan"><div id="hlines"></div><div id="hbar"></div></div></div></div>
      {brackets("hbrk", 196, 596, 884, 1196)}
    </div>
    <div id="dk"></div>
    <div class="fr"><div id="LW2"><div id="rows2">{row(LIT, True)}</div></div></div>
  </div>
  </div></div></div></div>
  <div class="swc" id="sw2"><div class="shw"><div class="strip" style="clip-path:{S2}"><i></i></div></div></div>
  <div class="swc" id="sw3"><div class="shw"><div class="strip" style="clip-path:{S3}"><i></i></div></div></div>

  <div id="shade2"></div>
  <div id="cardsG">
    <div id="BWs" class="sld"><div id="BWg"><div id="BWt">
      {WTAG(W([("WEBSITE", 11.20)]), "t1")}
      {brackets("wbrk", -32, -32, 792, 982, 66, 5)}
      <div class="bw" id="BW">{BROWSER}<div id="tint"></div><div id="scan"></div><div id="rip"></div>{CURSOR}<div class="gl" id="gl1"></div></div>
    </div></div></div>
    <div class="card" id="k2" style="left:{CL[1]}px">{CARD2}<div class="gl" id="gl2"></div></div>
    <div class="card" id="k3" style="left:{CL[2]}px">{CARD3}<div class="gl" id="gl3"></div></div>
    {TAG(CL[1], W([("PHONE", 13.10), ("NUMBER", 13.28)]), "tagl", "t2")}
    {TAG(CL[2], W([("BUSINESS", 15.45), ("CARDS", 15.84)]), "tagl", "t3")}
    <div class="cap" id="c4" style="top:1492px;left:-20px">{YL([("REALLY", 14.90), ("NICE", 15.24)], "gy4", "cy cy2")}</div>
  </div>
  <div id="GL">{glitch_copy()}</div>
</div>
''', drift=0)
f.over('<div id="endl"></div>')      # the last beat: a thin yellow scan line passes down the frame as it goes out of focus

# ---------------- sound: soft whooshes and a paper rustle on the paper sweeps and panels, ticks on the pills and the button, a low riser into the cutaway
for t, v in ((2.56, 0.10), (4.42, 0.07), (5.56, 0.06), (8.42, 0.12), (11.04, 0.12), (12.76, 0.10)): f.sfx("whoosh_soft", t - S, v)
for t, v in ((2.50, 0.11), (4.30, 0.08), (8.38, 0.11), (12.70, 0.09)): f.sfx("rustle", t - S, v)
f.sfx("swish-1", 6.64 - S, 0.05); f.sfx("riser-1", 8.30 - S, 0.09)
f.sfx("tick-2", 8.56 - S, 0.06); f.sfx("swish-2", 9.36 - S, 0.07)
for t in (9.56, 9.68, 9.80, 9.92, 10.04): f.sfx("tick-1", t - S, 0.10)
f.sfx("tick-2", 10.28 - S, 0.06); f.sfx("tick-2", 11.34 - S, 0.05); f.sfx("swish-1", 11.78 - S, 0.05); f.sfx("tick-1", 12.06 - S, 0.15)
f.sfx("pop-1", 13.06 - S, 0.10); f.sfx("pop-2", 13.10 - S, 0.16); f.sfx("pop-2", 15.45 - S, 0.16); f.sfx("swish-2", 16.40 - S, 0.12)
f.music()
f.write()
