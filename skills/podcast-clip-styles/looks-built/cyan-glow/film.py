"""The "cyan glow" look on an invented studio owner's transcript (words.json): 16:9, 30 fps, 14.6 s.
Dark footage with a thin white grotesk line over a serif keyword on a glowing cyan bar, an off-white scene with
blue icon chips drifting on orbit curves, a dark scene with a glowing blue ring and a small network of people.

Four scenes, three changes: two soft pixel wipes and one dissolve. The keyword face is Cormorant Garamond.
The kit is used as ONE footage scene; the film's own scenes are the .ss layers inside it and film.js stages them.

    python3 clip.py template cyan-glow        copies this into a project with stand-in footage and builds it
"""
import os, sys, pathlib
sys.path.insert(0, os.environ.get("CLIP_KIT") or str(pathlib.Path.home() / ".claude/skills/podcast-clip-styles"))
from kit.page import Film

f = Film(__file__)
f.opening = "none"                                   # opens on a slow focus pull (film.js), not the kit's flash
f.plate_pos = "0% 50%"
f.font("Corm", "CormorantGaramond-Var.ttf", weight="300 700")
f.font("ITight", "InterTight-Variable.ttf", weight="100 900")

f.css('''
:root{--accent:#38BDF8;--cy1:#22B2F4;--cy2:#8FDDFF;--blue:#3B97EE;--paper:#F3F3EF;--ink:#0C0D10}
#root{color:#fff}
.ss{position:absolute;inset:0;opacity:0;overflow:hidden}
.fill{position:absolute;inset:0}
/* footage scenes: a navy fall-off on the type side, a faint network, the keyword line */
.tint{position:absolute;inset:0;background:linear-gradient(90deg,rgba(8,8,10,0) 36%,rgba(8,8,10,.42) 64%,rgba(8,8,10,.7) 100%),radial-gradient(120% 100% at 34% 42%,rgba(0,0,0,0) 62%,rgba(4,4,6,.32) 100%)}
.net{position:absolute;inset:0;width:1920px;height:1080px}
.bl{position:absolute;white-space:nowrap}
.ld{font-family:ITight;font-weight:300;font-size:50px;line-height:1;letter-spacing:.002em;color:#fff;padding-left:8px;text-shadow:0 0 22px rgba(120,200,255,.25)}
.lw{display:inline-block;opacity:0;margin-right:.5em}
.kw{position:relative;font-family:Corm;font-weight:600;font-size:142px;line-height:1;letter-spacing:-.02em;color:#fff;margin-top:-4px}
.kwd{position:relative;display:inline-block;box-sizing:content-box;padding:0 .12em 0 .05em}
.kwd .cb{position:absolute;left:0;right:-1px;top:51%;height:34%;background:linear-gradient(90deg,var(--cy1),var(--cy2));box-shadow:0 0 30px 4px rgba(56,189,248,.6),0 0 110px 26px rgba(40,140,255,.32);transform-origin:0 50%}
.kwd b{position:relative;font-weight:600;display:inline-block;opacity:0;text-shadow:0 0 16px rgba(255,255,255,.55),0 0 44px rgba(130,210,255,.45)}
.kwd b.k2{position:absolute;left:.05em;top:0}
#k1a{padding-right:.26em}
/* the off-white scene */
.paper{background:linear-gradient(180deg,#F4F4F0 0%,#F3F4F1 62%,#E9F5F8 100%);color:var(--ink)}
.orb{fill:none;stroke:#2B303B;stroke-width:2.2;opacity:.5}
#p2{position:absolute;left:0;top:374px;width:1920px;text-align:center;white-space:nowrap}
.ld.dk{color:#1b1e25;text-shadow:none;padding-left:0;font-weight:400}
.ld.dk .lw{margin:0 .25em}
.kws{font-family:Corm;font-weight:600;font-size:196px;line-height:1;letter-spacing:-.024em;color:var(--ink);margin-top:-4px}
.kd{position:relative;display:inline-block;padding:0 .06em}
.kd .ub{position:absolute;left:0;right:0;top:54%;height:31%;background:#5BB6F6;transform-origin:0 50%}
.kws b{position:relative;font-weight:600;display:inline-block;opacity:0}
.chip{position:absolute;left:0;top:0;width:112px;height:68px;margin:-34px 0 0 -56px;border-radius:34px;background:var(--blue);box-shadow:0 8px 18px rgba(59,151,238,.28);opacity:0;display:flex;align-items:center;justify-content:center}
.chip svg{position:static;width:48px;height:48px;fill:none;stroke:#fff;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.chip svg .f{fill:#fff;stroke:none}
/* the ring */
.night{background:radial-gradient(90% 100% at 74% 50%,#111A2C 0%,#0C0F16 46%,#090A0D 100%)}
.rl{position:absolute;left:150px;white-space:nowrap}
.rg{font-family:ITight;font-weight:300;font-size:50px;letter-spacing:.002em;color:#fff}
.rg span{display:inline-block;opacity:0;margin-right:.42em}
#Rit{font-family:Corm;font-weight:600;font-size:190px;line-height:1.08;letter-spacing:-.024em;background:linear-gradient(90deg,#3F7BFF 0%,#7FAEFF 40%,#F2F6FF 100%);-webkit-background-clip:text;background-clip:text;color:transparent;padding:0 .1em .06em 0;display:inline-block}
.ln{fill:none;stroke:#8FC0FF;stroke-width:2.2;stroke-linecap:round}
.ln.fo{stroke:#6AA8FF;stroke-width:1.6;opacity:.75}
.nd{opacity:0}
#wipe{position:absolute;left:0;top:0;width:1920px;height:1080px}
#fade{position:absolute;inset:0;background:#05070b;opacity:0}
''')


# ---- markup helpers ------------------------------------------------------------------------------------------------
def lead(words, cls=""):
    return f'<div class="ld {cls}">' + "".join(f'<span class="lw" data-t="{t}"{(" id=" + chr(34) + i + chr(34)) if i else ""}>{w}</span>' for w, t, i in words) + "</div>"


FOOT = '<div class="tint"></div><canvas class="net" width="1920" height="1080"></canvas>'
BX, BY = 1010, 372                                    # where the keyword line sits, on the empty wall beside the speaker

# ---- S1  0 - 3.7   We are really no longer a pottery studio.  ->  in place:  We are really a hobby studio. -----------------------
L1 = lead([("We", 0.26, "w0"), ("are", 0.34, "w1"), ("really", 0.59, "w2"), ("no", 0.80, "w3"), ("longer", 1.02, "w4"), ("a", 1.24, "w5")])
K1 = '''<div class="kw"><span class="kwd" id="k1a"><i class="cb"></i><b id="k1s">pottery</b><b id="k1i" class="k2">hobby</b></span><span class="kwd" id="k1b"><i class="cb"></i><b id="k1m">studio.</b></span></div>'''
S1 = f'<div class="ss" id="S1">{FOOT}<div class="bl" id="b1" style="left:{BX}px;top:{BY}px">{L1}{K1}</div></div>'

# ---- S2  3.7 - 6.7   We're really a hobby studio.  (off-white; hobbies as drawn icon chips on two orbits) -------------------
ICONS = [
    '<circle cx="9.5" cy="13.5" r="6.3"/><path d="M15.4 10.8 22 6.4"/>',                                                                  # a pan
    '<path d="M2.6 16.2v-3.3l2.3-.8 2-4.5h9.3l2.6 4.5 2.6.8v3.3"/><circle cx="7" cy="16.4" r="2"/><circle cx="17" cy="16.4" r="2"/><path d="M9 16.4h6"/>',   # a car
    '<path d="M8 3.2v17M8 3.6l9 3.4-9 3.4"/><ellipse cx="10.5" cy="20.4" rx="7" ry="1.5"/>',                                             # a golf flag
    '<path d="M9.2 17.4V5.6l10-2v11.8"/><circle cx="6.9" cy="17.5" r="2.3"/><circle cx="16.9" cy="15.5" r="2.3"/>',                      # a music note
    '<rect x="3" y="7.2" width="18" height="12" rx="2.6"/><circle cx="12" cy="13.2" r="3.5"/><path d="M8.2 7.2 9.6 4.8h4.8l1.4 2.4"/>',  # a camera
    '<path d="M7.4 12h9.2"/><rect x="4" y="7.8" width="3.4" height="8.4" rx="1.2"/><rect x="16.6" y="7.8" width="3.4" height="8.4" rx="1.2"/><path d="M2 10.4v3.2M22 10.4v3.2"/>',   # a dumbbell
    '<path d="M12 6.6c-2.6-1.6-5.6-1.8-8.6-1v12.6c3-.8 6-.6 8.6 1 2.6-1.6 5.6-1.8 8.6-1V5.6c-3-.8-6-.6-8.6 1zM12 6.6v12.6"/>',           # a book
    '<rect x="2.6" y="7.6" width="18.8" height="9.6" rx="4.8"/><path d="M7.2 10.6v3.6M5.4 12.4H9"/><circle class="f" cx="15.4" cy="13.6" r="1"/><circle class="f" cx="18" cy="11.4" r="1"/>',   # a game controller
    '<path d="M5 19.2C5 11 10 6 19.2 5c0 9.2-5 14.2-13.2 14.2M5 19.2l8.4-8.4"/>',                                                          # a leaf
    '<path d="M3 12.6 21 4.6l-6 16-3.4-6.4zM11.6 14.2 21 4.6"/>',                                                                          # a paper plane
]
chips = "".join(f'<div class="chip" id="c{i}"><svg viewBox="0 0 24 24">{p}</svg></div>' for i, p in enumerate(ICONS))
ORBS = '''<svg width="1920" height="1080" style="left:0;top:0"><ellipse class="orb" id="o0" cx="960" cy="548" rx="830" ry="440" transform="rotate(-7 960 548)"/><ellipse class="orb" id="o1" cx="960" cy="548" rx="640" ry="318" transform="rotate(6 960 548)"/></svg>'''
P2 = '<div id="p2">' + lead([("We're", 4.45, ""), ("really", 4.69, ""), ("a", 4.85, "")], "dk") + \
    '<div class="kws"><span class="kd" id="p2a"><i class="ub"></i><b data-t="4.97">hobby</b></span> <b id="p2b" data-t="5.34">studio.</b></div></div>'
S2 = f'<div class="ss paper" id="S2"><div class="fill" id="S2z">{ORBS}{chips}{P2}</div></div>'

# ---- S3  6.7 - 11.6   Pottery studio, the word pottery, who you sit down with, who you invite,  (dark; the ring, a network of people) ----
import math
CX, CY, RR = 1390, 540, 330
PERSON = '<circle cx="0" cy="-6.5" r="6"/><path d="M-11.5 13.5a11.5 10.5 0 0 1 23 0z"/>'
FR = [(175, a) for a in (-62, 2, 58, 124, 180, 238)]                       # six people you sit down with, inside the ring
FO = [(452, -100), (470, -66), (486, -38), (470, -12), (480, 16), (474, 44), (462, 74), (450, 104), (458, 140), (462, 182), (452, 218), (446, 250)]   # twelve you invite, outside it
def pt(r, a): return CX + r * math.cos(math.radians(a)), CY + r * math.sin(math.radians(a))
lines = "".join(f'<path class="ln hg" id="lh{i}" d="M{CX} {CY}L{pt(r - 30, a)[0]:.1f} {pt(r - 30, a)[1]:.1f}"/>' for i, (r, a) in enumerate(FR)) + \
    "".join(f'<path class="ln fo" id="lf{i}" d="M{CX} {CY}L{pt(r - 24, a)[0]:.1f} {pt(r - 24, a)[1]:.1f}"/>' for i, (r, a) in enumerate(FO))
def node(id, r, a, s, lit=False):
    x, y = pt(r, a)
    return f'<g class="nd" id="{id}" transform="translate({x:.1f} {y:.1f})"><g class="ns"><circle class="nb" r="{s}" fill="#0E2450" stroke="#5E9BFF" stroke-width="1.6"/><g class="np" fill="#BFD9FF" transform="scale({s / 27:.3f})">{PERSON}</g></g></g>'
nodes = "".join(node(f"nh{i}", r, a, 27) for i, (r, a) in enumerate(FR)) + "".join(node(f"nf{i}", r, a, 21) for i, (r, a) in enumerate(FO))
YOU = f'<g id="you" class="nd" transform="translate({CX} {CY})"><g class="ns"><circle r="60" fill="#3F8CFF" opacity=".35" filter="url(#rb2)"/><circle r="39" fill="#EAF3FF"/><g fill="#1B57C8" transform="scale(1.5)">{PERSON}</g></g></g>'
RING = f'''<svg id="ring" width="1920" height="1080" style="left:0;top:0"><defs>
<filter id="rb1" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="42"/></filter><filter id="rb2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="13"/></filter>
<filter id="rb3" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3"/></filter></defs>
<g id="ringg" transform="translate({CX} {CY})"><circle r="{RR}" fill="#0b1a3c" opacity=".55"/><circle cx="-30" cy="40" r="200" fill="#1552d8" opacity=".32" filter="url(#rb1)"/>
<circle r="{RR}" fill="none" stroke="#1E63FF" stroke-width="70" filter="url(#rb1)" opacity=".8"/><circle r="{RR}" fill="none" stroke="#6AA8FF" stroke-width="20" filter="url(#rb2)"/><circle r="{RR}" fill="none" stroke="#EEF5FF" stroke-width="6" filter="url(#rb3)"/>
<circle id="arc" r="{RR}" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round" stroke-dasharray="150 {2 * math.pi * RR - 150:.0f}" filter="url(#rb2)" opacity=".9"/></g>
<g id="netg">{lines}{nodes}{YOU}</g></svg>'''
def rg(words): return "".join(f'<span data-t="{t}">{w}</span>' for w, t in words)
S3 = f'''<div class="ss night" id="S3"><div class="fill" id="S3z">{RING}
<div class="rl rg" id="r1" style="top:312px">{rg([("Pottery", 6.96), ("studio,", 7.25)])}</div>
<div class="rl rg" id="r2" style="top:392px">{rg([("the", 7.93), ("word", 8.02)])}</div>
<div class="rl" style="top:436px"><span id="Rit">pottery,</span></div>
<div class="rl rg" id="r3" style="top:668px">{rg([("who", 9.03), ("you", 9.19), ("sit", 9.42), ("down", 9.60), ("with,", 9.77)])}</div>
<div class="rl rg" id="r4" style="top:736px">{rg([("who", 10.48), ("you", 10.68), ("invite,", 10.88)])}</div></div></div>'''

# ---- S4  11.6 - 14.6   but we don't lose that.  (back on the speaker; the film fades before the next sentence) ---------------------------
L4 = lead([("but", 11.95, ""), ("we", 12.66, ""), ("don't", 12.76, ""), ("lose", 12.92, "")])
S4 = f'<div class="ss" id="S4">{FOOT}<div class="bl" id="b4" style="left:{BX}px;top:{BY}px">{L4}<div class="kw"><span class="kwd" data-t="13.05"><i class="cb"></i><b>that.</b></span></div></div></div>'

f.scene("A", S1 + S2 + S3 + S4 + '<canvas id="wipe" width="1920" height="1080"></canvas><div id="fade"></div>', drift=0)

# ---- sound: few and quiet, each on a thing you can see happen -----------------------------------------------------------
f.music()
f.sfx("tick-1", 1.42, .14)                           # the bar under "pottery"
f.sfx("tick-1", 2.84, .14)                           # pottery turns into hobby
f.sfx("whoosh_soft", 3.62, .2)                      # first pixel wipe
f.sfx("tick-1", 4.97, .14)                           # hobby
f.sfx("whoosh_soft", 6.72, .12)                     # the dissolve into the dark
f.sfx("pop-2", 10.9, .1)                             # the invites reach out
f.sfx("whoosh_soft", 11.68, .2)                      # second pixel wipe
f.sfx("tick-1", 13.05, .16)                          # that.
f.write()
