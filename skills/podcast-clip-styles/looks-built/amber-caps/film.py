"""The "amber caps" look on an invented music teacher's transcript (words.json): 16:9, 25 fps, 18.96 s.
One footage scene on the kit; the four sub-scenes and their three soft changes are written in film.js.

    python3 clip.py template amber-caps        copies this into a project with stand-in footage and builds it
"""
import os, sys, pathlib
sys.path.insert(0, os.environ.get("CLIP_KIT") or str(pathlib.Path.home() / ".claude/skills/podcast-clip-styles"))
from kit.page import Film

f = Film(__file__)
f.opening = "none"
f.font("SixCapsX", "SixCaps.ttf")
f.font("SyneX", "Syne-Var.ttf", weight="400 800")
f.font("ITight", "InterTight-Variable.ttf", weight="100 900")
f.font("MarkerX", "PermanentMarker-Regular.ttf")
f.font("RockX", "RockSalt-Regular.ttf")
f.font("CaveatH", "Caveat-700-latin.woff2")

# ---- where the footage sits: source point (u, v) -> frame point (X, Y) at zoom s. The plate is 2282.7 x 1284 px at s = 1.
PW, PH, PX0, PY0, FU, FV = 2282.7, 1284.0, -181.35, -102.0, 0.56, 0.34          # (FU, FV) = the face, the same numbers as in film.js
def place(s, u, v, X, Y): return [X - s * (u * PW + PX0), Y - s * (v * PH + PY0), s]
REF2 = place(1.20, FU, FV, 960, 430)              # scene 2: the speaker centred, the tall words behind the head
def unzoom(r): return f"transform-origin:0 0;transform:translate({-r[0] / r[2]:.2f}px,{-r[1] / r[2]:.2f}px) scale({1 / r[2]:.5f})"

def W(pairs, cls="w"):
    """words that each appear on the frame they are said: [("I", 0.22), ("nervous", 0.52, "hl")]"""
    out = []
    for p in pairs:
        w, t = p[0], p[1]; hl = len(p) > 2
        out.append(f'<span class="{cls}{" hlw" if hl else ""}" data-t="{t}">{"<i class=hl></i>" if hl else ""}<b>{w}</b></span>')
    return " ".join(out)

f.css('''
:root{--accent:#EF8B2C;--gold:#E7B964}
#root{color:#fff}
.grp,.ug{position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0}
.gnd{position:absolute;inset:-102px -162px;opacity:0;overflow:hidden} .fr{position:absolute;left:162px;top:102px;width:1920px;height:1080px}
.abs{position:absolute}
.lead{position:absolute;white-space:nowrap;font-family:SyneX;font-weight:600;font-size:46px;letter-spacing:-.012em;line-height:1.1;text-shadow:0 2px 14px rgba(0,0,0,.55)}
.w{display:inline-block;position:relative;opacity:0} .w b{font-weight:inherit;position:relative}
.hlw{margin:0 10px 0 9px} .hl{position:absolute;left:-9px;right:-9px;top:1px;bottom:-1px;background:var(--accent);border-radius:3px;transform-origin:0 50%}
.tall{position:absolute;white-space:nowrap;font-family:SixCapsX;font-size:430px;line-height:.86;letter-spacing:.012em;color:#fff;text-shadow:0 6px 30px rgba(0,0,0,.35)}
.tw{display:inline-block;opacity:0}
.caps{position:absolute;white-space:nowrap;font-family:ITight;font-weight:650;font-size:60px;letter-spacing:-.005em;line-height:1.06;text-transform:uppercase;text-shadow:0 2px 14px rgba(0,0,0,.5)}
.goldfill{background:linear-gradient(180deg,#FFF3BC 4%,#F6CF5E 34%,#C28A1F 58%,#8E5E10 70%,#F3D06E 96%);-webkit-background-clip:text;background-clip:text;color:transparent}
.gold{position:absolute;white-space:nowrap;font-family:ITight;font-weight:850;line-height:1;letter-spacing:-.025em;text-transform:uppercase;filter:drop-shadow(0 8px 22px rgba(0,0,0,.6)) drop-shadow(0 0 26px rgba(255,190,70,.22))}
.gold .tw{padding:0 .04em .06em 0}
.shadeL{position:absolute;inset:0;background:radial-gradient(62% 84% at 18% 44%,rgba(18,7,0,.7),rgba(18,7,0,0) 72%);opacity:0}

/* ---- 2 behind the head (these live inside the footage's own frame, under the cutout) */
#u2shade{background:radial-gradient(70% 80% at 50% 40%,rgba(8,8,10,.26),rgba(8,8,10,.55));opacity:0}
.behind{position:absolute;white-space:nowrap;font-family:SixCapsX;font-size:500px;line-height:.86;letter-spacing:.012em;color:#F7F4EE;text-shadow:0 10px 50px rgba(0,0,0,.4)}
.behind.gd{text-shadow:none;filter:drop-shadow(0 10px 30px rgba(0,0,0,.5))}
.ulead{position:absolute;white-space:nowrap;font-family:SyneX;font-weight:600;font-size:44px;letter-spacing:-.012em;line-height:1.1;text-shadow:0 2px 14px rgba(0,0,0,.6)}

/* ---- 3 the chalkboard */
#board{background:#6d4c33}
#bcam{position:absolute;left:0;top:0;width:1920px;height:1080px;transform-origin:0 0}
#wall{position:absolute;left:-600px;top:-500px;width:3120px;height:2080px;background:radial-gradient(60% 60% at 26% 62%,#C99A6C,#96673F 50%,#5e3d26 100%)}
#bd{position:absolute;left:230px;top:120px;width:1460px;height:720px;border-radius:6px;background:radial-gradient(60% 70% at 40% 45%,#366448,#2B5239 55%,#1F3F2C 100%);box-shadow:0 0 0 26px #8A4F22,0 0 0 30px #5c3212,inset 0 0 0 3px rgba(0,0,0,.35),inset 0 0 90px rgba(0,0,0,.4),0 40px 70px 20px rgba(40,18,4,.55)}
#bd:after{content:"";position:absolute;inset:0;background:radial-gradient(30% 22% at 30% 30%,rgba(255,255,255,.06),transparent),radial-gradient(34% 20% at 70% 66%,rgba(255,255,255,.05),transparent),radial-gradient(20% 30% at 84% 24%,rgba(0,0,0,.14),transparent)}
#dust{position:absolute;left:230px;top:120px;width:1460px;height:720px;opacity:.22;mix-blend-mode:soft-light}
#ledge{position:absolute;left:190px;top:866px;width:1540px;height:30px;border-radius:4px;background:linear-gradient(#B06A2E,#7a4318 60%,#4d280c);box-shadow:0 22px 30px rgba(30,12,2,.55)}
#sun{position:absolute;left:-600px;top:-500px;width:3120px;height:2080px;mix-blend-mode:soft-light;background:repeating-linear-gradient(118deg,rgba(255,214,150,.9) 0 150px,rgba(30,10,0,.5) 150px 196px);-webkit-mask-image:radial-gradient(30% 44% at 24% 74%,#000 25%,transparent 100%);mask-image:radial-gradient(30% 44% at 24% 74%,#000 25%,transparent 100%);filter:blur(14px)}
#shadow{position:absolute;left:-600px;top:-500px;width:3120px;height:2080px;background:radial-gradient(60% 70% at 88% 20%,rgba(20,8,0,.5),transparent 70%),radial-gradient(40% 50% at 4% 96%,rgba(20,8,0,.55),transparent 70%)}
.chk{position:absolute;white-space:nowrap;color:#F4F1E6;filter:url(#chalk)}
.chh{font-family:SyneX;font-weight:500;font-size:40px;letter-spacing:.06em;text-transform:uppercase;line-height:1}
.chw{font-family:CaveatH;font-size:160px;line-height:1;transform:rotate(-2deg);transform-origin:0 50%}
.cw{display:inline-block;opacity:0}
#bsvg{left:0;top:0;width:1920px;height:1080px}
#bsvg path{fill:none;stroke:#F4F1E6;stroke-width:5;stroke-linecap:round;stroke-linejoin:round}
#bsvg .dot{fill:#F4F1E6;stroke:none;opacity:0}

/* ---- 4 the hand lettering */
.rock{position:absolute;white-space:nowrap;font-family:RockX;font-size:40px;letter-spacing:.05em;text-transform:uppercase;line-height:1;color:#F6F1E7;text-shadow:0 2px 10px rgba(0,0,0,.6)}
#mys{position:absolute;white-space:nowrap;font-family:MarkerX;font-size:132px;line-height:1;letter-spacing:.02em;color:#F6F1E7;filter:drop-shadow(0 4px 16px rgba(0,0,0,.5));transform:rotate(-3deg);transform-origin:0 60%}
#osvg{left:0;top:0;width:1920px;height:1080px;filter:drop-shadow(0 4px 14px rgba(0,0,0,.4))}
#osvg path{fill:none;stroke:#F6F1E7;stroke-width:8;stroke-linecap:round;filter:url(#rough)}
''')

# ---- under the speaker: inside the footage's own frame, behind the cutout ---------------------------------------------------
f.under(f'''<div id="u2shade" class="under"></div>
<div id="U2" class="ug" style="{unzoom(REF2)}">
  <div class="ulead" id="la" style="left:104px;top:80px">{W([("if", 4.28), ("you", 4.39), ("are", 4.53)])}</div>
  <div class="behind" id="wd1" style="right:1212px;top:132px"><span class="tw" data-t="4.69">TENSE</span></div>
  <div class="behind gd" id="us1" style="left:1176px;top:132px;font-size:440px;word-spacing:-.05em;line-height:.977"><span class="tw goldfill" data-t="5.76">HUM</span> <span class="tw goldfill" data-t="5.93">IT.</span></div>
  <div class="ulead" id="lb" style="left:350px;top:80px">{W([("If", 6.68), ("you", 6.75), ("are", 6.89)])}</div>
  <div class="behind" id="wd2" style="right:1212px;top:132px"><span class="tw" data-t="7.04">BLUE</span></div>
  <div class="behind gd" id="us2" style="left:1176px;top:132px;font-size:440px;word-spacing:-.05em;line-height:.977"><span class="tw goldfill" data-t="8.06">HUM</span> <span class="tw goldfill" data-t="8.25">IT.</span></div>
</div>
<video id="cut" class="clip under" src="assets/v/cut.webm" muted playsinline data-start="3.2" data-duration="6.56" data-media-start="0" data-track-index="5"></video>''')

# ---- the front layer: grounds and type, in frame pixels --------------------------------------------------------------------
face = lambda cx, cy, kind: (f'<path class="fc" pathLength="1" d="M{cx - 62} {cy} a62 62 0 1 1 124 0 a62 62 0 1 1 -124 0"/>'
    + (f'<path class="ft" pathLength="1" d="M{cx - 40} {cy - 30} L{cx - 12} {cy - 16}"/><path class="ft" pathLength="1" d="M{cx + 40} {cy - 30} L{cx + 12} {cy - 16}"/><path class="ft" pathLength="1" d="M{cx - 24} {cy + 32} Q{cx} {cy + 12} {cx + 24} {cy + 32}"/>' if kind == "tense" else
       f'<path class="ft" pathLength="1" d="M{cx - 40} {cy - 16} L{cx - 14} {cy - 28}"/><path class="ft" pathLength="1" d="M{cx + 40} {cy - 16} L{cx + 14} {cy - 28}"/><path class="ft" pathLength="1" d="M{cx - 22} {cy + 34} Q{cx} {cy + 18} {cx + 22} {cy + 34}"/><path class="ft" pathLength="1" d="M{cx + 30} {cy + 4} q-10 16 0 22 q10 -6 0 -22"/>')
    + f'<circle class="dot" cx="{cx - 22}" cy="{cy - 2}" r="6"/><circle class="dot" cx="{cx + 22}" cy="{cy - 2}" r="6"/>')

html = f'''
<svg width="0" height="0" style="position:absolute"><defs>
  <filter id="chalk" x="-5%" y="-20%" width="110%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="1.1" numOctaves="2" seed="4" result="n"/><feColorMatrix in="n" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.6 2.05" result="m"/><feComposite in="SourceGraphic" in2="m" operator="in"/></filter>
  <filter id="dustf" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.012 0.05" numOctaves="3" seed="9"/><feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.4 -0.55"/></filter>
</defs></svg>

<div id="T1" class="grp"><div class="shadeL" id="sh1"></div>
  <div class="lead" style="left:138px;top:206px">{W([("I", 0.22), ("think", 0.32), ("nervous", 0.52, 1)])}</div>
  <div class="tall" style="left:130px;top:266px;font-size:350px"><span class="tw" data-t="0.88">REHEARSAL</span></div>
  <div class="caps" style="left:136px;top:586px">{W([("is", 1.36)])} <span class="w" data-t="1.58"><b>over-</b></span><span class="w" data-t="1.82"><b>looked</b></span></div>
  <div class="gold" style="left:133px;top:662px;font-size:118px"><span class="tw goldfill" data-t="2.74">too</span> <span class="tw goldfill" data-t="2.90">much.</span></div>
</div>

<div id="board" class="gnd"><div class="fr"><div id="bcam">
  <div id="wall"></div><div id="bd"></div><svg id="dust"><rect width="100%" height="100%" filter="url(#dustf)"/></svg><div id="ledge"></div>
  <div class="chk chh" style="left:330px;top:190px"><span class="cw" data-t="9.68">Because</span></div>
  <div class="chk chw" style="left:320px;top:262px"><span class="cw" data-t="10.84">Where</span> <span class="cw" data-t="10.98">else</span> <span class="cw" data-t="11.12">are</span> <span class="cw" data-t="11.22">you</span></div>
  <div class="chk chw" style="left:324px;top:428px"><span class="cw" data-t="11.29">gonna</span> <span class="cw" data-t="11.37">put</span> <span class="cw" data-t="11.55">all</span> <span class="cw" data-t="11.69">that?</span></div>
  <svg id="bsvg" viewBox="0 0 1920 1080"><g filter="url(#chalk)">
    <g id="f1">{face(1436, 292, "tense")}</g><g id="f2">{face(1596, 292, "sad")}</g>
    <path id="ul" pathLength="1" d="M334,628 C560,606 900,612 1180,590"/>
    <path id="ar1" pathLength="1" d="M1436 372 C1438 430 1456 470 1490 498"/><path id="ah1" pathLength="1" d="M1462 502 L1492 499 L1479 471"/>
    <path id="ar2" pathLength="1" d="M1596 372 C1594 430 1576 470 1542 498"/><path id="ah2" pathLength="1" d="M1570 502 L1540 499 L1553 471"/>
    <path id="qm" pathLength="1" d="M1470 596 C1470 536 1562 536 1562 596 C1562 644 1516 644 1516 694"/><circle class="dot" id="qd" cx="1516" cy="740" r="8"/>
  </g></svg>
  <div id="sun"></div><div id="shadow"></div>
</div></div></div>

<div id="T4" class="grp"><div class="shadeL" id="sh4"></div>
  <div id="t4a" class="abs" style="left:0;top:0">
    <div class="lead" style="left:138px;top:150px">{W([("you", 14.68), ("might", 14.79), ("as", 14.93), ("well", 15.03), ("let", 15.15, 1), ("it", 15.25, 1)])}</div>
    <div class="tall" style="left:130px;top:210px;font-size:400px"><span class="tw" data-t="15.36">SING</span> <span class="tw" data-t="15.58">OUT,</span></div>
  </div>
  <div class="rock" style="left:174px;top:618px">{W([("or", 17.18), ("it", 17.31)])}</div>
  <div id="mys" style="left:160px;top:690px"><span class="w mw" data-t="17.48"><b>STAYS</b></span> <span class="w mw" data-t="17.80"><b>PUT.</b></span></div>
  <svg id="osvg" viewBox="0 0 1920 1080"><path id="oval" pathLength="1" transform="translate(57.6 0) scale(.93 1)" d="M150,716 C330,644 760,644 872,734 C944,804 842,884 600,900 C350,916 70,900 52,804 C38,724 150,668 330,656 C520,644 790,654 906,722"/></svg>
</div>
'''
f.scene("A", html, drift=0)

# ---- sound: the bed and three soft whooshes, one under each scene change ----------------------------------------------------
f.music()
for name, t, v in [("whoosh_soft", 3.56, .14), ("whoosh_soft", 9.22, .16), ("whoosh_soft", 13.66, .15)]:
    f.sfx(name, t, v)
f.write()
