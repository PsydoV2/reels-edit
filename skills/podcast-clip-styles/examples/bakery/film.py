"""The worked example: a baker on weighing the dough. 16:9, 25 fps, 16.4 s. The look is "ledger" (look.json).
Every scene is one sentence and one picture idea taken from what is said in it. film.js holds the timing.
The transcript is invented; words.json has every word with its time.

    python3 clip.py template bakery        copies this into a project with stand-in footage and builds it
"""
import os, random, sys, pathlib
sys.path.insert(0, os.environ.get("CLIP_KIT") or str(pathlib.Path.home() / ".claude/skills/podcast-clip-styles"))
from kit.page import Film, ink, hero, heroline, pencil

f = Film(__file__)
f.font("ITight", "InterTight-Variable.ttf", weight="100 900")
f.font("CaveatH", "Caveat-700-latin.woff2")

# ---- the look: ink and paper, one red pencil -----------------------------------------------------------------------
f.css('''
:root{--red:#EA4A2C;--accent:#EA4A2C;--ink:#10201A;--pale:#DCE7D5;--line:rgba(38,104,72,.30)}
#root{color:#F5F7F0}
.lead{font-family:ITight;font-weight:500;letter-spacing:-.022em}
.hero{font-family:"Helvetica Neue", Helvetica, Arial, sans-serif;font-style:italic;letter-spacing:-.025em}
.big{font-family:ITight;font-weight:650;letter-spacing:-.05em;font-size:150px}
.dk{color:var(--ink)} .pl{color:var(--pale)} .red{color:var(--red)}
/* ledger sheet: ruled lines and the red double margin, taller than the frame so the sheet can step up */
.rules{position:absolute;left:-162px;right:-162px;top:-700px;height:2600px;background:repeating-linear-gradient(to bottom,transparent 0 81px,var(--line) 81px 83px)}
.vr{position:absolute;top:-700px;height:2600px;width:2px;background:var(--line)} .vr.red{background:rgba(234,74,44,.42)}
.gl .st{fill:none;stroke:var(--ink);stroke-width:7;stroke-linecap:round;stroke-linejoin:round}
.q{position:absolute;line-height:1;font-family:CaveatH;font-size:150px;color:var(--red);opacity:0;transform-origin:50% 70%}
#cnt{position:absolute;left:196px;top:318px;font-family:'JetBrains Mono';font-weight:700;font-size:268px;letter-spacing:-.055em;line-height:1;color:var(--pale);white-space:nowrap;opacity:0;transform-origin:0% 60%}
#cnt i{font-style:normal;color:var(--red)}
.card{position:absolute;width:104px;height:104px;border:4px solid var(--ink);border-radius:16px;opacity:0}
.card i{position:absolute;left:18px;top:18px;width:26px;height:26px;border-radius:50%;background:var(--ink)}
.card b{position:absolute;left:18px;right:18px;bottom:22px;height:6px;border-radius:3px;background:var(--ink);box-shadow:0 -16px 0 var(--ink)}
.dash{position:absolute;left:200px;top:517px;width:1520px;height:6px;background:repeating-linear-gradient(90deg,var(--pale) 0 26px,transparent 26px 46px);opacity:.62}
#chart line,#chart .ax{stroke:var(--pale);stroke-width:4;stroke-linecap:round;opacity:.5}
.cv{fill:none;stroke-width:10;stroke-linecap:round}
#still{opacity:0}
#wash{opacity:0;background:linear-gradient(90deg,rgba(60,6,0,.10) 0%,rgba(80,8,0,.22) 30%,rgba(120,14,2,.9) 68%);mix-blend-mode:multiply}
''')
MARGIN = '<div class="rules"></div><div class="vr red" style="left:232px"></div><div class="vr red" style="left:244px"></div>'
COLS = '<div class="vr" style="left:1412px"></div><div class="vr" style="left:1790px"></div>'

# This clip came from a two-camera recording: it cuts to the other camera at 5.00 and back at 11.44. Both cuts hide under a ground scene, except the
# last 0.15 s of the second one: a still of the next angle covers it while the camera slides down onto the speaker.
f.under('<img id="still" class="under" src="assets/img/still_f.jpg" alt=""><div id="wash" class="under"></div>')

# ---- A  "You have to weigh your starter."  (the speaker) ---------------------------------------------------------------------
f.scene("A", f'''
  {ink(.50, .42, 930, 348, 62, "You have to weigh your")}
  {hero("Anum", 914, 404, 268, "starter.")}
  <svg width="1920" height="1080">{pencil("Aul", "M930 690 C1130 672 1450 682 1790 660")}</svg>''', origin="68% 46%", drift=.012)
f.move(1.72, "right", 12, 20, vol=.32)

# ---- B  three questions = three rows on a ledger sheet; the sheet steps up a row with each ---------------------------
rows = [("How big is the", 2.04, 0.40, [("batch?", 2.50)], "pie"),
        ("How fast is it", 2.77, 0.32, [("rising?", 3.13)], "line"),
        ("What&#39;s the", 3.39, 0.13, [("water", 3.54), ("weight?", 3.67)], "bar")]
glyph = {
 "pie": '<circle class="st" id="g{i}a" cx="92" cy="86" r="66" pathLength="1"/><path id="g{i}b" d="M92 86 L92 20 A66 66 0 0 1 157 97 Z" fill="var(--red)" opacity="0"/>',
 "line": '<path class="st" id="g{i}a" d="M14 150 L78 112 L122 128 L204 34" pathLength="1"/><path class="st" id="g{i}b" d="M160 30 L206 32 L200 78" pathLength="1"/>',
 "bar": '<rect class="st" id="g{i}a" x="8" y="56" width="216" height="62" rx="6" pathLength="1"/><rect id="g{i}b" x="8" y="56" width="138" height="62" rx="6" fill="var(--ink)" opacity="0"/>',
}
B = ""
for i, (lead, t, d, words, g) in enumerate(rows):
    top = 150 + i * 262
    B += ink(t, d, 300, top - 8, 52, lead, "dk") + heroline(292, top + 44, 192, words, "dk")
    B += f'<svg class="gl" style="left:1462px;top:{top + 50}px" width="232" height="172" viewBox="0 0 232 172">{glyph[g].replace("{i}", str(i))}</svg>'
    B += f'<span class="q" id="q{i}" style="left:1700px;top:{top + 28}px">?</span>'
f.scene("B", f'<div class="abs" id="Bg">{MARGIN}{COLS}{B}</div>', ground="ledger", drift=.022)
f.move(4.07, "down", 13, 22, vol=.26)

# ---- C  "I've baked this a million times for people."  a counter that runs away, a wall of tally marks ----------------
f.scene("C", f'''
  <canvas id="tally" width="1920" height="1080"></canvas>
  {ink(4.18, .44, 212, 248, 58, "I mean, I&#39;ve baked this", "pl")}
  <div id="cnt">1</div>
  {hero("Ctimes", 204, 622, 206, "times", "red")}
  {ink(5.22, .3, 640, 746, 58, "for people.", "pl")}''', ground="night", drift=.03)
f.move(5.63, "right", 13, 22, vol=.24)

# ---- D  "I bake this every day."  (the speaker, side camera) ---------------------------------------------------------------
f.scene("D", f'''
  {ink(5.70, .36, 1010, 284, 62, "I bake this")}
  {heroline(998, 342, 214, [("every", 6.12), ("day.", 6.34)])}
  <svg width="1920" height="1080">{pencil("Dul", "M1008 574 C1210 556 1500 566 1800 546")}</svg>''', origin="72% 42%", drift=.012)
f.move(7.46, "down", 10, 17, vol=.3)

# ---- G  "How many croissants are there?"  a tray of the same card, one turns red (the burnt one) ----------------------------------
random.seed(5); order = list(range(25)); random.shuffle(order); ME = 13
order.remove(ME); order.insert(9, ME)
cards = "".join(f'<div class="card" id="k{n}" data-o="{order.index(n)}" style="left:{1190 + (n % 5) * 122}px;top:{248 + (n // 5) * 122}px"><i></i><b></b></div>' for n in range(25))
f.scene("G", f'''
  {MARGIN}
  {ink(7.84, .26, 300, 300, 62, "How many", "dk")}
  {hero("Gcomp", 288, 356, 196, "croissants", "dk")}
  {ink(8.56, .42, 300, 584, 62, "are there?", "dk")}
  {cards}
  <svg width="1920" height="1080">{pencil("Gring", "M1562 474 C1632 452 1702 492 1698 552 C1694 618 1602 642 1548 608 C1506 580 1510 506 1574 472", 8)}</svg>''', ground="ledger", base=1.04, drift=.024)
f.move(9.12, "right", 13, 22, vol=.26)

# ---- H  "When are you going to bake bread? What hour?"  the dough climbs out of the red and crosses the rim of the tin --------------------
CURVE = "M200 770 C400 834 610 806 790 690 S960 558 1028 520 S1500 300 1720 236"
ticks = "".join(f'<line x1="{200 + i * 138}" y1="806" x2="{200 + i * 138}" y2="834"/>' for i in range(12))
f.scene("H", f'''
  <svg id="chart" width="1920" height="1080"><defs><clipPath id="lo"><rect x="0" y="520" width="1920" height="560"/></clipPath><clipPath id="hi"><rect x="0" y="0" width="1920" height="520"/></clipPath></defs>
    <path class="ax" id="Hax" d="M200 820 L1720 820" pathLength="1" fill="none"/><g id="Htk">{ticks}</g>
    <g clip-path="url(#lo)"><path class="cv" id="Hc1" d="{CURVE}" pathLength="1" stroke="var(--red)"/></g>
    <g clip-path="url(#hi)"><path class="cv" id="Hc2" d="{CURVE}" pathLength="1" stroke="var(--pale)"/></g>
    <path id="Hdrop" d="M1028 548 L1028 800" pathLength="1" fill="none" stroke="var(--pale)" stroke-width="4" opacity=".55"/>
    <circle id="Hdot" cx="1028" cy="520" r="17" fill="#0A1410" stroke="var(--pale)" stroke-width="7" opacity="0"/>
    <circle id="Hring" cx="1028" cy="520" r="17" fill="none" stroke="var(--pale)" stroke-width="4" opacity="0"/>
    {pencil("Hmo", "M986 812 C1004,771.5 1064.5,769.5 1076.5,814 C1086,856 1020,874 992,848 C976,832 980,800 1014,784", 8)}
  </svg>
  <div class="dash" id="Hdash"></div>
  {ink(9.20, .34, 212, 206, 62, "When are you going to", "pl")}
  {heroline(202, 262, 204, [("bake", 9.56), ("bread?", 9.84)], "pl")}
  {heroline(1084, 596, 138, [("What", 10.24), ("hour?", 10.33)], "red")}''', ground="night", base=1.03, drift=.018)
f.move(11.34, "down", 11, 18, vol=.3)

# ---- K  the turn: back on the speaker. One word at a time, a light burn on "burn", "loaf" fills the frame ---------------------
f.scene("K", f'''
  <div class="abs" id="K1">
    {ink(11.40, .78, 1046, 276, 56, "If you do the first two well")}
    {ink(12.26, .44, 1046, 344, 56, "and you don&#39;t weigh your")}
    {hero("Knum", 1032, 394, 240, "starter,")}
  </div>
  <div class="abs" id="Kw" style="left:1046px;top:404px"></div>
  {hero("Kbig", 1004, 138, 452, "loaf", "red", "transform-origin:8% 62%")}
  {ink(14.34, .68, 1046, 606, 60, "and you&#39;ll be eating it")}
  {hero("Kmy", 1036, 660, 200, "yourself.")}
  <svg width="1920" height="1080">{pencil("Kul", "M1046 862 C1200 846 1400 854 1610 836")}</svg>''', origin="72% 44%", drift=.008)

f.burn("burn-02", peak=13.70, opacity=.6)          # the only burn, on the word "burn"
f.close(16.22)
f.music(until=13.1)                                    # the bed drops out before the punchline: "burn the loaf" lands in silence

# ---- sound: each one on a thing you can see happen ---------------------------------------------------------------------
f.sfx("swish-2", 0.07, .2); f.sfx("shutter", 1.0, .12)
for t in (2.50, 3.13, 3.54): f.sfx("tick-1", t, .4)                    # each ledger row lands
for t in (2.66, 3.29, 3.84): f.sfx("pop-2", t, .3)                     # each question mark
for t in (4.44, 4.52, 4.60, 4.68, 4.76): f.sfx("tick-1", t, .34)       # the counter
f.sfx("ding-2", 4.86, .17)                                             # 1,000,000
for n, t, v in (("pop-2", 8.14, .26), ("pop-1", 8.26, .24), ("pop-2", 8.38, .24), ("pop-1", 8.50, .22), ("shutter", 8.90, .13)): f.sfx(n, t, v)   # cards, then the red one
f.sfx("riser-1", 9.90, .12); f.sfx("pop-1", 9.90, .34); f.sfx("tick-2", 10.36, .4)       # the line crosses; the hour is circled
f.sfx("shutter", 12.76, .12); f.sfx("swish-1", 13.70, .3); f.sfx("whoosh-1", 14.06, .36)   # starter, burn, loaf
f.write()
