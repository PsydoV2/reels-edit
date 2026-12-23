#!/usr/bin/env python3
"""Start, time and build a paper cut-out explainer.

    make.py new <name> [--narration voice.wav] [--music calm|steady|warm-pulse|upbeat|<file>|none]
        copies the template to $REELS_HOME/<name> (default ~/reels/<name>) and builds it. With a narration the word times are set
        from it. Without one the voice is silent and the template's own times are used, so it always runs.
    make.py time <name>      after changing the captions in film.json or replacing work/narration.wav: finds the word times again
    make.py build <name> [--music ...]      after any other change: writes index.html and the sound

The captions in film.json ARE the script: every spoken word is in them, in order (lead, big, tail, then the headline). That is how
the words of a narration find their place."""
import argparse, json, math, os, pathlib, re, shutil, subprocess, sys, wave
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent; HOME = pathlib.Path(os.environ.get("REELS_HOME", os.path.expanduser("~/reels")))
SHARED = next((p for p in (ROOT.parent / "reels-shared", pathlib.Path.home() / ".claude/skills/reels-shared") if p.exists()), ROOT.parent / "reels-shared")
SR = 48000; FR = 1001 / 30000


def run(*c): return subprocess.run([str(x) for x in c], check=True)


def page(d, F, END, CTAN, T7, aud):
    """film.json + film.css + film.js + the picture sizes -> index.html"""
    man = json.loads((d / "assets/img/manifest.json").read_text()); R = str(d)
    def im(id, name=None, style="", cls=""):
        n = name or id; d = man[n]
        return '<img class="pc %s" id="%s" src="assets/img/%s.webp" width="%d" height="%d" data-w="%d" data-h="%d" alt="" style="%s">' % (cls, id, n, d["w"], d["h"], d["w"], d["h"], style)
    def sheet(id, name, h):
        return '<img class="pc" id="%s" src="assets/img/%s.webp" width="1400" height="%d" data-w="1400" data-h="%d" alt="">' % (id, name, h, h)
    def cap(id, a, big, c, size=None, dark=False):
        s = size or min(150, int(706 / (0.62 * len(big))))
        return ('<div class="cap" id="%s" data-layout-allow-occlusion><div class="cs" style="font-size:%dpx"><span class="script" data-layout-allow-occlusion>%s</span></div><div class="cb" style="font-size:%dpx">%s</div><div class="cl"><span data-layout-allow-occlusion>%s</span></div></div>'
                % (id, min(88, int(720 / (0.44 * len(a)))), a, s, "".join('<i class="sp"></i>' if x == " " else "<i data-layout-allow-occlusion>%s</i>" % x for x in big), c))
    def C(id):
        c = next(c for c in F["captions"] if c["id"] == id); return cap(id, c["lead"], c["big"], c["tail"])
    def bar(id, top):
        return '<div class="bar" id="%s" style="top:%dpx"><svg viewBox="0 0 24 24" width="40" height="40"><path d="M10.5 4a6.5 6.5 0 1 0 0 13a6.5 6.5 0 0 0 0-13M15.4,15.4L20.5,20.5" fill="none" stroke="#ff6a1f" stroke-width="2.6" stroke-linecap="round"/></svg><span class="ty" data-layout-allow-occlusion></span><b class="send"><svg viewBox="0 0 24 24" width="30" height="30"><path d="M12 19V5M5.5 11.5 12 5l6.5 6.5" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/></svg></b></div>' % (id, top)
    def star(id):
        out, inn = [], []
        for i in range(26):
            a = math.pi * i / 13; r = (200 if i % 4 == 0 else 160) if i % 2 == 0 else 66
            out.append("%.1f,%.1f" % (math.sin(a) * (r + 22), -math.cos(a) * (r + 22))); inn.append("%.1f,%.1f" % (math.sin(a) * r, -math.cos(a) * r))
        return '<svg class="pc" id="%s" width="480" height="480" data-w="480" data-h="480" viewBox="-240 -240 480 480"><polygon points="%s" fill="#f1ece2" stroke="#f1ece2" stroke-width="10" stroke-linejoin="round"/><polygon points="%s" fill="#ff6a1f"/></svg>' % (id, " ".join(out), " ".join(inn))
    birds = lambda p: "".join(im("%sb%d" % (p, i), "bird%d" % i) for i in (1, 4, 6, 3))
    box = lambda id: '<div class="bx" id="%s"><u></u><u></u><u></u><u></u><em></em></div>' % id
    RAW = json.load(open(R + "/assets/img/raw.json")); PTH = "M" + " L".join("%s %s" % tuple(p) for p in RAW["pts"])
    S = {}
    S["s1"] = ('<div class="cam" id="c1"><img class="bg" id="sky1" src="assets/img/sky.jpg" width="1620" height="911" alt="">' + sheet("bt1", "black_top", 1200) + sheet("bb1", "black_bot", 2000)
      + '<div class="title" id="t1" data-layout-allow-occlusion><span>' + "".join("<i data-layout-allow-occlusion>%s</i>" % x for x in F["title"][0]) + '</span><span class="gap"></span><span>' + "".join("<i data-layout-allow-occlusion>%s</i>" % x for x in F["title"][1]) + "</span></div>"
      + star("st1") + im("hall") + birds("s1") + im("cy1", "cypress") + im("ok1", "oak") + "</div><div class='foot'></div>" + bar("bar1", 286) + C("k1") + C("k2"))
    S["s2"] = ('<div class="cam" id="c2"><img class="bg" id="wc" src="assets/img/watercolor.jpg" width="1188" height="2112" alt=""><img class="pc" id="sun" src="assets/img/sun.webp" width="600" height="600" data-w="600" data-h="600" alt="">'
      + '<div class="pc reelsh" id="reelsh" data-w="330" data-h="330"></div>' + im("reel") + '<div class="pc" id="tvw" data-w="1017" data-h="1300">' + im("tv2", "tv", "position:absolute") + '<div class="scr" id="term"></div></div>'
      + '<div class="pc" id="edw" data-w="EW" data-h="EH"><img id="raw" src="assets/img/raw.jpg" width="%d" height="%d" alt="" style="left:%dpx;top:%dpx"><img id="rawh" src="assets/img/rawhole.webp" width="%d" height="%d" alt="" style="left:%dpx;top:%dpx">' % ((RAW["w"], RAW["h"], RAW["dx"], RAW["dy"]) * 2)
      + '<img id="editor" src="assets/img/editor.webp" width="EW" height="EH" alt=""><svg id="trace" viewBox="0 0 EW EH" width="EW" height="EH"><path d="%s" pathLength="1" stroke="#fff" stroke-width="15"/><path d="%s" pathLength="1" stroke="#ff6a1f" stroke-width="8"/></svg></div>' % ((PTH,) * 2) + im("hand") + im("camera") + box("bx1") + box("bx2") + box("bx3") + box("bx4") + "</div><div class='foot'></div>" + C("ka") + C("kb") + C("k3"))
    S["s2"] = S["s2"].replace("EW", str(man["editor"]["w"])).replace("EH", str(man["editor"]["h"]))
    S["s3"] = ('<img class="bg" id="blue" src="assets/img/bluepaper.jpg" width="1188" height="2300" alt="">' + im("fc1", "cloud3") + im("fc2", "cloud1") + im("fc3", "cloud4") + im("fc4", "cloud2") + im("plane") + im("tower") + im("houses") + im("cy3", "cypress") + im("ok3", "oak")
      + im("nc1", "cloud2") + im("nc2", "cloud1") + im("nc3", "cloud4") + '<div class="tag" id="tag"><span data-layout-allow-occlusion>' + F["tag"] + '</span></div>' + "<div class='foot'></div>" + bar("bar3", 1010) + C("k4") + C("k4b"))
    code = "".join("<p><s>%-9s</s><q>%s</q></p>" % tuple(x) for x in F["notes"]["list"]); lap = F["notes"]["laptop"]
    blocks = "".join('<b style="left:%d%%;width:%d%%;top:%dpx;background:%s"></b>' % q for q in [(0, 24, 0, "#4e8df5"), (25, 18, 0, "#4e8df5"), (44, 30, 0, "#4e8df5"), (75, 25, 0, "#4e8df5"), (4, 30, 46, "#f2b640"), (36, 16, 46, "#f2b640"), (60, 34, 46, "#f2b640"), (0, 100, 92, "#3fbf7f"), (8, 10, 138, "#ff6a1f"), (30, 8, 138, "#ff6a1f"), (52, 12, 138, "#ff6a1f"), (80, 9, 138, "#ff6a1f")])
    S["s5"] = ('<div class="cam" id="c5"><img class="bg" id="dk1" src="assets/img/desk.jpg" width="1188" height="2112" alt=""><img class="bg" id="dk2" src="assets/img/desk.jpg" width="1188" height="2112" alt="">'
      + im("typewriter") + '<div class="pc" id="newsw" data-w="1080" data-h="1409">' + im("news", style="position:absolute") + '<div class="hl" id="hl1"></div><div class="hl" id="hl2"></div><svg id="strike" viewBox="0 0 1080 1409" width="1080" height="1409"><path d="M168 492 C 330 440, 520 470, 880 414 M 190 452 C 420 500, 640 436, 900 470" fill="none" stroke="#e0301e" stroke-width="20" stroke-linecap="round" pathLength="1"/></svg></div>'
      + '<div class="pc note" id="n1" data-w="420" data-h="230"><h5>%s</h5><div class="mini"><span>%s</span></div></div>' % tuple(F["notes"]["note"])
      + '<div class="pc note code" id="n2" data-w="400" data-h="270">' + code + "</div>"
      + '<div class="pc note photo" id="n3" data-w="300" data-h="420"><img src="assets/img/still1.jpg" width="264" height="384" alt=""></div>'
      + '<div class="pc note tl" id="n4" data-w="440" data-h="252"><div>' + blocks + "</div></div>"
      + '<div class="pc" id="lapw" data-w="738" data-h="681">' + im("laptop", style="position:absolute") + '<div id="lscr"><div class="lh"><span>' + lap["name"] + '</span></div><div class="lr"><span id="lst"></span><span id="lpc">0%</span></div><div class="pb"><i id="lpb"></i></div><div class="fl" id="lfl">' + lap["result"] + '</div><div class="fs" id="lfs">' + lap["small"] + '</div></div></div>'
      + '<svg class="str" viewBox="1180 0 1080 1920" width="1080" height="1920"><path id="sg1" d="M1488 330 L1722 536" pathLength="1"/><path id="sg2" d="M1965 302 L1722 536" pathLength="1"/></svg>'
      + "".join('<i class="pc pin" id="p%d" data-w="26" data-h="26"></i>' % i for i in range(1, 4))
      + '<svg class="str" id="ring" viewBox="1180 0 1080 1920" width="1080" height="1920"><path d="M1480 720 C 1700 600, 2080 660, 2060 880 C 2040 1100, 1560 1130, 1440 960 C 1380 830, 1520 690, 1790 668" pathLength="1"/></svg>'
      + "</div><div class='foot'></div>" + C("k5") + C("k6"))
    S["s7"] = ('<div class="cam" id="c7"><img class="bg" id="sky7" src="assets/img/sky.jpg" width="1620" height="911" alt="">' + sheet("bt7", "black_top2", 1300) + sheet("bb7", "black_bot2", 2000) + birds("s7")
      + '<div class="pc" id="tvf" data-w="1017" data-h="1300">' + im("tv7", "tv", "position:absolute") + '<div class="scr" id="tvs">TVCLIP<div class="scan"></div></div></div></div><div class="foot"></div>' + C("k7")
      + '<div class="pc" id="ctaw" data-w="660" data-h="360"><div class="ctin"><div class="cc" data-layout-allow-occlusion>' + F["card"][0] + '</div><div class="cp" data-layout-allow-occlusion>' + F["card"][1] + '<svg id="ring7" viewBox="0 0 640 200" width="640" height="184" preserveAspectRatio="none"><path d="M560 44 C 430 6, 130 10, 52 72 C 2 122, 92 180, 320 184 C 540 188, 642 140, 602 82 C 576 46, 500 30, 428 30" pathLength="1"/></svg></div><div class="cf" data-layout-allow-occlusion>' + F["card"][2] + '</div></div></div>' + star("st7"))
    if (d / "assets/v/tv.mp4").exists():                 # your own clip on the last TV (642x496, cropped to fill)
        a = round(T7 - .23, 3); tv = '<video id="tvv" class="clip" src="assets/v/tv.mp4" muted playsinline data-start="%.3f" data-duration="%.3f" data-media-start="0" data-track-index="2"></video>' % (a, END - a - .01)
    else: tv = '<div id="tvi"><img class="pc" id="tvsky" src="assets/img/sky.jpg" width="980" height="551" data-w="980" data-h="551" alt=""><div id="tvh" class="pc">' + im("tvc1", "cloud1") + im("tvhall", "hall") + im("tvplane", "plane") + '</div><div id="tvt" class="pc">' + im("tvc2", "cloud2") + im("tvtower", "tower") + "</div></div>"
    S["s7"] = S["s7"].replace("TVCLIP", tv)
    html = "".join('<div id="%s" class="scene" data-layout-allow-overflow data-layout-allow-overlap>%s</div>\n' % kv for kv in S.items())
    html += '<div class="scene" id="wipes" data-layout-allow-overflow data-layout-allow-overlap>' + sheet("shc", "sheet_cream", 2760) + sheet("shb", "sheet_blue", 2760) + "</div>"
    (d / "index.html").write_text("""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
%s</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="%s" data-width="1080" data-height="1920">
%s
%s
</div>
<script>
const END=%s,CTAN=%s,FILM=%s,RAW=%s;
%s
</script></body></html>
""" % ((d / "film.css").read_text(), END, html, aud, END, CTAN, json.dumps(F, ensure_ascii=False), json.dumps(RAW), (d / "film.js").read_text()))


def cues(F, END):
    """the sound list: (file, start, longest length, volume), each tied to the move it belongs to"""
    W, q = F["times"], []
    def s(f, t, d, v): q.append((f, max(0, t), d, v))
    T2, T3, T5, T6, T7 = W["ka"][0] + .1, W["k4"][0] - .59, W["k5"][0] + .02, W["k6"][0] + .16, W["k7"][0] + .21; CUT, ALL, CTA = W["k3"][0] - .8, W["k3"][0] - .22, W["end"] + .08
    def ticks(t, n, gap, v):
        for i in range(n): s("tick-%d" % (i % 2 + 1), t + i * gap, .17, v)
    s("whoosh_soft", 0, .9, .4); s("pop-1", .42, .26, .2); s("pop-2", .62, .19, .16); ticks(.78, 8, .155, .1); s("ding-2", W["k2"][1] + .06, 1.2, .1)
    for t, v in ((T2, .42), (T3, .42), (T7 - .2, .45)): s("whoosh-1", t - .48, .9, v)                       # the two torn sheets, then the last scene rising
    s("pop-1", T2 + .3, .26, .2); ticks(CUT - 1.44, 9, .155, .2); s("shutter", CUT - .02, .37, .2); s("whoosh_soft", CUT + .02, .9, .3)      # scissors, then the backdrop drops
    for i, t in enumerate((.04, .24, .42, .62)): s("pop-%d" % (i % 2 + 1), ALL + t, .19, .2)
    ticks(T3 + .44, 6, .11, .1); f = W["k4"][1] + .06; s("riser-1", f - .3, 1.0, .18); s("whoosh_soft", f + .4, .9, .42); s("swish-1", W["k4b"][0] + .58, .67, .16); s("pop-1", W["k4b"][1] + .56, .26, .22)
    s("whoosh_soft", T5 - .25, .9, .32); h = W["headline"]; ticks(h[0], 8, .077, .13); ticks(h[1], 5, .0625, .13); s("swish-2", h[1] + .42, .19, .34)
    s("whoosh_soft", T6 - .2, .9, .32)
    for i in range(4): s("pop-%d" % (i % 2 + 1), T6 + .22 + i * .11, .19, .18)
    s("ding-2", W["k6"][1] + .04, 1.2, .12); s("swish-1", W["k6"][1] + .18, .67, .16); s("shutter", W["k7"][1], .37, .1)
    s("whoosh_soft", CTA - .14, .9, .3); s("pop-1", CTA + .46, .26, .2); s("swish-1", CTA + .56, .67, .12)
    return sorted(q, key=lambda x: x[1])


def rd(f, af="anull", ch=1): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-af", af, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, ch).astype("f8")


def wr(f, a):
    w = wave.open(str(f), "wb"); w.setnchannels(a.shape[1]); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes()); w.close()


def sound(d, END, music):
    """voice.wav: the narration, levelled. bed.wav: the music, looped to length and ducked under the voice."""
    au = d / "assets/audio"; au.mkdir(parents=True, exist_ok=True); N = int(END * SR); out = np.zeros((N, 1)); nar = d / "work/narration.wav"; (au / "bed.wav").unlink(missing_ok=True)
    if nar.exists():
        v = rd(nar, "highpass=f=70,acompressor=threshold=-26dB:ratio=3:attack=8:release=140:makeup=2,equalizer=f=3200:t=q:w=1.2:g=1.5,loudnorm=I=-15.5:TP=-2:LRA=9:linear=false")[:N]; out[:len(v)] = v
    wr(au / "voice.wav", np.repeat(out, 2, 1))
    if music == "none": return False
    src = pathlib.Path(music) if pathlib.Path(music).is_file() else SHARED / "kit/music" / f"bed-{music}.wav"; m = rd(src, ch=2); x = int(.5 * SR)
    r = np.linspace(0, np.pi / 2, x)[:, None]
    while len(m) < N: m = np.vstack([m[:-x], m[-x:] * np.cos(r) + m[:x] * np.sin(r), m[x:]])                 # loop with a half second crossfade
    m = m[:N]; k = int(1.6 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]
    h = 480; e = np.array([np.abs(out[i:i + h]).max() for i in range(0, N, h)]) > .02
    on = np.array([e[max(0, i - 25):i + 30].any() for i in range(len(e))]).astype(float); g = np.zeros(len(on)); y = on[0]
    for i, q in enumerate(on): y += (q - y) * (.12 if q > y else .045); g[i] = y
    g = np.interp(np.arange(N), np.arange(len(g)) * h, g); wr(au / "bed.wav", m * (.36 * (1 - g) + .22 * g)[:, None] * (.13 / max(1e-4, np.sqrt((m ** 2).mean()))))
    return True


def build(d, music):
    F = json.loads((d / "film.json").read_text()); W = F["times"]; END = round(math.ceil((W["end"] + 3.2) / FR) * FR, 4); CTAN = round(W["end"] + 2.37, 3)
    bed = sound(d, END, music); au = d / "assets/audio"; tracks, aud = [], ""
    for i, (f, t, L, v) in enumerate(cues(F, END)):
        shutil.copy(SHARED / "kit/sfx" / f"{f}.wav", au / f"{f}.wav"); L = min(L, END - t - .01); k = next((j for j, e in enumerate(tracks) if e <= t), None)
        if k is None: tracks.append(0); k = len(tracks) - 1
        tracks[k] = t + L; aud += '<audio id="fx%02d" class="clip" src="assets/audio/%s.wav" data-start="%.3f" data-duration="%.3f" data-track-index="%d" data-volume="%.2f"></audio>\n' % (i, f, t, L, 30 + k, v)
    for n, (k, f) in enumerate([("vo", "voice")] + ([("mu", "bed")] if bed else [])): aud += '<audio id="%s" class="clip" src="assets/audio/%s.wav" data-start="0" data-duration="%.3f" data-track-index="%d" data-volume="1"></audio>' % (k, f, END - .01, 20 + n)
    page(d, F, END, CTAN, W["k7"][0] + .21, aud); print(f"{d / 'index.html'}: {END} s, {round(END / FR)} frames" + ("" if (d / "work/narration.wav").exists() else ", silent voice"))


def time_words(d):
    """the narration's words, in order, onto the captions' words"""
    F = json.loads((d / "film.json").read_text()); raw = d / "work/heard.json"; run(sys.executable, SHARED / "tools/transcribe.py", d / "work/narration.wav", "-o", raw); heard = json.loads(raw.read_text())
    n = lambda x: len(x.split()); want = [w for c in F["captions"] for w in " ".join([c["lead"], c["big"], c["tail"], *c.get("headline", [])]).split()]
    print("  ".join(f'{h["w"]}@{h["s"]:.2f}' for h in heard))
    if len(want) != len(heard):
        print(f"\nThe narration has {len(heard)} words, the captions in film.json have {len(want)}. Change the captions so every spoken word is in them, in order,\n"
              f"and run: make.py time {d.name}. If the listener split or joined a word, set the times in film.json by hand (seconds: lead, big, tail)."); return
    i, T = 0, {}
    for c in F["captions"]:
        t = []
        for part in (c["lead"], c["big"], c["tail"]): t.append(round(heard[i]["s"], 3) if part else None); i += n(part)
        T[c["id"]] = t
        if "headline" in c:
            T["headline"] = []
            for part in c["headline"]: T["headline"].append(round(heard[i]["s"], 3)); i += n(part)
    T["end"] = round(heard[-1]["e"] + .1, 3); F["times"] = T; s = json.dumps(F, indent=2, ensure_ascii=False)
    (d / "film.json").write_text(re.sub(r"\[\s+([^\[\]{}]*?)\s+\]", lambda m: "[" + re.sub(r"\s*\n\s*", " ", m[1]) + "]", s) + "\n"); print("word times set in film.json")


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("cmd", choices=["new", "time", "build"]); ap.add_argument("name"); ap.add_argument("--narration"); ap.add_argument("--music", default="warm-pulse"); a = ap.parse_args(); d = HOME / a.name
if a.cmd == "new":
    if d.exists(): sys.exit(f"{d} exists already")
    shutil.copytree(ROOT / "template", d)
    for x in ("work", "qa", "renders", "final"): (d / x).mkdir()
    if a.narration: run("ffmpeg", "-v", "error", "-y", "-i", a.narration, "-vn", "-ar", SR, "-ac", 2, d / "work/narration.wav"); time_words(d)
if a.cmd == "time": time_words(d)
build(d, a.music)
