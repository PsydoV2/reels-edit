"""takeover.py <work> [name...]: the screen takeovers, as opaque HyperFrames compositions with the edit inside.

The app window frosts over and the real web page arrives in its place in 3D (screenkit), zooms and gets marked up on the
words; the camera square stays as it is. Each takeover is rendered on its own and laid over the edit at its start time by
the final pass. Writes <work>/gfx/tk_<name>/index.html and <work>/takeovers.json.

The scenes live in <work>/scenes.py: copy scenes_example.py there and rewrite it.
"""
import json, os, shutil, subprocess, sys

W = sys.argv[1]
import emap
from config import load, load_words, FFMPEG as FF
from screenkit import kit

APP = load(W)["app"]                  # the app window in your recorder's layout
CX, CY = APP[0] + APP[2] / 2, APP[1] + APP[3] / 2
ws = load_words(W)
def T(i):
    """edit time of word i (its midpoint when its start, which runs early, falls just before a cut)"""
    return emap.edit(ws[i]["s"], False) or emap.edit((ws[i]["s"] + ws[i]["e"]) / 2)


def build(tk):
    name, t0, D = tk["name"], tk["t0"], round(tk["D"], 3)
    P = f"{W}/gfx/tk_{name}"
    os.makedirs(f"{P}/assets/screens", exist_ok=True)
    # the edit underneath, cut from the base picture (already privacy-blurred)
    subprocess.run([FF, "-v", "error", "-y", "-ss", f"{t0:.3f}", "-i", f"{W}/base/base_v.mp4", "-t", f"{D + 0.1:.3f}",
                    "-c:v", "libx264", "-crf", "10", "-preset", "medium", "-pix_fmt", "yuv420p", "-an", f"{P}/assets/base.mp4"], check=True)
    for s, _, _ in tk["screens"]: shutil.copy(s.src, f"{P}/assets/screens/{s.name}")
    css, skjs = kit()
    sk_html = "".join(s.html(x, y) for s, x, y in tk["screens"])
    sk_calls = "\n".join(s.js() for s, _, _ in tk["screens"])
    ax, ay, aw, ah = APP
    first = min(c[0] for s, _, _ in tk["screens"] for c in s.calls)
    exit_t = max(c[0] for s, _, _ in tk["screens"] for c in s.calls if "SK.exit" in c[2])
    url_html = url_js = ""
    if tk["url"]:
        u = tk["url"]
        spans = "".join(f'<span class="up" id="u{k}">{p}</span>' for k, (p, _) in enumerate(u["parts"]))
        url_html = (f'<div id="url"><div class="ub"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#5f6368" '
                    f'stroke-width="2.4" stroke-linecap="round"><rect x="5" y="11" width="14" height="10" rx="2"/>'
                    f'<path d="M8 11V8a4 4 0 018 0v3"/></svg><span class="ut">{spans}<i id="caret"></i></span>'
                    f'<svg id="umark" viewBox="0 0 600 24" preserveAspectRatio="none"><path d="M4 15 C 150 9, 330 19, 596 11"/></svg></div></div>')
        typing = []
        for k, (p, t) in enumerate(u["parts"]):
            n = len(p)
            for c in range(1, n + 1):
                typing.append(f'tl.set("#u{k}", {{ attr: {{ "data-n": {c} }}, textContent: {json.dumps(p[:c])} }}, {t + (c - 1) * 0.045:.3f});')
        url_js = f"""
gsap.set(".up", {{ textContent: "" }});
tl.fromTo("#url", {{ opacity: 0, y: 34, scale: .7, filter: "blur(8px)" }}, {{ opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: .5, ease: "back.out(1.8)", immediateRender: false }}, {u["show"]:.3f});
{chr(10).join(typing)}
for (let t = {u["show"]:.3f}; t < {u["hide"]:.3f}; t += .9) {{ tl.set("#caret", {{ opacity: 0 }}, t + .45); tl.set("#caret", {{ opacity: 1 }}, t + .9); }}
tl.fromTo("#umark path", {{ strokeDashoffset: 640 }}, {{ strokeDashoffset: 0, duration: .45, ease: "power2.out", immediateRender: false }}, {u["mark"]:.3f});
tl.to("#url", {{ opacity: 0, y: -22, scale: .92, filter: "blur(6px)", duration: .4, ease: "power2.in" }}, {u["hide"]:.3f});
"""
    page = f"""<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&family=Instrument+Serif:ital@0;1&display=block" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1920px;height:1080px;overflow:hidden;background:#000}}
#root{{position:relative;width:1920px;height:1080px;overflow:hidden;font-family:"Montserrat",sans-serif;color:#fff;-webkit-font-smoothing:antialiased}}
#bg{{position:absolute;inset:0}} #bg video{{width:1920px;height:1080px;display:block}}
#frost{{position:absolute;left:{ax}px;top:{ay}px;width:{aw}px;height:{ah}px;border-radius:12px;opacity:0;
  -webkit-backdrop-filter:blur(28px) brightness(.42) saturate(1.2);backdrop-filter:blur(28px) brightness(.42) saturate(1.2);background:rgba(8,8,12,.28)}}
{css}
#url{{position:absolute;left:{CX - 330:.0f}px;width:660px;top:92px;display:flex;justify-content:center;opacity:0;z-index:9}}
.ub{{position:relative;display:flex;align-items:center;gap:14px;height:76px;padding:0 34px 0 28px;border-radius:38px;background:#fff;color:#16161a;
  box-shadow:0 20px 50px rgba(0,0,0,.5),0 4px 12px rgba(0,0,0,.3),0 0 0 1px rgba(0,0,0,.06)}}
.ut{{font-weight:600;font-size:36px;letter-spacing:-.01em;white-space:nowrap;display:flex;align-items:center}}
#caret{{display:inline-block;width:3px;height:38px;margin-left:3px;background:#FF6A13;border-radius:2px}}
#umark{{position:absolute;left:78px;right:30px;bottom:6px;height:20px;width:calc(100% - 108px);overflow:visible}}
#umark path{{fill:none;stroke:#FF6A13;stroke-width:6;stroke-linecap:round;stroke-dasharray:640;stroke-dashoffset:640;opacity:.9}}
</style></head>
<body><div id="root" data-composition-id="tk_{name}" data-start="0" data-duration="{D}" data-width="1920" data-height="1080">
  <div id="bg"><video id="vbase" src="assets/base.mp4" muted playsinline data-start="0" data-duration="{D}" data-track-index="0"></video></div>
  <div id="frost"></div>
  {sk_html}
  {url_html}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{skjs}
{sk_calls}
tl.fromTo("#frost", {{ opacity: 0 }}, {{ opacity: 1, duration: .45, ease: "power1.out", immediateRender: false }}, {max(0, first - 0.15):.3f});
tl.to("#frost", {{ opacity: 0, duration: .5, ease: "power1.in" }}, {exit_t + 0.05:.3f});
{url_js}
tl.to({{}}, {{ duration: {D} }}, 0);
window.__timelines = window.__timelines || {{}};
window.__timelines["tk_{name}"] = tl;
</script></body></html>
"""
    open(f"{P}/index.html", "w").write(page)
    sfx = [(t, k, g) for s, _, _ in tk["screens"] for t, k, g in s.sfx] + tk["sfx"]
    return dict(name=name, t=round(t0, 3), d=D, dir=P, sfx=[[round(t, 3), k, g] for t, k, g in sorted(sfx)])


if not os.path.exists(f"{W}/scenes.py"): sys.exit(f"no {W}/scenes.py: copy scenes_example.py there and write your takeovers")
sys.path.insert(0, W)
import scenes
out = [build(f(T, CX, CY)) for f in scenes.TAKEOVERS]
json.dump(out, open(f"{W}/takeovers.json", "w"), indent=1)
for o in out:
    print(f"{o['name']}: {emap.fmt(o['t'])} for {o['d']:.2f}s, {len(o['sfx'])} sounds -> {o['dir']}")
