#!/usr/bin/env python3
"""reel.py <reel_dir> --after FINAL.mp4 --before BASE.mp4 --head "small|BIG|sub line" [--cta "small|BIG|sub line"] [--switch 3.45]

The 9:16 before/after reel (1080x1920): the finished intro plays in a big After frame, the raw clip plays in sync in a
small Before frame under it, and a three-line headline sits below (small light line, big orange word, sub line).
With --cta the headline swaps to a second one at --switch seconds (put it on a whoosh of the edit). <em>..</em> in a
sub line sets those words in the orange serif italic; emoji work in the sub line (not in the big gradient word).

Everything sits inside the phone safe box (x 100-980, y 270-1590, and under x 890 below y 1150): an iPhone crops the
sides of a 9:16 reel and Instagram covers the top, the bottom and the right edge. So the frames are
880 wide, the After label starts at y 276, and the headline is at most 700 wide. A sub line longer than about 24
characters needs a <br> where it should break ("and I'll show you<br><em>how I did it</em>"). Keep the big word to about
10 characters. Check the render with ~/.claude/skills/reels-shared/tools/phoneview.py.

    --after    the finished 16:9 film (renders/final.mp4); its sound becomes the reel's sound
    --before   the same cut, untouched (src/base.mp4); it holds its last frame until the film ends

Writes a HyperFrames project in <reel_dir>. Then: npx --yes hyperframes@0.10.41 check, snapshot, and
npx --yes hyperframes@0.10.41 render -o renders/reel.mp4 -f 30000/1001 -q delivery --skill=hyperframes
"""
import argparse, json, math, os, shutil, subprocess

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("reel"); ap.add_argument("--after", required=True); ap.add_argument("--before", required=True)
ap.add_argument("--head", required=True); ap.add_argument("--cta"); ap.add_argument("--switch", type=float, default=3.45)
A = ap.parse_args()
R = os.path.abspath(A.reel)
os.makedirs(R + "/assets/fonts", exist_ok=True); os.makedirs(R + "/renders", exist_ok=True)
FR = 1001 / 30000
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A.after], capture_output=True, text=True).stdout)
END = round(int(dur / FR + 0.5) * FR + 0.0014, 3)
ff = ["ffmpeg", "-v", "error", "-y"]
subprocess.run(ff + ["-i", A.after, "-an", "-c:v", "copy", R + "/assets/after.mp4"], check=True)
subprocess.run(ff + ["-i", A.after, "-vn", "-ac", "2", "-ar", "48000", R + "/assets/audio.wav"], check=True)
subprocess.run(ff + ["-i", A.before, "-an", "-vf", "fps=30000/1001,scale=1280:720,tpad=stop_mode=clone:stop_duration=%.2f" % 1.0, "-t", "%.3f" % (END + 0.2),
                     "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", R + "/assets/before.mp4"], check=True)
shutil.copy(SKILL + "/assets/fonts/InstrumentSerif-Italic.ttf", R + "/assets/fonts/")
for f in ("star_a.png", "star_b.png"):
    shutil.copy(SKILL + "/assets/img/" + f, R + "/assets/" + f)
HEAD1, HEAD2, SUB = (A.head.split("|") + ["", ""])[:3]
import re
EMO = re.compile("([\U0001F300-\U0001FAFF\u2600-\u27BF]\uFE0F?)")
wrap = lambda t: EMO.sub(r'<span class="emo">\1</span>', t)   # emoji get their own span (no text shadow, no tracking)
SUB = wrap(SUB)
SWITCH = A.switch


def h(n):
    x = math.sin(n * 127.1 + 311.7) * 43758.5453
    return x - math.floor(x)


# blurred "lines of code" for the lower background (the edit was built in code, not on a timeline)
cols = ['#ff7d33', '#ffb27a', '#7c8cff', '#5fd0c5', '#e9e3da', '#ffd166', '#c084fc', '#8d9bb5']
rows = []
for r in range(64):
    x = 40 + int(h(r * 3.1) * 4) * 44
    bars = ''
    if h(r * 7.7) < 0.12:
        rows.append('<div class="ln"></div>')
        continue
    for k in range(2 + int(h(r * 5.3 + 1) * 5)):
        w = 40 + int(h(r * 11.3 + k * 2.9) * 230)
        c = cols[int(h(r * 1.7 + k * 4.1) * len(cols))]
        if x + w > 1040:
            break
        bars += '<i style="left:%dpx;width:%dpx;background:%s"></i>' % (x, w, c)
        x += w + 16
    rows.append('<div class="ln">%s</div>' % bars)
CODE = '\n'.join(rows)

HTML = '''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face { font-family: "Instrument Serif"; font-style: italic; font-weight: 400; src: url("assets/fonts/InstrumentSerif-Italic.ttf") format("truetype"); }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #080c1a; }
#root { position: relative; width: 1080px; height: 1920px; overflow: hidden; font-family: "Poppins", sans-serif; -webkit-font-smoothing: antialiased; background: #080c1a; }
.abs { position: absolute; }
/* top: the cream and orange paper world from the edit, fading into navy */
#sky { position: absolute; left: -40px; right: -40px; top: -40px; height: 1170px; background:
  radial-gradient(60% 46% at 0% 0%, rgba(255,140,64,.62), transparent 72%),
  radial-gradient(56% 44% at 100% 6%, rgba(255,128,52,.58), transparent 72%),
  linear-gradient(180deg, #fff3e6 0%, #ffffff 16%, #ffe3cc 34%, #ffb27a 56%, #c2561a 78%, #3a1a10 100%);
  -webkit-mask-image: linear-gradient(180deg, #000 0%, #000 52%, transparent 96%); mask-image: linear-gradient(180deg, #000 0%, #000 52%, transparent 96%); }
#dots { position: absolute; left: -40px; right: -40px; top: -40px; height: 900px; background-image: radial-gradient(circle, rgba(196,110,48,.34) 0 3px, transparent 3.8px); background-size: 30px 30px;
  -webkit-mask-image: radial-gradient(90% 70% at 50% 10%, #000 20%, transparent 82%); mask-image: radial-gradient(90% 70% at 50% 10%, #000 20%, transparent 82%); }
#codew { position: absolute; left: 0; right: 0; top: 910px; bottom: 0; overflow: hidden; opacity: .5;
  -webkit-mask-image: linear-gradient(180deg, transparent 0%, #000 22%); mask-image: linear-gradient(180deg, transparent 0%, #000 22%); }
#code { position: absolute; left: 0; top: 0; width: 1080px; filter: blur(2.5px); }
.ln { position: relative; height: 34px; }
.ln i { position: absolute; top: 9px; height: 15px; border-radius: 4px; display: block; }
#scan { position: absolute; left: 0; right: 0; top: 870px; bottom: 0; background: repeating-linear-gradient(180deg, rgba(8,12,26,0) 0 5px, rgba(8,12,26,.55) 5px 8px); }
#shade { position: absolute; left: 0; right: 0; top: 1060px; height: 600px; background: radial-gradient(70% 60% at 50% 50%, rgba(8,12,26,.82), rgba(8,12,26,0) 100%); }
.box { position: absolute; border-radius: 38px; overflow: hidden; background: #080c1a; }
.box video { position: absolute; left: 0; top: 0; width: 100%; height: 100%; display: block; object-fit: cover; }
.ring { position: absolute; border-radius: 42px; border: 4px solid #fff; box-shadow: 0 0 0 1px rgba(255,255,255,.5), 0 0 46px 6px rgba(255,150,84,.75), inset 0 0 26px rgba(255,170,110,.35); }
.pill { position: absolute; display: flex; align-items: center; justify-content: center; border-radius: 60px; font-weight: 500; letter-spacing: -0.03em; color: #17110d; white-space: nowrap; }
#pa { left: 134px; top: 276px; width: 264px; height: 70px; font-size: 43px; background: linear-gradient(180deg, #ffc294, #ff7d33); box-shadow: 0 0 34px rgba(255,125,51,.8); }
#pb { left: 304px; top: 1062px; width: 204px; height: 56px; font-size: 34px; background: #fff; box-shadow: 0 10px 26px -8px rgba(0,0,0,.6); }
.t { position: absolute; left: 0; width: 1080px; text-align: center; color: #fff; white-space: nowrap; }
.t1 { top: 1134px; font-size: 64px; font-weight: 300; letter-spacing: -0.035em; }
.t2 { top: 1180px; font-size: 150px; font-weight: 700; letter-spacing: -0.05em; line-height: 1.4; }
.t2 span { display: inline-block; background: linear-gradient(180deg, #ffe0c7 0%, #ffa466 46%, #ff6a1f 100%); -webkit-background-clip: text; background-clip: text; color: transparent; filter: drop-shadow(0 0 26px rgba(255,106,31,.45)); padding: 0 .05em; }
/* below y 1150 the like/comment buttons sit at x 920+: the sub line is 700 wide, centred, and wraps in two balanced lines */
.t3 { top: 1386px; left: 190px; width: 700px; white-space: normal; text-wrap: balance; font-size: 56px; font-weight: 400; letter-spacing: -0.035em; line-height: 1.3; text-shadow: 0 2px 16px rgba(4,6,13,.8); }
.t3 em { font-family: "Instrument Serif", serif; font-style: italic; font-size: 72px; letter-spacing: -0.02em; color: #ff9a56; line-height: 1; white-space: nowrap; }
.t3 .emo { font-size: 58px; letter-spacing: 0; text-shadow: none; }
.fl { position: absolute; } .fl img { display: block; width: 100%; height: auto; }
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="__END__" data-width="1080" data-height="1920">
  <div id="sky" data-layout-allow-overflow></div><div id="dots" data-layout-allow-overflow></div>
  <div id="codew"><div id="code">
__CODE__
  </div></div>
  <div id="scan"></div><div id="shade"></div>
  <div class="fl" id="f1" style="left:880px;top:84px;width:120px"><img src="assets/star_a.png" alt=""></div>
  <div class="fl" id="f2" style="left:610px;top:874px;width:84px"><img src="assets/star_b.png" alt=""></div>

  <div class="abs" id="ga" style="left:0;top:0;width:1080px;height:1920px">
   <div class="box" style="left:100px;top:310px;width:880px;height:495px" data-layout-allow-overflow><video id="va" class="clip" src="assets/after.mp4" muted playsinline data-start="0" data-duration="__VDUR__" data-media-start="0" data-track-index="2"></video></div>
   <div class="ring" style="left:96px;top:306px;width:888px;height:503px"></div>
   <div class="pill" id="pa">After</div>
  </div>
  <div class="abs" id="gb" style="left:0;top:0;width:1080px;height:1920px">
   <div class="box" style="left:100px;top:843px;width:440px;height:248px;border-radius:28px" data-layout-allow-overflow><video id="vb" class="clip" src="assets/before.mp4" muted playsinline data-start="0" data-duration="__VDUR__" data-media-start="0" data-track-index="3"></video></div>
   <div class="ring" style="left:96px;top:839px;width:448px;height:256px;border-radius:32px;box-shadow:0 0 0 1px rgba(255,255,255,.5), 0 0 30px 2px rgba(255,255,255,.35)"></div>
   <div class="pill" id="pb">Before</div>
  </div>

  <div class="t t1" id="a1" data-layout-allow-occlusion data-layout-allow-overlap>__HEAD1__</div>
  <div class="t t2" id="a2" data-layout-allow-occlusion data-layout-allow-overlap><span>__HEAD2__</span></div>
  <div class="t t3" id="a3" data-layout-allow-occlusion data-layout-allow-overlap>__SUB__</div>
__CTAHTML__

  <audio id="au" class="clip" src="assets/audio.wav" data-start="0" data-duration="__VDUR__" data-track-index="20" data-volume="1"></audio>
</div>
<script>
(function () {
  const tl = gsap.timeline({ paused: true }), END = __END__;
  tl.fromTo("#code", { y: 0 }, { y: -420, duration: END, ease: "none" }, 0);          // the code scrolls slowly
  tl.fromTo("#dots", { y: 0 }, { y: -30, duration: END, ease: "none" }, 0);
  // everything is on screen from frame one (the first frame is the cover); the frames only settle
  tl.fromTo("#ga", { scale: 1.04, transformOrigin: "540px 557px" }, { scale: 1, duration: 0.6, ease: "expo.out" }, 0);
  tl.fromTo("#gb", { scale: 1.04, transformOrigin: "320px 967px" }, { scale: 1, duration: 0.6, ease: "expo.out" }, 0.06);
  tl.fromTo("#f1", { scale: 0, rotation: -60 }, { scale: 1, rotation: 0, duration: 0.5, ease: "back.out(2)" }, 0.4); tl.to("#f1", { rotation: 40, duration: END - 0.9, ease: "none" }, 0.9);
  tl.fromTo("#f2", { scale: 0, rotation: 50 }, { scale: 1, rotation: 0, duration: 0.5, ease: "back.out(2)" }, 0.55); tl.to("#f2", { rotation: -30, duration: END - 1.05, ease: "none" }, 1.05);
__SWAPJS__  tl.set({}, {}, END);
  window.__timelines = window.__timelines || {}; window.__timelines["main"] = tl; tl.seek(0);
})();
</script>
</body>
</html>
'''

CTAHTML = SWAPJS = ""
if A.cta:
    CTA1, CTA2, CTASUB = (A.cta.split("|") + ["", ""])[:3]
    CTASUB = wrap(CTASUB)
    CTAHTML = '  <div class="t t1" id="b1" style="opacity:0" data-layout-allow-occlusion data-layout-allow-overlap>__CTA1__</div>\n  <div class="t t2" id="b2" style="opacity:0" data-layout-allow-occlusion data-layout-allow-overlap><span>__CTA2__</span></div>\n  <div class="t t3" id="b3" style="opacity:0" data-layout-allow-occlusion data-layout-allow-overlap>__CTASUB__</div>'.replace('__CTA1__', CTA1).replace('__CTA2__', CTA2).replace('__CTASUB__', CTASUB)
    SWAPJS = '  // headline swap: the first one lifts out, the comment line rises in\n  const SW = __SWITCH__;\n  tl.to(["#a1", "#a2", "#a3"], { y: -40, opacity: 0, filter: "blur(10px)", duration: 0.26, ease: "power2.in", stagger: 0.035 }, SW - 0.24);\n  tl.fromTo(["#b1", "#b2", "#b3"], { y: 54, opacity: 0, filter: "blur(12px)" }, { y: 0, opacity: 1, filter: "blur(0px)", duration: 0.55, ease: "expo.out", stagger: 0.07, immediateRender: false }, SW + 0.04);\n  tl.fromTo("#b2 span", { scale: 0.86 }, { scale: 1, duration: 0.6, ease: "back.out(2.2)", immediateRender: false }, SW + 0.11);\n'.replace('__SWITCH__', str(SWITCH))
out = (HTML.replace('__CODE__', CODE).replace('__CTAHTML__', CTAHTML).replace('__SWAPJS__', SWAPJS).replace('__HEAD1__', HEAD1)
       .replace('__HEAD2__', HEAD2).replace('__SUB__', SUB).replace('__END__', str(END)).replace('__VDUR__', '%.3f' % (END - 0.01)))
open(R + '/index.html', 'w', encoding='utf-8').write(out)
name = os.path.basename(R)
json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
           "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True},
           "authoringSkill": "hyperframes"}, open(R + "/hyperframes.json", "w"), indent=2)
json.dump({"id": name, "name": name}, open(R + "/meta.json", "w"))
json.dump({"name": name, "private": True, "type": "module"}, open(R + "/package.json", "w"), indent=2)
for big in [HEAD2] + ([CTA2] if A.cta else []):
    if len(big) > 10:
        print('note: the big word "%s" is long; it has to stay under 700 px wide (check with phoneview.py)' % big)
print('wrote %s/index.html, film %.3f s' % (R, END))
