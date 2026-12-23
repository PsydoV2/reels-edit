"""The "warm serif" look on an invented baker's transcript (words.json). Warm golden footage, light tight grotesk leads over cream italic serif keywords, orange bars, tiles on a brown ground,
a counter in a black pill between two rows of stills, footage in a window with word chips, an old TV on a rust line
that turns into a dotted timeline. 16:9, 25 fps, 16.4 s. film.js holds the timing.

    python3 clip.py template warm-serif        copies this into a project with stand-in footage and builds it
"""
import os, sys, pathlib
sys.path.insert(0, os.environ.get("CLIP_KIT") or str(pathlib.Path.home() / ".claude/skills/podcast-clip-styles"))
from kit.page import Film, ink, hero, heroline

f = Film(__file__)
f.opening = "none"                      # film.js opens it (a short settle out of a blur)
f.font("KSerif", "PlayfairDisplay-Italic.woff2", style="italic", weight="400 900")
f.font("ITight", "InterTight-Variable.ttf", weight="100 900")

f.css('''
:root{--cream:#F4E8C6;--accent:#E8820E;--bar:#C4600E;--rust:#8E3A0A;--brown:#5A2D0C;--dk:#2A1D14}
#root{color:#fff}
.lead{font-family:ITight;font-weight:360;letter-spacing:-.045em;color:#fff}
.hero{font-family:KSerif;font-style:italic;font-weight:500;letter-spacing:-.04em;color:var(--cream);text-shadow:0 0 34px rgba(255,205,130,.42)}
.dkt{color:var(--dk)} .hero.dkt{color:#4A2208;text-shadow:none}
.blk,.g{position:absolute;left:0;top:0;width:1920px;height:1080px;opacity:0;will-change:transform,opacity,filter}
.g{left:-162px;top:-102px;width:2244px;height:1284px;overflow:hidden}            /* grounds are bigger than the frame, so a moving one never shows its edge */
.g>.in{position:absolute;left:162px;top:102px;width:1920px;height:1080px}
.brown{background:linear-gradient(100deg,#76553f 0%,#a98a70 52%,#86664f 100%)}
.silver{background:linear-gradient(100deg,#eeeeec 0%,#cdcdcb 17%,#f6f6f4 36%,#d3d3d1 58%,#f3f3f1 77%,#c9c9c7 100%)}

/* 1  the opener: a white band over the top of the picture, the keyword on a brown box across its edge */
#band{position:absolute;left:-200px;top:-400px;width:2320px;height:670px;background:#fbfaf7}
#box1{position:absolute;left:868px;top:196px;width:668px;height:150px;background:linear-gradient(90deg,#3a2110,#6d4120);transform-origin:0 50%;transform:scaleX(0)}

/* 2  three questions, three tiles */
.tile{position:absolute;top:150px;width:500px;height:730px;border:2px solid rgba(255,236,204,.78);border-radius:16px;background:linear-gradient(180deg,rgba(52,30,16,.42),rgba(52,30,16,.2));box-shadow:0 30px 60px -30px rgba(30,14,4,.6);opacity:0}
.tile svg{left:0;top:110px}
.o{fill:none;stroke:#FF9C2A;stroke-width:9;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 10px rgba(255,150,40,.85))}
.c{fill:none;stroke:rgba(255,236,204,.8);stroke-width:3}

/* 3  a million times: two rows of stills run past a black pill */
.row{position:absolute;left:0;height:330px;white-space:nowrap;filter:blur(2.2px)}
.row img{display:inline-block;width:250px;height:330px;object-fit:cover;margin-right:26px;border-radius:8px;border:3px solid var(--brown)}
#pill{position:absolute;left:560px;top:404px;width:800px;height:272px;border-radius:136px;background:#1c1917;border:3px solid var(--brown);box-shadow:0 26px 50px -24px rgba(0,0,0,.55)}
#cnt{position:absolute;left:0;top:96px;width:800px;text-align:center;font-family:ITight;font-weight:560;font-size:132px;letter-spacing:-.05em;line-height:1;color:#fff}
#times{position:absolute;left:0;top:34px;width:800px;text-align:center;font-family:ITight;font-weight:420;font-size:50px;letter-spacing:-.01em;text-transform:uppercase;line-height:1;opacity:0}

/* 5 + 6  one line: a row of old TVs, then the hours until the dough is ready */
#strip{position:absolute;left:0;top:0;transform-origin:0 0}
#line{position:absolute;left:-4000px;top:594px;width:6260px;height:12px;background:linear-gradient(180deg,#b3521a,#7e3007)}
#dash{position:absolute;left:2260px;top:594px;width:4200px;height:12px;background:repeating-linear-gradient(90deg,#6b3208 0 34px,#ecd9b6 34px 64px)}
.tv{position:absolute;width:560px;height:424px;top:332px;margin-left:-280px}
.tv .sh{position:absolute;left:30px;right:30px;bottom:-16px;height:36px;border-radius:50%;background:rgba(0,0,0,.34);filter:blur(13px)}
.tv .body{position:absolute;inset:0 0 20px 0;border-radius:30px;background:linear-gradient(180deg,#dad2bf 0%,#bab19c 46%,#8e8673 100%);box-shadow:inset 0 3px 0 rgba(255,255,255,.75),inset 0 -8px 12px rgba(0,0,0,.34),0 0 0 3px #4d4638}
.tv .bez{position:absolute;left:22px;top:22px;width:376px;height:344px;border-radius:46px;background:linear-gradient(180deg,#2e2b27,#141311);box-shadow:inset 0 0 0 5px #5e584b,inset 0 0 22px #000}
.tv .scr{position:absolute;left:44px;top:42px;width:332px;height:304px;border-radius:48px/54px;overflow:hidden;background:#101010}
.tv .scr video,.tv .scr img{position:absolute;left:0;top:0;width:100%;height:100%;object-fit:cover}
.tv .scr img{filter:grayscale(1) contrast(1.3)}
.tv .gl{position:absolute;left:44px;top:42px;width:332px;height:304px;border-radius:48px/54px;background:radial-gradient(120% 90% at 28% 12%,rgba(255,255,255,.3),transparent 46%),repeating-linear-gradient(0deg,rgba(0,0,0,.2) 0 2px,transparent 2px 4px);box-shadow:inset 0 0 44px 12px rgba(0,0,0,.78)}
.tv .pan{position:absolute;left:414px;top:22px;width:124px;height:344px;border-radius:14px;background:linear-gradient(180deg,#a9a18d,#7a7361);box-shadow:inset 0 0 0 2px #5a5446}
.tv .kn{position:absolute;left:36px;width:52px;height:52px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#746d5e,#1e1c18 72%);box-shadow:0 2px 3px rgba(0,0,0,.6),inset 0 0 0 3px #3a362e}
.tv .dot{position:absolute;left:18px;width:10px;height:10px;border-radius:50%;background:#2a2722}
.tv .gr{position:absolute;left:14px;right:14px;top:182px;bottom:16px;border-radius:6px;background:repeating-linear-gradient(0deg,#403b31 0 4px,transparent 4px 10px);opacity:.9}
.tv .ft{position:absolute;bottom:0;width:38px;height:22px;background:#7a2a18;border-radius:0 0 7px 7px}
#cap{position:absolute;left:0;top:206px;width:1920px;text-align:center;font-size:0;opacity:0}
#cap span{display:inline-block;font-family:ITight;font-weight:400;font-size:56px;letter-spacing:-.04em;line-height:1;color:var(--dk);padding:8px 9px 12px;margin:0 -1px;background:linear-gradient(90deg,rgba(236,132,44,.95),rgba(236,132,44,.95)) no-repeat;background-size:0% 100%;opacity:0}
.node{position:absolute;top:578px;width:44px;height:44px;margin-left:-22px;border-radius:12px;background:#6b3208}
.tb{position:absolute;width:132px;margin-left:-66px;border-radius:8px;border:2px solid rgba(90,45,12,.7);transform:scaleY(0)}
.tb.lo{top:622px;transform-origin:50% 0;background:linear-gradient(180deg,#5c3113,#3a1e0b)} .tb.hi{transform-origin:50% 100%;background:linear-gradient(180deg,#f29a2c,#c8630f)}
#ring{position:absolute;left:3852px;top:552px;width:96px;height:96px;border-radius:26px;border:7px solid #ec842c;box-shadow:0 0 22px rgba(236,132,44,.8);opacity:0}
#month{position:absolute;left:3790px;top:668px;height:104px;padding:0 26px;white-space:nowrap;font-family:ITight;font-weight:430;font-size:78px;letter-spacing:-.045em;line-height:98px;color:#fff;background:linear-gradient(90deg,#b4560d,#d2701a);transform-origin:0 50%;transform:scaleX(0)}
#month b{font-weight:430;opacity:0}

/* 7  the speaker again: the keyword on an orange band behind their head */
#oband{position:absolute;left:-200px;top:206px;width:2500px;height:176px;background:linear-gradient(90deg,#b4560d,#c96712);transform-origin:100% 50%;transform:scaleX(0);overflow:hidden}
#oband span{position:absolute;left:1104px;top:-26px;font-family:ITight;font-weight:560;font-size:216px;letter-spacing:-.055em;line-height:1;color:rgba(255,190,120,.5);transform:skewX(-10deg);opacity:0;white-space:nowrap}
#cut{opacity:0}
.sp{word-spacing:.5em}
''')

W = 1920

# ---- the footage's own frame: the band the speaker sits in front of, then their cutout over it -----------------------------------
f.under('<div id="oband"><span id="obw">starter</span></div>')
f.under('<video id="cut" class="clip under" src="assets/v/cut.webm" muted playsinline data-start="11.96" data-duration="1.4" data-media-start="0" data-track-index="2"></video>')


def tv(x, inner):
    return (f'<div class="tv" style="left:{x}px"><div class="sh"></div><div class="body"></div><div class="bez"></div><div class="scr">{inner}</div><div class="gl"></div>'
            '<div class="pan"><i class="kn" style="top:26px"></i><i class="kn" style="top:96px"></i><i class="dot" style="top:160px"></i><i class="dot" style="top:160px;left:38px"></i><i class="gr"></i></div>'
            '<i class="ft" style="left:76px"></i><i class="ft" style="right:76px"></i></div>')


LIVE = '<video id="tvv" class="clip" src="assets/v/tv.mp4" muted playsinline data-start="7.3" data-duration="2.1" data-media-start="0.3" data-track-index="3"></video>'
TVS = tv(0, LIVE) + "".join(tv(x, f'<img src="assets/img/t{k}.jpg" alt="">') for x, k in ((-760, 3), (760, 9), (-1520, 12), (1520, 6), (-2280, 1), (2280, 14)))

# hours until baking: under the rim the bars hang from the line, over it they stand on it; node 5 is the hour it crosses
NX = [2600 + 260 * i for i in range(11)]
LO = [330, 280, 215, 150, 75]; HI = [80, 165, 255, 350, 440]
BARS = "".join(f'<i class="tb lo" id="b{i}" style="left:{NX[i]}px;height:{h}px"></i>' for i, h in enumerate(LO)) + \
       "".join(f'<i class="tb hi" id="b{i + 6}" style="left:{NX[i + 6]}px;top:{578 - h}px;height:{h}px"></i>' for i, h in enumerate(HI))
NODES = "".join(f'<i class="node" style="left:{x}px"></i>' for x in NX)
PTS = [(NX[i], 622 + h) for i, h in enumerate(LO)] + [(NX[5], 600)] + [(NX[i + 6], 578 - h) for i, h in enumerate(HI)]
RISE = "M" + " L".join(f"{x} {y}" for x, y in PTS)

ROW1 = "".join(f'<img src="assets/img/t{k}.jpg" alt="">' for k in (0, 5, 11, 2, 8, 14, 4, 10, 1, 7, 13, 3))
ROW2 = "".join(f'<img src="assets/img/t{k}.jpg" alt="">' for k in (9, 15, 6, 12, 3, 10, 0, 13, 5, 2, 11, 7))

f.scene("A", f'''
<!-- 1  You gotta weigh your starter. -->
<div class="blk" id="X1"><div id="band"></div><div id="box1"></div>
  {ink(0.14, .8, 876, 106, 70, "You gotta weigh your", "dkt")}
  {hero("h1", 884, 176, 178, "starter.")}</div>

<!-- 7  the end, over the speaker -->
<div class="blk" id="X7a">{ink(11.40, .86, 1016, 58, 54, "If you do the first two well")}
  <span class="lead sp" style="left:1014px;top:118px;font-size:54px"><span class="rw" data-t="12.26">and</span> <span class="rw" data-t="12.36">you</span> <span class="rw" data-t="12.38">don&#39;t</span> <span class="rw" data-t="12.5">weigh</span> <span class="rw" data-t="12.6">your</span></span></div>
<div class="blk" id="X7c">{ink(13.12, .5, 1016, 352, 66, "you will only")}
  {heroline(1004, 420, 168, [("burn", 13.68), ("the", 13.86), ("loaf", 14.04)], extra="color:#FFE3B0;text-shadow:0 0 44px rgba(255,140,40,.75)")}</div>
<div class="blk" id="X7d">{ink(14.34, .68, 1016, 352, 66, "and you&#39;ll be eating it")}
  {hero("h7", 1004, 420, 190, "yourself.")}</div>

<!-- 4  I bake this every day. (over the speaker) -->
<div class="blk" id="X4">{ink(5.68, .3, 1096, 352, 66, "I bake this")}
  {heroline(1084, 420, 178, [("every", 6.12), ("day.", 6.34)])}</div>

<!-- 2  How big is the batch? How fast is it rising? What's the water weight? -->
<div class="g brown" id="G2"><div class="in" id="G2in">
  <div class="tile" id="t1" style="left:150px">{ink(2.04, .42, 34, 34, 44, "How big is the")}{hero("k1", 30, 596, 92, "batch?")}
    <svg width="500" height="460"><circle class="c" cx="250" cy="230" r="190"/><circle class="c" cx="250" cy="230" r="130" style="opacity:.6"/><circle class="c" cx="250" cy="230" r="70" style="opacity:.4"/><circle id="mk" cx="250" cy="230" r="190" fill="rgba(255,150,40,.3)" stroke="#FF9C2A" stroke-width="6" style="filter:drop-shadow(0 0 12px rgba(255,150,40,.8))"/></svg></div>
  <div class="tile" id="t2" style="left:710px">{ink(2.80, .26, 34, 34, 44, "How fast is it")}{hero("k2", 30, 596, 92, "rising?")}
    <svg width="500" height="460"><path class="c" d="M50 400 H450 M50 400 V60"/><path class="o" id="gr" d="M56 380 L150 330 L214 352 L300 236 L352 262 L440 84" pathLength="1"/><path class="o" id="gra" d="M392 84 L440 84 L440 134" pathLength="1"/></svg></div>
  <div class="tile" id="t3" style="left:1270px">{ink(3.40, .12, 34, 34, 44, "What&#39;s the")}{hero("k3", 30, 606, 74, "water weight?")}
    <svg width="500" height="460"><rect class="c" x="50" y="170" width="400" height="120" rx="12"/><rect id="mg" x="250" y="170" width="200" height="120" rx="12" fill="rgba(255,150,40,.9)" style="filter:drop-shadow(0 0 12px rgba(255,150,40,.8));transform-origin:450px 230px"/><path class="o" id="mgb" d="M250 330 V356 H450 V330" pathLength="1" style="stroke-width:5"/></svg></div>
</div></div>

<!-- 3  I mean, I've baked this a million times for people. -->
<div class="g brown" id="G3"><div class="in">
  <div class="row" id="r1" style="top:-36px">{ROW1}</div><div class="row" id="r2" style="top:786px">{ROW2}</div>
  {ink(4.28, .46, 0, 322, 54, "I&#39;ve baked this a", "", "width:1920px;text-align:center")}
  <div id="pill"><div id="times">times</div><div id="cnt">1</div></div>
  {ink(5.22, .3, 0, 706, 54, "for people.", "", "width:1920px;text-align:center")}
</div></div>

<!-- 5  How many croissants are there?   6  When are you gonna bake bread? What hour? -->
<div class="g silver" id="G5"><div class="in">
  <div id="strip"><div id="line"></div><div id="dash"></div>{TVS}{BARS}{NODES}
    <svg width="10" height="10" style="left:0;top:0"><path class="o" id="pf" d="{RISE}" pathLength="1" style="stroke-width:10"/></svg>
    <div id="ring"></div>
    {ink(9.20, .34, 3082, 300, 56, "When are you gonna", "dkt")}
    {heroline(3068, 352, 150, [("bake", 9.56), ("bread?", 9.84)], "dkt")}
    <div id="month"><b id="m1">What</b> <b id="m2">hour?</b></div>
  </div>
  <div id="cap"><span>How</span><span>many</span><span>croissants</span><span>are</span><span>there?</span></div>
</div></div>
<div class="g" id="GE" style="background:#170e07;opacity:0"></div>
''', drift=0)

f.burn("burn-02", peak=13.70, opacity=.42)         # the only burn, on the word "burn"

f.music(until=13.1)                                    # the bed drops out before the punchline

# ---- sound: few and quiet, each on a thing you can see happen --------------------------------------------------------
for t in (1.9, 5.62, 7.6, 11.6): f.sfx("whoosh_soft", t, .16)          # in or out of a ground
for t in (2.04, 2.80, 3.40): f.sfx("pop-2", t, .16)                     # tiles
for t in (4.44, 4.56, 4.68, 4.78): f.sfx("tick-1", t, .2)               # the counter
f.sfx("ding-2", 4.86, .1)
for i in range(5): f.sfx("tick-2", 9.6 + i * .08, .16)                  # the hours
f.sfx("pop-1", 9.86, .2)                                                # it crosses the rim
f.sfx("whoosh_soft", 12.52, .14)                                       # the band
f.write()
