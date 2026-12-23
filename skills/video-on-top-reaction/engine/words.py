#!/usr/bin/env python3
"""words.py: the words -> index.html. The picture is one baked clip (pic.py). Everything it shows comes from plan.py: CAP, HOT, HOOK, FIX, FIRST."""
from plan import *
w = [(FIX.get(i, FIX.get(x["w"], x["w"])).replace("'", "\u2019"), x["s"]) for i, x in enumerate(WORDS)]; E = [x["e"] for x in WORDS]
DELAY = {}                                                              # a phrase may start up to 0.09 s late so the word before it can be read
# captions: (first word, last word, place) S = just under the seam, F = low on the chest, H = low, under a full-screen opening picture.  hot lines: (lead words, key words, serif words, out)
html, js = [], []; stops = sorted([w[a][1] for a, *_ in CAP] + [w[h[0][0]][1] for h in HOT] + [END + 9])
for i, (a, b, pl) in enumerate(CAP):
    t0 = max(w[a][1] + DELAY.get(a, 0), FIRST.get(a, 0)); nx = min(s for s in stops if s > w[a][1] + .01); vis = nx - w[b][1]
    if vis < .30 and i + 1 < len(CAP) and w[CAP[i + 1][0]][1] == nx: DELAY[CAP[i + 1][0]] = min(.09, .30 - vis); nx += DELAY[CAP[i + 1][0]]
    out = min(nx, E[b] + .42)
    for c in PUSH3:                                                     # a caption leaves with the pictures it was over
        if w[a][1] < c * FR < out: out = c * FR - .01
    for bn, *_ in BURNS:                                                # the words stay above a burn; under the seam they go with the split
        if pl == "S" and w[a][1] < bn * FR < out: out = bn * FR
    for c, d, L in [m for q, m in zip(CAM, CAM[1:]) if LAY[q[2]][3] != LAY[m[2]][3]]:                                                 # while the split slides, no words cross the face: the old phrase is gone before it passes, the new one waits until it has
        if d and L in 'FS':
            if c - .30 < w[a][1] < c + .10 or a in FIRST and c < t0 <= c + .101: t0 = max(t0, c + .10)
            elif w[a][1] <= c - .30 and out > c - .10: out = c - (.10 if pl == 'S' else .05)
    html.append('<div class="cap %s" id="c%d">%s</div>' % (pl, i, " ".join('<span class="w" id="w%d">%s</span>' % (k, w[k][0].rstrip(".,") if k == b else w[k][0]) for k in range(a, b + 1))))
    js += ['W("#w%d",%.4f);' % (k, max(w[k][1], t0)) for k in range(a, b + 1)] + ['O("#c%d",%.4f);' % (i, out)]
for i, (l, k, sf, out) in enumerate(HOT):
    sp = lambda r: " ".join('<span class="w%s" id="w%d">%s</span>' % (" serif" if j in sf else "", j, w[j][0].rstrip(".,")) for j in range(r[0], r[1] + 1))
    html.append('<div class="hot" id="h%d"><div class="lead" data-layout-allow-occlusion>%s</div><div class="key">%s</div></div>' % (i, sp(l), sp(k))); js += ['K("#w%d",%.4f);' % (j, w[j][1]) for j in range(l[0], k[1] + 1)]
    if out: js.append('O("#h%d",%.4f);' % (i, out))
# ---- the headline. "spoken": the lead word by word, the key letter by letter, each on the voice. "screen": there from the first frame, never said
H = dict(dict(lead=[], key=[], out=None, size=(74, 212), serif=False, css="", zoom=1.03), **(HOOK or {})); HJS = ""; CSS = """#hook{position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:540px %dpx;white-space:nowrap}
.hl{position:absolute;font:italic 500 %dpx/1 "IT";letter-spacing:-.04em;word-spacing:.04em;color:#fffdf9;text-shadow:0 0 34px rgba(255,214,170,.35),0 3px 18px rgba(0,0,0,.5)}
.hk{position:absolute;font:%s;filter:drop-shadow(0 0 26px rgba(255,206,156,.30)) drop-shadow(0 8px 30px rgba(0,0,0,.45))}.sp{display:inline-block;width:.2em}
.g{display:inline-block;opacity:0;padding:0 .05em .12em;margin:0 -.05em;line-height:1.1;transform-origin:50%% 70%%}%s""" % (560 if H.get("kind") != "screen" else 300, H["size"][0], ('italic 480 %dpx/1 "FR";font-variation-settings:"opsz" 144,"SOFT" 0,"WONK" 0;letter-spacing:-.034em' if H["serif"] else '780 %dpx/1 "IT";letter-spacing:-.064em') % H["size"][1], H["css"])
if HOOK and H["kind"] == "spoken":
    n_ = 0; L_ = []                                                     # lead: [(left, top, [(word, second), ...])]   key: [(word, second of its first letter, seconds between letters)] at keyat=(left, top)
    for x, y, W_ in H["lead"]:
        L_.append('<div class="hl" style="left:%dpx;top:%dpx">%s</div>' % (x, y, " ".join('<span class="w" id="hw%d">%s</span>' % (n_ + k, q[0].replace("'", "\u2019")) for k, q in enumerate(W_)))); HJS += "".join('K("#hw%d",%.4f);' % (n_ + k, q[1]) for k, q in enumerate(W_)); n_ += len(W_)
    L_.append('<div class="hk" style="left:%dpx;top:%dpx">%s</div>' % (*H["keyat"], '<span class="sp"></span>'.join("".join('<span class="g" id="g%d_%d">%s</span>' % (i, k, c) for k, c in enumerate(q[0].replace("'", "\u2019"))) for i, q in enumerate(H["key"]))))
    html.append('<div id="hook">%s</div>' % "".join(L_)); t0, X = H["key"][0][1], H["out"]
    HJS += "\n" + "".join('L("#g%d_%d",%.4f,.36);' % (i, k, q[1] + k * q[2]) for i, q in enumerate(H["key"]) for k in range(len(q[0]))) + """
tl.fromTo("#hook",{scale:1},{scale:%.3f,duration:%.2f,ease:"sine.inOut",...S},%.3f);
tl.fromTo(".hl",{opacity:1,filter:"blur(0px)",y:0},{opacity:0,filter:"blur(14px)",y:36,duration:.17,ease:"power2.in",...S},%.3f);
tl.fromTo(".hk",{opacity:1,y:0},{opacity:0,y:64,duration:.2,ease:"power2.in",...S},%.3f);""" % (H["zoom"], X - t0 + .3, t0 - .13, X, X + .02)
elif HOOK:
    x, y, tx = H["lead"][0]; html.append('<div id="hook"><div class="hl" style="left:%dpx;top:%dpx">%s</div><div class="hk" style="left:%dpx;top:%dpx"><span class="g" style="opacity:1">%s</span></div></div>' % (x, y, tx.replace("'", "\u2019"), *H["keyat"], H["key"][0][0].replace("'", "\u2019")))
    if H.get("move"): HJS += 'tl.fromTo("#hook",{y:0,scale:1},{y:%d,scale:%.3f,duration:.62,ease:"power3.inOut"},%.3f);' % (H["move"][1], H["move"][2], H["move"][0] - .31)      # (centre second, y, scale): it goes with the picture as the split opens
    HJS += '\ntl.fromTo("#hook",{opacity:1},{opacity:0,duration:.09,ease:"none",...S},%.4f);' % H["out"]
open(P + "/index.html", "w").write('''<!doctype html><html><head><meta charset="utf-8"><title>reel</title><script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script><style>
@font-face{font-family:"IT";src:url(assets/fonts/InterTight-Variable.ttf);font-weight:100 900;font-style:normal}
@font-face{font-family:"IT";src:url(assets/fonts/InterTight-Italic-Var.ttf);font-weight:100 900;font-style:italic}
@font-face{font-family:"FR";src:url(assets/fonts/Fraunces-Italic.woff2);font-weight:100 900;font-style:italic}
html,body{margin:0;background:#0b0b0c}#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#0b0b0c}
#pic{position:absolute;inset:0;width:1080px;height:1920px}
.w{display:inline-block;opacity:0}
.cap{position:absolute;left:0;width:1080px;text-align:center;white-space:nowrap;font:640 58px/1 "IT";letter-spacing:-.032em;word-spacing:.03em;color:#fff;text-shadow:0 1px 3px rgba(0,0,0,.7),0 0 10px rgba(0,0,0,.6),0 1px 22px rgba(0,0,0,.75),0 2px 40px rgba(0,0,0,.7),0 4px 72px rgba(0,0,0,.6)}
.cap.S{top:992px}.cap.F{top:1236px}.cap.H{top:1512px}
.hot{position:absolute;left:0;width:1080px;top:0;height:1920px;text-align:center;white-space:nowrap;filter:drop-shadow(0 1px 4px rgba(0,0,0,.4)) drop-shadow(0 5px 26px rgba(0,0,0,.55))}
.hot .lead,.hot .key{position:absolute;left:0;right:0}
.hot .lead{top:1192px;font:italic 520 54px/1 "IT";letter-spacing:-.03em;word-spacing:.05em;color:#fbf9f5;text-shadow:0 1px 3px rgba(0,0,0,.5),0 0 16px rgba(0,0,0,.6),0 0 44px rgba(0,0,0,.6)}
.hot .key{top:1240px;font:770 132px/1.12 "IT";letter-spacing:-.054em;word-spacing:.075em}
.key .w,.g{background:linear-gradient(180deg,#fff 36%%,#c9c4bc 88%%);-webkit-background-clip:text;background-clip:text;color:transparent}
.key .w{padding:0 .06em .1em;margin:0 -.06em}
.key .serif{font:italic 460 1.24em/.93 "FR";font-variation-settings:"opsz" 144,"SOFT" 0,"WONK" 0;letter-spacing:-.025em;padding:.1em .16em .16em .34em;margin:-.1em -.14em 0 -.32em}
%s</style></head><body><div id="root" data-composition-id="main" data-start="0" data-duration="%.4f" data-width="1080" data-height="1920">
<video class="clip" id="pic" src="assets/v/pic.mp4" data-start="0" data-duration="%.4f" data-track-index="0" muted playsinline></video>
%s
<audio id="mix" src="assets/audio/mix.wav" data-start="0" data-duration="%.4f" data-track-index="5" data-volume="1"></audio>
</div><script>
const tl=gsap.timeline({paused:true}),S={immediateRender:false};
const W=(e,t)=>tl.fromTo(e,{opacity:0,filter:"blur(8px)",y:7},{opacity:1,filter:"blur(0px)",y:0,duration:.15,ease:"power2.out",...S},t);
const K=(e,t)=>tl.fromTo(e,{opacity:0,filter:"blur(16px)",y:12,scale:1.05},{opacity:1,filter:"blur(0px)",y:0,scale:1,duration:.24,ease:"power3.out",...S},t);
const O=(e,t)=>tl.fromTo(e,{opacity:1},{opacity:0,duration:.06,ease:"none",...S},t-.06);
%s
const L=(e,t,d)=>tl.fromTo(e,{opacity:0,scale:1.22,y:18,filter:"blur(26px) brightness(1.6)"},{opacity:1,scale:1,y:0,filter:"blur(0px) brightness(1)",duration:d,ease:"power3.out",...S},t);
%s
window.__timelines=window.__timelines||{};window.__timelines["main"]=tl;
</script></body></html>''' % (CSS, END, END - .002, "\n".join(html), END - .002, "\n".join(js), HJS))
print("index.html", len(CAP), "phrases")
