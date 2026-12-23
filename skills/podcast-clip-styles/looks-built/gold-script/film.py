"""The "gold script" look on an invented workshop teacher's transcript (words.json): 9:16, 25 fps, 23.64 s.
One footage scene on the kit; the sub-scenes and their changes are in film.js.
The five last words are a list, so they stay up and collect in three rows; "to you, it's" is shown once.

    python3 clip.py template gold-script        copies this into a project with stand-in footage and builds it
"""
import json, os, sys, pathlib
sys.path.insert(0, os.environ.get("CLIP_KIT") or str(pathlib.Path.home() / ".claude/skills/podcast-clip-styles"))
from kit.page import Film

HERE = pathlib.Path(__file__).resolve().parent
f = Film(__file__)
f.opening = "none"
f.plate_pos = "50% 50%"
f.font("ITight", "InterTight-Variable.ttf", weight="100 900")
f.font("ITightI", "InterTight-Italic-Var.ttf", style="italic", weight="100 900")
f.font("LGoth", "LeagueGothic-Var.ttf")
SCR = json.loads((HERE / "script.json").read_text())      # the script's letter outlines (tools/script_paths.py)
HEAD = [[round(r[0], 2), round(r[1] * 1080), round(r[2] * 1920), round(r[4] * 1920)] for r in json.loads((HERE / "work" / "face.json").read_text())["track"] if r[0] < 18.7]   # the head in the plate: t, x, y, height


def W(pairs, cls="w"):
    """words that each appear on the frame they are said: [("keep", 2.24), ("what", 2.66)]"""
    return " ".join(f'<span class="{cls}" data-t="{t}">{w}</span>' for w, t in pairs)


def script(sid, word, x, base, size, t, dur=None, rot=0, center=False, fill="gold"):
    """a word in gold pen script that writes itself on, letter by letter: each letter's outline is drawn, then it fills with ink.
    x = left edge (or the middle with center=True), base = baseline, size = px per em, t = when it is said"""
    w = SCR[word]; k = size / 1000; L = w["letters"]; tot = sum(l["len"] for l in L)
    dur = dur or min(0.86, max(0.4, 0.2 + 0.085 * len(L)))
    if center: x = x - (w["box"][0] + w["box"][2]) / 2 * k
    acc = 0; ink = []; glow = []
    for l in L:
        t0 = t + (dur - 0.16) * acc / tot; d = max(0.16, dur * l["len"] / tot * 1.5); acc += l["len"]
        ink.append(f'<path class="sl" d="{l["d"]}" pathLength="1" data-t="{t0:.3f}" data-d="{d:.3f}"/>')
        glow.append(f'<path class="sg" d="{l["d"]}" data-t="{t0:.3f}" data-d="{d:.3f}"/>')
    cx = (w["box"][0] + w["box"][2]) / 2 * k; cy = (w["box"][1] + w["box"][3]) / 2 * k
    return (f'<svg class="scr" id="{sid}" data-w="{word}" data-t="{t}" data-dur="{dur:.3f}" style="left:{x:.1f}px;top:{base}px;width:1px;height:1px;transform-origin:{cx:.0f}px {cy:.0f}px;transform:rotate({rot}deg)">'
            f'<g transform="scale({k:.4f})"><g class="glowg" id="{sid}g">{"".join(glow)}</g><g class="inkg" fill="url(#{fill})">{"".join(ink)}</g></g></svg>')


PLANE = '''<path d="M10 62 L150 14 L96 132 L74 88 Z" fill="#FBF1DC" stroke="#4A2409" stroke-width="5" stroke-linejoin="round"/>
<path d="M150 14 L74 88 L78 118 L96 100" fill="#E8D4AE" stroke="#4A2409" stroke-width="5" stroke-linejoin="round"/>
<path d="M150 14 L74 88" fill="none" stroke="#4A2409" stroke-width="4" stroke-linecap="round"/>'''

f.css('''
:root{--accent:#F2B12C;--gold:#F2B12C;--gold2:#FFD56A;--brown:#3A1C06}
#root{color:#fff}
.abs{position:absolute}
.full{position:absolute;left:0;top:0;width:1080px;height:1920px}
.grp{position:absolute;left:0;top:0;width:1080px;height:1920px;opacity:0}
.shade{position:absolute;inset:0;background:radial-gradient(74% 21% at 44% 67%,rgba(4,6,12,.5),rgba(4,6,12,0) 76%)}
.shade.hi{background:radial-gradient(80% 19% at 42% 55%,rgba(4,6,12,.46),rgba(4,6,12,0) 78%)}

/* ---- the footage and everything that rides with it (the cutout, what sits behind the speaker, the type in front) */
#FG{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:540px 960px}
#cutw{position:absolute;inset:-181px -91px;overflow:hidden;opacity:0}
#cutc{position:absolute;left:91px;top:181px;width:1080px;height:1920px;transform-origin:0 0}
#cut{position:absolute;left:-91px;top:-181px;width:1262px;height:2282px;object-fit:cover;object-position:50% 50%}
#frH,.cfr{position:absolute;inset:0;border:0 solid #fff;pointer-events:none}
#shH,.csh{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:540px 960px;opacity:0;box-shadow:0 40px 90px rgba(60,48,30,.30),0 8px 22px rgba(60,48,30,.18)}

/* ---- type */
.lead{position:absolute;white-space:nowrap;font-family:ITightI;font-style:italic;font-weight:300;font-size:56px;letter-spacing:-.012em;line-height:1.1;color:rgba(255,255,255,.9);text-shadow:0 2px 14px rgba(0,0,0,.6),0 0 2px rgba(0,0,0,.4)}
.lead.sm{font-size:46px;color:rgba(255,255,255,.84)}
.w{display:inline-block;opacity:0}
.scr{position:absolute;overflow:visible;filter:drop-shadow(0 0 9px rgba(255,170,50,.5)) drop-shadow(0 3px 9px rgba(36,12,0,.62))}
.sl{stroke:#FFE7A0;stroke-width:9;stroke-linejoin:round;stroke-linecap:round;fill-opacity:0;paint-order:stroke fill}
.glowg{filter:blur(16px);opacity:0}
.sg{fill:#FFA834;stroke:#FFA834;stroke-width:22;opacity:0}
.tall{position:absolute;white-space:nowrap;font-family:LGoth;font-variation-settings:"wdth" 75;font-size:420px;line-height:.9;letter-spacing:.004em;text-transform:uppercase;
  filter:drop-shadow(0 0 22px rgba(255,160,30,.4)) drop-shadow(0 8px 24px rgba(24,8,0,.62))}
.tw{display:inline-block;opacity:0;padding:0 .02em;background:linear-gradient(180deg,#FFF0B4 4%,#FFD56A 28%,#F2B12C 60%,#DE8612 96%);-webkit-background-clip:text;background-clip:text;color:transparent}
.tall.white{filter:drop-shadow(0 0 20px rgba(170,200,255,.75)) drop-shadow(0 0 70px rgba(110,150,255,.5)) drop-shadow(0 8px 20px rgba(0,4,20,.5))}
.tall.white .tw{background:linear-gradient(180deg,#FFFFFF 10%,#EEF3FF 60%,#C9D6F6 100%);-webkit-background-clip:text;background-clip:text}

/* ---- the badge: one drawn object in a dashed gold ring, tucked behind the head */
.badge{position:absolute;width:200px;height:200px;opacity:0}
.badge .disc{position:absolute;inset:9px;border-radius:50%;background:radial-gradient(circle at 40% 34%,rgba(124,64,8,.9),rgba(44,19,2,.92));box-shadow:0 10px 30px rgba(0,0,0,.5),0 0 30px rgba(255,170,40,.28)}
.badge svg{left:0;top:0;width:200px;height:200px}
#halo{position:absolute;left:120px;top:200px;width:840px;height:800px;opacity:0;background:radial-gradient(closest-side,rgba(255,176,64,.6),rgba(255,150,40,.22) 46%,rgba(255,140,30,0) 72%);mix-blend-mode:screen}

/* ---- the card carousel */
.card{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:540px 960px;opacity:0;overflow:hidden}
.card .pic{position:absolute;left:-81px;top:-144px;width:1242px;height:2208px;transform-origin:50% 50%}
.cardin{position:absolute;inset:0}
.lamp{position:absolute;left:470px;top:700px;width:620px;height:620px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,214,130,.75),rgba(255,190,90,.25) 45%,rgba(255,180,80,0) 72%);mix-blend-mode:screen}
#moon{position:absolute;left:960px;top:240px;width:120px;height:120px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,240,190,.55),rgba(255,240,190,0));mix-blend-mode:screen}
#sech{position:absolute;left:339px;top:236px;width:3px;height:74px;margin:-74px 0 0 -1.5px;background:#C9CFE0;transform-origin:50% 100%;border-radius:2px;opacity:.85}
.beam{position:absolute;left:-200px;top:-200px;width:1500px;height:2300px;background:linear-gradient(118deg,rgba(255,236,170,0) 46%,rgba(255,236,170,.34) 58%,rgba(255,244,200,.12) 66%,rgba(255,236,170,0) 76%);mix-blend-mode:screen}
.pshade{position:absolute;inset:0;background:radial-gradient(86% 30% at 30% 25%,rgba(38,11,0,.84),rgba(40,12,0,.5) 56%,rgba(40,12,0,0) 84%)}
.wshade{position:absolute;inset:0;background:radial-gradient(70% 26% at 34% 31%,rgba(4,8,24,.5),rgba(4,8,24,0) 80%)}
.fly{position:absolute;left:0;top:0;width:160px;height:146px;transform-origin:50% 50%}
canvas.dust{position:absolute;left:0;top:0;width:1080px;height:1920px;mix-blend-mode:screen}

/* ---- the amber cutaway */
.gnd{position:absolute;inset:-181px -91px;opacity:0;overflow:hidden} .fr{position:absolute;left:91px;top:181px;width:1080px;height:1920px}
#ambg{position:absolute;inset:-300px -200px;transform-origin:50% 50%;
  background:radial-gradient(58% 34% at 96% 10%,#D8CC42 0%,rgba(216,204,66,.55) 42%,rgba(216,204,66,0) 100%),
             radial-gradient(62% 36% at 46% 38%,#F8A030 0%,rgba(248,160,48,0) 100%),
             radial-gradient(60% 34% at 2% 4%,#A84014 0%,rgba(168,64,20,0) 100%),
             linear-gradient(180deg,#C45A1A 0%,#E67C20 32%,#C0661A 56%,#6A340C 80%,#2A1204 100%)}
#amvig{position:absolute;inset:-300px -200px;background:radial-gradient(70% 60% at 50% 42%,rgba(0,0,0,0) 55%,rgba(30,10,0,.5) 100%)}
#guil{left:-200px;top:-300px;width:1480px;height:2520px;opacity:.5}
#guil ellipse{fill:none;stroke:rgba(120,44,4,.32);stroke-width:1.5}
.blurshape{position:absolute;opacity:.5;mix-blend-mode:multiply;filter:sepia(1) saturate(2.2) hue-rotate(-12deg)}
.eng{position:absolute;transform-origin:50% 86%;filter:drop-shadow(18px 28px 26px rgba(48,16,0,.5))}
#sea path{fill:none;stroke:#3A1C06;stroke-width:3.4;stroke-linecap:round;opacity:.72}
.amb{position:absolute;white-space:nowrap;color:var(--brown)}
.atiny{font-family:ITight;font-weight:300;font-size:50px;letter-spacing:-.01em;line-height:1.14;color:rgba(58,28,6,.82)}
.ah1{font-family:ITightI;font-style:italic;font-weight:800;font-size:106px;letter-spacing:-.035em;line-height:1}
.ah2{font-family:ITightI;font-style:italic;font-weight:800;font-size:142px;letter-spacing:-.04em;line-height:1}
.aw{display:inline-block;opacity:0;position:relative}
.mk{display:inline-block;padding:0 18px 4px 10px;margin:0 -18px -4px -10px;background:linear-gradient(90deg,#F0B93E,#F9D060) no-repeat 0 80%/0% 58%}

/* ---- the phone */
#phone{position:absolute;left:0;top:0;width:1536px;height:2720px;transform-origin:0 0;opacity:0}
#glass{position:absolute;left:0;top:0;width:409px;height:876px;transform-origin:0 0;opacity:0;border-radius:46px;overflow:hidden}
#glass:before{content:"";position:absolute;inset:0;background:linear-gradient(118deg,rgba(255,255,255,0) 18%,rgba(255,255,255,.16) 31%,rgba(255,255,255,.04) 40%,rgba(255,255,255,0) 52%),linear-gradient(180deg,rgba(0,0,0,.16),rgba(0,0,0,0) 14%,rgba(0,0,0,0) 86%,rgba(0,0,0,.2))}
#topsh{position:absolute;left:0;top:0;width:1080px;height:760px;opacity:0;background:linear-gradient(180deg,rgba(6,14,30,.5),rgba(6,14,30,.3) 55%,rgba(6,14,30,0))}
''')


# ---- guilloche rosettes (banknote engraving lines), very faint, in two corners of the amber ground
def rosette(cx, cy, rx, ry, n):
    return "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate({i * 180 / n:.2f} {cx} {cy})"/>' for i in range(n))


plane_badge = f'''<svg viewBox="0 0 200 200">
  <circle id="ring1" cx="100" cy="100" r="93" fill="none" stroke="url(#goldflat)" stroke-width="2.6" stroke-dasharray="9 7"/>
  <g transform="translate(36 40) scale(.8) rotate(-6 80 70)">{PLANE}</g></svg>'''

DEFS = '''<svg width="0" height="0" style="position:absolute"><defs>
  <linearGradient id="gold" gradientUnits="userSpaceOnUse" x1="0" y1="-740" x2="0" y2="380"><stop offset="0" stop-color="#FFF2BE"/><stop offset=".32" stop-color="#FFD56A"/><stop offset=".68" stop-color="#F2B12C"/><stop offset="1" stop-color="#DC8410"/></linearGradient>
  <linearGradient id="goldflat" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE596"/><stop offset="1" stop-color="#F2B12C"/></linearGradient>
  <filter id="cmb" x="-12%" y="-2%" width="124%" height="104%" color-interpolation-filters="sRGB"><feGaussianBlur id="cmbg" stdDeviation="0 0"/></filter>
</defs></svg>'''

html = f'''{DEFS}
<!-- the phone: glass over the footage, then the keyed photograph of the hand holding it -->
<div id="glass"></div>
<img id="phone" src="assets/img/phone.webp" alt="">
<div id="topsh"></div>

<!-- the shadow of the footage card (outside the card only), then everything that rides with the footage -->
<div id="shH"></div>
<div id="FG" data-head='{json.dumps(HEAD)}'>
  <div id="halo"></div>
  <div class="badge" id="bdg1" style="left:196px;top:486px"><div class="disc"></div>{plane_badge}</div>
  <div id="T3t" class="grp"><div class="shade hi"></div>
    <div class="tall" id="capW1" style="left:108px;top:797px;font-size:500px"><span class="tw" data-t="6.66">MESS</span></div>
  </div>
  <div id="T6t" class="grp">
    <div class="tall" id="capW2" style="left:520px;top:1104px;font-size:312px"><span class="tw" data-t="16.60">SHOW</span></div>
  </div>
  <div id="cutw"><div id="cutc"><video id="cut" class="clip" src="assets/v/cut.webm" muted playsinline data-start="0" data-duration="18.9" data-media-start="0" data-track-index="2"></video></div></div>

  <div id="T1" class="grp"><div class="shade"></div>
    <div class="lead" style="left:118px;top:1066px">{W([("one", 0.16), ("of", 0.58), ("the", 0.70), ("things", 0.78)])}</div>
    <div class="lead" style="left:118px;top:1136px">{W([("I", 0.92), ("tell", 0.96), ("my", 1.10), ("class", 1.24), ("is", 1.48)])}</div>
  </div>
  <div id="T2" class="grp"><div class="shade"></div>
    <div class="lead" style="left:118px;top:1040px">{W([("keep", 2.24), ("what", 2.66), ("feels", 3.66), ("like", 4.04)])}</div>
    {script("sHome1", "home", 132, 1296, 262, 4.42, rot=-5)}
    <div class="lead" style="left:640px;top:1262px">{W([("to", 4.74), ("you,", 4.84)])}</div>
  </div>
  <div id="T3" class="grp">
    <div class="lead" id="l3a" style="left:118px;top:1040px">{W([("but", 5.60), ("looks", 5.76), ("like", 6.22)])}</div>
    <div class="lead" style="left:122px;top:1204px">{W([("to", 6.92), ("others.", 7.16)])}</div>
  </div>
  <div id="T5" class="grp"><div class="shade"></div>
    <div class="lead sm" style="left:118px;top:1046px">{W([("you&#39;re", 15.04), ("saving", 15.20), ("it", 15.34), ("for", 15.54)])}</div>
    {script("sTea", "tea.", 126, 1290, 214, 15.64, rot=-5)}
  </div>
  <div id="T6" class="grp">
    <div class="lead sm" style="left:524px;top:1046px">{W([("they&#39;re", 16.08), ("tidying", 16.22), ("it", 16.40), ("for", 16.46)])}</div>
  </div>
  <div id="T7" class="grp"><div class="shade" style="background:radial-gradient(70% 14% at 40% 75%,rgba(4,6,12,.5),rgba(4,6,12,0) 78%)"></div>
    <div class="lead sm" style="left:118px;top:1344px">{W([("they&#39;re", 17.04), ("tidying", 17.20), ("it", 17.30), ("for", 17.42), ("some", 17.50)])}</div>
    <div class="lead" style="left:116px;top:1396px;font-weight:500;font-size:84px;letter-spacing:-.025em">{W([("photograph.", 17.80)])}</div>
  </div>
  <div id="frH"></div>
</div>

<!-- the two illustrated cards of the carousel -->
<div class="csh" id="shW"></div>
<div class="card" id="cW"><div class="cardin">
  <img class="pic" id="picW" src="assets/img/illo-work.jpg" alt="">
  <div class="lamp" id="lampW"></div><div id="moon"></div><div id="sech"></div>
  <canvas class="dust" id="dustW" width="540" height="960"></canvas>
  <div class="wshade"></div>
  <div class="lead" style="left:112px;top:452px">{W([("so", 7.94), ("it", 8.10), ("looks", 8.14), ("like", 8.40)])}</div>
  <div class="tall white" style="left:106px;top:516px;font-size:400px"><span class="tw" data-t="8.76">MESS</span></div>
  <div class="lead" style="left:560px;top:806px">{W([("to", 8.98), ("them,", 9.14)])}</div>
  </div><div class="cfr"></div></div>
<div class="csh" id="shP"></div>
<div class="card" id="cP"><div class="cardin">
  <img class="pic" id="picP" src="assets/img/illo-play.jpg" alt="">
  <div class="beam" id="beamP"></div>
  <canvas class="dust" id="dustP" width="540" height="960"></canvas>
  <svg class="fly" id="fly1" viewBox="0 0 160 146">{PLANE}</svg>
  <svg class="fly" id="fly2" viewBox="0 0 160 146">{PLANE}</svg>
  <div class="pshade"></div>
  <div class="lead" id="pl1" style="left:112px;top:306px">{W([("but", 9.56), ("to", 9.66), ("you", 9.74), ("it", 9.90), ("feels", 9.96), ("like", 10.44)])}</div>
  {script("sHome2", "home", 124, 548, 240, 10.70, rot=-4)}
  <div class="lead" style="left:118px;top:628px">{W([("it&#39;s", 11.20)])}</div>
  {script("sNot", "not mess.", 232, 690, 128, 11.36, rot=-3, dur=0.66)}
  <svg class="abs" style="left:226px;top:700px;width:190px;height:40px" viewBox="0 0 190 40"><path id="und" d="M6 20 C40 8 76 30 112 16 S168 14 184 22" pathLength="1" fill="none" stroke="url(#goldflat)" stroke-width="7" stroke-linecap="round" style="filter:drop-shadow(0 0 7px rgba(255,170,50,.6))"/></svg>
  </div><div class="cfr"></div></div>

<!-- the amber cutaway -->
<div id="amber" class="gnd"><div class="fr">
  <div id="ambg"></div>
  <svg id="guil" viewBox="0 0 1480 2520">{rosette(1180, 520, 520, 190, 22)}{rosette(240, 2180, 560, 210, 24)}</svg>
  <img class="blurshape" id="bs1" src="assets/img/blur_sloop.webp" alt="" style="left:640px;top:-260px;width:620px;transform:rotate(14deg)">
  <img class="blurshape" id="bs2" src="assets/img/blur_sloop.webp" alt="" style="left:-300px;top:1500px;width:700px;transform:rotate(-12deg)">
  <div id="amvig"></div>
  <div id="engs" class="abs" style="left:0;top:0;width:1080px;height:1920px">
    <svg id="sea" class="abs" style="left:-60px;top:1598px;width:1200px;height:120px" viewBox="0 0 1200 120">
      <path d="M0 30 q40 -18 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0"/>
      <path d="M40 74 q40 -16 80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0 t80 0" style="opacity:.42"/>
    </svg>
    <div class="eng" id="sloop" style="left:150px;top:880px;width:720px;height:778px"><img src="assets/img/eng_sloop.webp" alt="" style="position:absolute;left:0;top:0;width:720px"></div>
  </div>
  <canvas class="dust" id="dustA" width="540" height="960"></canvas>
  <div id="am1" class="abs" style="left:0;top:0;width:1080px;height:1920px">
    <div class="amb atiny" style="left:120px;top:330px">{W([("so", 12.24), ("you&#39;re", 12.36), ("going", 12.58), ("to", 12.66)], "aw")}</div>
    <div class="amb ah1" style="left:114px;top:396px"><span class="mk" id="bar1">{W([("sail through", 12.74)], "aw")}</span> {W([("it", 13.24)], "aw")}</div>
    <div class="amb atiny" style="left:120px;top:546px">{W([("because", 13.50), ("you&#39;re", 13.76), ("sitting", 14.00), ("there", 14.14)], "aw")}</div>
    <div class="amb ah2" style="left:110px;top:606px">{W([("comfortably.", 14.32)], "aw")}</div>
  </div>
</div></div>

<!-- the type over the phone picture -->
<div id="T8" class="grp">
  <div class="lead" style="left:262px;top:334px">{W([("to", 18.78), ("you,", 18.88), ("it&#39;s", 19.10)])}</div>
  {script("sInk", "ink.", 590, 386, 138, 19.42, rot=-3, dur=0.4)}
  {script("sPaper", "paper.", 160, 520, 138, 19.92, rot=-3, dur=0.5)}
  {script("sCalm", "calm.", 590, 520, 138, 20.56, rot=-3, dur=0.4)}
  {script("sSun", "sun.", 120, 656, 138, 21.86, rot=-3, dur=0.46)}
  {script("sFam", "familiar.", 392, 656, 138, 22.64, rot=-3, dur=0.5)}
</div>
'''
f.scene("A", html, drift=0)

# ---- light: two film burns, on the two changes that carry a turn (into the amber page, and the pull back into the phone)
f.burn("burn-33", peak=12.26, opacity=0.36)
f.burn("burn-02", peak=18.74, opacity=0.24)

# ---- sound: the bed, one soft whoosh under each change, a short swish under each written word, a pop on the badge
f.music()
for name, t, v in [("whoosh_soft", 7.66, .15), ("whoosh_soft", 9.72, .13), ("whoosh_soft", 12.24, .14), ("whoosh_soft", 14.98, .13), ("whoosh_soft", 18.70, .16),
                   ("swish-2", 4.50, .10), ("pop-1", 4.86, .10), ("swish-2", 10.78, .09), ("swish-2", 11.46, .07), ("swish-2", 15.72, .09),
                   ("swish-2", 19.50, .08), ("swish-2", 20.00, .07), ("swish-2", 20.64, .07), ("swish-2", 21.94, .07), ("swish-2", 22.72, .08)]:
    f.sfx(name, t, v)
f.write()
