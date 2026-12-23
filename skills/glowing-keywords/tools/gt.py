"""Shared pieces for the glowing-keywords tools: frame maths, probing, source-cut detection, and the lines the tools keep
up to date inside a project's index.html (the layout CSS block, the END/HOLD/HEAD line, the clip durations, the music)."""
import json, os, re, subprocess

FR = 1001 / 30000
W, H = 1080, 1920
MUSIC = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../reels-shared/kit/music/bed-upbeat.wav"))   # another track: --music
# the face in the 1080x1920 frame: where the look was tuned. bake.py aims every new clip at the same place.
FACE_W, EYE_Y, FACE_X = 204, 1252, 540


def run(*a, **k):
    return subprocess.run(list(a), check=True, **k)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=width,height,nb_read_packets", "-of", "csv=p=0", p],
                       capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1]), int(o[2])


def find_cuts(base):
    """Jump cuts inside an already-cut clip: the frame-to-frame change spikes far above its neighbours.
    Returns the first frame of each new shot."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", base, "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 90, 160).astype(np.int16)
    d = np.abs(np.diff(F, axis=0)).mean(axis=(1, 2))
    cuts = []
    for i in range(len(d)):
        near = np.concatenate([d[max(0, i - 12):i], d[i + 1:i + 13]])
        if len(near) and d[i] > max(4 * float(np.median(near)), 2.5):
            cuts.append(i + 1)
    return cuts


def layout_css(L):
    """The block bake.py rewrites. L holds display px (1080x1920)."""
    c, h, o = L["cut"], L["head_in_cut"], L["origin"]
    m = "radial-gradient(%.0fpx %.0fpx at %.0fpx %.0fpx, #000 72%%, transparent 100%%)" % (h[2], h[3], h[0], h[1])
    return ("/* layout:start  written by tools/bake.py from the face position: change bake.json and bake again, not these lines */\n"
            "#cam { transform-origin: %dpx %dpx; }\n"
            ".cutw { left: %.1fpx; top: %.1fpx; width: %.1fpx; height: %.1fpx; }\n"
            ".cutw video, .cutw img { width: %.1fpx; height: %.1fpx; }\n"
            ".cutw.hd { -webkit-mask-image: %s; mask-image: %s; }\n"
            ".lk { top: %dpx; }\n"
            "/* layout:end */") % (o[0], o[1], c[0], c[1], c[2], c[3], c[2], c[3], m, m, L["lockup_top"])


DEFAULT_LAYOUT = {"cut": [136.4, 1055.3, 898.1, 864.7], "head_in_cut": [404, 222, 175, 235], "origin": [540, 1420], "lockup_top": 540, "head": [540, 1277]}


def set_layout(P, L):
    p = P + "/index.html"
    s = open(p, encoding="utf-8").read()
    s2 = re.sub(r"/\* layout:start.*?/\* layout:end \*/", lambda m: layout_css(L), s, count=1, flags=re.S)
    s2 = re.sub(r"HEAD = \[[^\]]*\]", "HEAD = [%d, %d]" % tuple(L["head"]), s2, count=1)
    assert s2 != s or layout_css(L) in s, "index.html has no layout block (/* layout:start ... layout:end */)"
    open(p, "w", encoding="utf-8").write(s2)


def set_timing(P, END, HOLD):
    """Film length and where the footage freezes: the root, the plate, the end still, the music and the END/HOLD line."""
    p = P + "/index.html"
    s = open(p, encoding="utf-8").read()
    e, h = "%.4f" % END, "%.4f" % HOLD
    for pat, rep in ((r'(<div id="root"[^>]*?data-duration=")[\d.]+', r"\g<1>" + e), (r'(<video id="plate"[^>]*?data-duration=")[\d.]+', r"\g<1>" + e),
                     (r'(<img id="cutEi"[^>]*?data-start=")[\d.]+("\s+data-duration=")[\d.]+', r"\g<1>" + h + r"\g<2>" + "%.4f" % (END - HOLD)),
                     (r'(<audio id="mu"[^>]*?data-duration=")[\d.]+', r"\g<1>" + "%.2f" % (END - 0.005)),
                     (r"const END = [\d.]+, HOLD = [\d.]+", "const END = %s, HOLD = %s" % (e, h))):
        s = re.sub(pat, rep, s, count=1)
    open(p, "w", encoding="utf-8").write(s)
    pj = P + "/project.json"
    cfg = json.load(open(pj)) if os.path.exists(pj) else {}
    if cfg.get("music") and os.path.exists(cfg["music"]):
        make_music(cfg["music"], P + "/assets/audio/music.wav", END)


def make_music(src, out, END):
    run("ffmpeg", "-v", "error", "-y", "-i", src, "-t", "%.3f" % (END + 0.005), "-af", "afade=t=out:st=%.3f:d=0.6" % (END - 0.6), "-ac", "2", "-ar", "48000", out)


def set_cuts(P, frames):
    """The CUTS line: jump cuts inside the source that the film still shows (those before the freeze frame)."""
    p = P + "/index.html"
    s = open(p, encoding="utf-8").read()
    ts = [round(f * FR, 4) for f in frames]
    s = re.sub(r"const CUTS = \[[^\]]*\]", "const CUTS = " + json.dumps(ts), s, count=1)
    open(p, "w", encoding="utf-8").write(s)
    return ts
