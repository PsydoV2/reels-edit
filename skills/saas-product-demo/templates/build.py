"""
Starter generator for a SaaS motion ad (HyperFrames). Copy to <project>/tools/build.py and grow it.
Writes index.html + compositions/{bg,world,type}.html. Every timing is a number in this file.

Run:  python3 tools/build.py              (1920x1080)
      python3 tools/build.py --vertical   (1080x1920, its own camera keys)
Then: H="npx --yes hyperframes@0.10.41"; $H check, $H snapshot --at 1,3,6, $H render
"""
import os, sys, json, random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, "compositions"); os.makedirs(C, exist_ok=True)
VERT = "--vertical" in sys.argv
W, H = (1080, 1920) if VERT else (1920, 1080)
TOTAL = 12.5
P = 1800                                   # perspective
AX, AY = (W // 2, round(H * 0.64)) if VERT else (round(W * 0.62), H // 2)   # where the camera puts its target
BRAND = {"bg": "#0b0b0d", "ink": "#f4f4f5", "muted": "#a1a1aa", "accent": "#ff7a45", "card": "#141417", "line": "#26262b"}
random.seed(7)                             # never use randomness at runtime

# --- audio + timing grid (measure these, see references/audio.md) ----------------------------------------------
BPM, BEAT0 = 120, 0.035
def beat(n): return round(BEAT0 + n * 60 / BPM, 3)
VO = [("l1", 0.25, 1.5), ("l2", 2.25, 2.7), ("l3", 6.05, 2.4)]          # (file, start, duration)
HIT = {"one": 0.29, "reads": 2.5, "team": 6.6}                        # spoken-word times
SFX = [("whoosh.mp3", 1.7, 0.6, 0.5), ("click.mp3", 4.5, 0.3, 0.6)]     # (file, start, dur, volume)

# --- the wall ------------------------------------------------------------------------------------------------------
SW, SH = 1600, 1100
ORIG = {"A": (0, 0), "B": (1800, 0), "C": (1800, 1300), "D": (0, 1300)}
WALL = (1700, 1200)                        # wall centre


def K(px, py, fw, rx, ry, rz=0.0):
    return dict(px=px, py=py, fw=fw, rx=rx, ry=ry, rz=rz)


# (start, end, ease, key): contiguous, so the camera never stops
CAM0 = K(*WALL, 6800, 50, 0, -12)
CAM = [(0.0, 1.75, "none", K(*WALL, 6000, 46, 4, -8)),
       (1.75, 2.5, "expo.inOut", K(560, 260, 1200, 14, -16, -3)),      # dive into A's input
       (2.5, 4.4, "power1.inOut", K(760, 300, 1120, 12, -12, -2)),     # glide along it
       (4.4, 4.9, "power3.inOut", K(2380, 420, 1300, 8, 12, 2)),       # whip right to B
       (4.9, 9.5, "power1.inOut", K(2420, 560, 1200, 12, 4, 0)),       # tilt down B
       (9.5, 10.3, "expo.inOut", K(*WALL, 4600, 30, -16, -8)),         # pull back
       (10.3, TOTAL, "none", K(*WALL, 5200, 33, -22, -10))]
CAM_V0 = K(*WALL, 4200, 50, 0, -12)
CAM_V = [(0.0, 1.75, "none", K(*WALL, 3800, 46, 3, -8)),
         (1.75, 2.5, "expo.inOut", K(600, 300, 900, 14, -10, -3)),
         (2.5, 4.4, "power1.inOut", K(700, 360, 860, 12, -8, -2)),
         (4.4, 4.9, "power3.inOut", K(2560, 460, 1000, 8, 8, 2)),
         (4.9, 9.5, "power1.inOut", K(2600, 640, 960, 12, 3, 0)),
         (9.5, 10.3, "expo.inOut", K(*WALL, 3400, 30, -12, -8)),
         (10.3, TOTAL, "none", K(*WALL, 3800, 33, -16, -10))]
if VERT: CAM0, CAM = CAM_V0, CAM_V


class TL:
    """fromTo the first time a selector is animated, then .to() so GSAP keeps one stable baseline per element."""
    def __init__(self): self.l, self.seen = [], set()
    def ft(self, sel, a, b, t):
        if sel in self.seen: self.l.append(f"    tl.to({json.dumps(sel)}, {b}, {t:.3f});")
        else: self.seen.add(sel); self.l.append(f"    tl.fromTo({json.dumps(sel)}, {a}, {b}, {t:.3f});")
    def js(self): return "\n".join(self.l)


def comp(cid, css, body, tl):
    with open(os.path.join(C, cid + ".html"), "w") as f:
        f.write(f"""<template>
  <style>
{css}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="{W}" data-height="{H}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{tl.js()}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
""")


def camvals(k):
    z = P * (1 - k["fw"] / W)
    return (f'{{ z: {z:.1f} }}', f'{{ x: {AX - k["px"]:.1f}, y: {AY - k["py"]:.1f} }}',
            f'{{ rotationX: {k["rx"]:.2f}, rotationY: {k["ry"]:.2f}, rotationZ: {k["rz"]:.2f} }}')


# --- bg -----------------------------------------------------------------------------------------------------------
# backdrop lives on <body> (an opaque full-frame layer would hide frame 0)

# --- world: screens + camera ----------------------------------------------------------------------------------------
def screen(sid, title, inner):
    x, y = ORIG[sid]
    return (f'<div class="scr" id="s-{sid}" style="left:{x}px;top:{y}px">'
            f'<div class="chrome"><i></i><i></i><i></i></div><div class="side"></div>'
            f'<div class="main"><h2>{title}</h2>{inner}</div></div>')


A = screen("A", "New project", '<div class="field" id="a-url"><span id="a-val">https://example.com/your-input</span></div>'
                               + "".join(f'<div class="row" id="a-row{i}"><b id="a-cb{i}">&#10003;</b>Sample option {i + 1}</div>' for i in range(5))
                               + '<div class="btn" id="a-btn">Generate</div>')
B = screen("B", "Working", '<div class="bar"><div id="b-fill"></div></div>'
                           + "".join(f'<div class="row" id="b-step{i}"><b>{i + 1}</b>Sample step {i + 1}</div>' for i in range(5)))
Cs = screen("C", "Result", '<div class="row">Replace with the real result screen</div>')
D = screen("D", "Integrations", '<div class="row">Replace with the real settings screen</div>')
css_world = f"""
  #vp {{ position:absolute; inset:0; perspective:{P}px; perspective-origin:{AX}px {AY}px; }}
  #cam-dolly, #cam-pos, #cam-rot, #wall {{ position:absolute; left:0; top:0; transform-style:preserve-3d; }}
  #cam-rot {{ transform-origin:{AX}px {AY}px; }}
  .scr {{ position:absolute; width:{SW}px; height:{SH}px; background:{BRAND['card']}; border:1px solid {BRAND['line']}; border-radius:22px; overflow:hidden; color:{BRAND['ink']}; font-family:system-ui, sans-serif; }}
  .chrome {{ height:44px; border-bottom:1px solid {BRAND['line']}; display:flex; gap:8px; align-items:center; padding-left:18px; }}
  .chrome i {{ width:12px; height:12px; border-radius:50%; background:#3f3f46; }}
  .side {{ position:absolute; left:0; top:44px; bottom:0; width:260px; border-right:1px solid {BRAND['line']}; }}
  .main {{ position:absolute; left:312px; top:96px; right:64px; }}
  h2 {{ font-size:40px; margin-bottom:28px; }}
  .field {{ height:64px; border:2px solid {BRAND['accent']}; border-radius:14px; display:flex; align-items:center; padding:0 22px; font-size:24px; margin-bottom:28px; }}
  .row {{ height:72px; border-bottom:1px solid {BRAND['line']}; display:flex; align-items:center; gap:18px; font-size:26px; color:{BRAND['muted']}; }}
  .row b {{ width:44px; height:44px; border-radius:11px; background:{BRAND['accent']}; color:#1a0d06; display:grid; place-items:center; font-size:28px; }}
  .btn {{ margin-top:30px; height:64px; border-radius:14px; background:{BRAND['ink']}; color:#000; display:grid; place-items:center; font-size:26px; font-weight:700; }}
  .bar {{ height:14px; border-radius:7px; background:{BRAND['line']}; overflow:hidden; margin-bottom:30px; }}
  #b-fill {{ height:100%; width:100%; background:{BRAND['accent']}; transform-origin:left; }}
"""
body_world = f'    <div id="vp"><div id="cam-dolly"><div id="cam-pos"><div id="cam-rot"><div id="wall" data-layout-ignore>{A}{B}{Cs}{D}</div></div></div></div></div>'
wt = TL()
prev = CAM0
for t0, t1, ease, k in CAM:
    d = round(t1 - t0, 3)
    for sel, a, b in zip(("#cam-dolly", "#cam-pos", "#cam-rot"), camvals(prev), camvals(k)):
        wt.ft(sel, a, b[:-1] + f', duration: {d}, ease: "{ease}" }}', t0)
    prev = k
wt.ft("#vp", '{ opacity: 0.7, filter: "blur(3px)" }', '{ opacity: 1, filter: "blur(0px)", duration: 0.55, ease: "power2.inOut" }', 1.75)
wt.ft("#a-val", '{ clipPath: "inset(0 100% 0 0)" }', '{ clipPath: "inset(0 0% 0 0)", duration: 0.4, ease: "none" }', HIT["reads"] - 0.1)
for i in range(5):                                                       # one check per beat
    wt.ft(f"#a-cb{i}", '{ opacity: 0, scale: 0.4 }', '{ opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.4)" }', beat(6 + i))
wt.ft("#a-btn", '{ scale: 1 }', '{ scale: 0.965, duration: 0.07, yoyo: true, repeat: 1 }', 4.5)
wt.ft("#b-fill", '{ scaleX: 0 }', '{ scaleX: 1, duration: 3.2, ease: "power1.inOut" }', 5.0)
for i in range(5):
    wt.ft(f"#b-step{i}", '{ opacity: 0, x: -20 }', '{ opacity: 1, x: 0, duration: 0.35, ease: "expo.out" }', beat(10 + i))
wt.ft("#vp", '{ filter: "blur(0px) brightness(1)" }', '{ filter: "blur(9px) brightness(0.45)", duration: 0.7, ease: "power2.out" }', 10.0)
comp("world", css_world, body_world, wt)

# --- type layer ---------------------------------------------------------------------------------------------------
TX, TY, TW = (100, 290, 860) if VERT else (110, 380, 640)
def chars(s, cls): return "".join(f'<span class="{cls}">{c if c != " " else "&nbsp;"}</span>' for c in s)
def words(s, cls): return " ".join(f'<span class="mask"><span class="{cls}">{w}</span></span>' for w in s.split())
body_type = f"""    <div id="scrim"></div>
    <div class="t" id="t1" style="left:{TX}px;top:{TY}px">{chars("One", "c1")}</div>
    <div class="t sm" id="t2" style="left:{TX}px;top:{TY}px;width:{TW}px">{words("It reads the whole", "w2")} <span class="mask"><span class="w2 acc" id="t2k">page.</span></span><i id="ul2"></i></div>
    <div class="t sm" id="t3" style="left:{TX}px;top:{TY}px;width:{TW}px">{words("Ready for your", "w3")} <span class="mask"><span class="w3 acc">team.</span></span></div>
    <div class="t" id="end" style="left:0;right:0;top:{H // 2 - 80}px;text-align:center">{chars("Product", "ce")}</div>"""
css_type = f"""
  #scrim {{ position:absolute; inset:0; opacity:0; background:{"linear-gradient(180deg, rgba(11,11,13,.92) 0%, rgba(11,11,13,0) 45%)" if VERT else "linear-gradient(90deg, rgba(11,11,13,.92) 0%, rgba(11,11,13,0) 42%)"}; }}
  .t {{ position:absolute; color:{BRAND['ink']}; font-family:system-ui, sans-serif; font-weight:800; font-size:{150 if VERT else 170}px; letter-spacing:-.04em; line-height:1; opacity:0; }}
  .t.sm {{ font-size:{88 if VERT else 72}px; line-height:1.05; }}
  .c1, .ce {{ display:inline-block; }}
  .mask {{ display:inline-block; overflow:hidden; vertical-align:bottom; padding-bottom:.12em; margin-bottom:-.12em; }}
  .w2, .w3 {{ display:inline-block; }}
  .acc {{ color:{BRAND['accent']}; }}
  #ul2 {{ position:absolute; left:0; bottom:-14px; height:8px; width:60%; background:{BRAND['accent']}; transform-origin:left; transform:scaleX(0); }}
"""
tt = TL()
tt.ft("#scrim", "{ opacity: 0 }", '{ opacity: 1, duration: 0.4, ease: "power2.out" }', 2.1)
tt.ft("#scrim", "{ opacity: 1 }", '{ opacity: 0, duration: 0.4, ease: "power2.inOut" }', 9.5)
tt.ft("#t1", "{ opacity: 0 }", "{ opacity: 1, duration: 0.01 }", HIT["one"] - 0.05)
tt.ft("#t1 .c1", '{ scale: 2.2, opacity: 0, filter: "blur(10px)" }', '{ scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out", stagger: 0.03 }', HIT["one"])
tt.ft("#t1", "{ opacity: 1 }", '{ opacity: 0, duration: 0.25, ease: "power2.in" }', 1.6)
tt.ft("#t2", "{ opacity: 0 }", "{ opacity: 1, duration: 0.01 }", 2.2)
tt.ft("#t2 .w2", "{ yPercent: 110 }", '{ yPercent: 0, duration: 0.55, ease: "expo.out", stagger: 0.06 }', 2.25)
tt.ft("#ul2", "{ scaleX: 0 }", '{ scaleX: 1, duration: 0.4, ease: "power3.out" }', HIT["reads"] + 0.9)
tt.ft("#t2", "{ opacity: 1 }", '{ opacity: 0, duration: 0.25 }', 5.6)
tt.ft("#t3", "{ opacity: 0 }", "{ opacity: 1, duration: 0.01 }", 6.0)
tt.ft("#t3 .w3", "{ yPercent: 110 }", '{ yPercent: 0, duration: 0.55, ease: "expo.out", stagger: 0.06 }', 6.05)
tt.ft("#t3", "{ opacity: 1 }", '{ opacity: 0, duration: 0.25 }', 9.4)
tt.ft("#end", "{ opacity: 0 }", "{ opacity: 1, duration: 0.01 }", 10.2)
tt.ft("#end .ce", '{ scale: 2, opacity: 0, filter: "blur(10px)" }', '{ scale: 1, opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out", stagger: 0.03 }', beat(20))
comp("type", css_type, body_type, tt)

# --- index.html ------------------------------------------------------------------------------------------------------
hosts = "\n".join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="0" data-duration="{TOTAL}" '
                  f'data-track-index="{i + 1}" data-track-kind="graphics" data-width="{W}" data-height="{H}"></div>'
                  for i, c in enumerate(["world", "type"]))
def audio_if(path, line):                                                # skip clips whose file isn't there yet
    return line if os.path.exists(os.path.join(ROOT, path)) else f"      <!-- missing {path} -->"
vo = "\n".join(audio_if(f"assets/vo/{v}.wav", f'      <audio id="{v}" class="clip" src="assets/vo/{v}.wav" data-start="{t}" data-duration="{d}" data-track-index="{10 + i % 2}" data-volume="1"></audio>')
               for i, (v, t, d) in enumerate(VO))
sfx = "\n".join(audio_if(f"assets/sfx/{f}", f'      <audio id="x{i}" class="clip" src="assets/sfx/{f}" data-start="{t}" data-duration="{d}" data-track-index="{20 + i % 4}" data-volume="{vol}"></audio>')
                for i, (f, t, d, vol) in enumerate(SFX))
music = audio_if("assets/music/track.mp3", f'      <audio id="music" class="clip" src="assets/music/track.mp3" data-start="0" data-duration="{TOTAL}" data-track-index="5" data-volume="0.4" data-fade-out="0.3"></audio>')
with open(os.path.join(ROOT, "index.html"), "w") as f:
    f.write(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: radial-gradient(1200px 800px at 60% 0%, #2a1a12, {BRAND['bg']} 70%); }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}" data-motion-blur="on">
{hosts}
{music}
{vo}
{sfx}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
print(f"wrote index.html + compositions at {W}x{H}")
