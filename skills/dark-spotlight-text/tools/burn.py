#!/usr/bin/env python3
"""burn.py: the HTML tag and the burnFade() line that put a film burn's bright peak exactly on a cut.

    python3 tools/burn.py burn-33 --cut 194 --id b1    # a cut whose new scene starts on frame 194 (29.97 fps)
    python3 tools/burn.py --list                       # the bundled clips: length, the frame that turns bright

The burns are 1080x1920 clips made in code (reels-shared/tools/make_burns.py), screen blended over everything. It starts a few frames before the cut,
so red rises through the outgoing scene's defocus, its first bright frame is the first frame of the new scene, and
the orange tail is faded out 0.16 s later. Paste the tag after the scenes and the burnFade() line in the script.
Use burns only on the bigger turns (a cut from a black card back to the speaker, for example), at most 3 or 4 in
a film, no clip twice. Your own burn clips work too: add them to assets/burns and burns.json (yavg = mean luma per frame).
"""
import argparse, json, os

FR = 1001 / 30000
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "..", "assets", "burns", "burns.json")))
DATA = {k: v for k, v in DATA.items() if os.path.exists(os.path.join(HERE, "..", "assets", "burns", k))}


def info(clip):
    k = clip if clip.endswith(".mp4") else clip + ".mp4"
    y = DATA[k]["yavg"]
    pk = max(y)
    rise = next(i for i, v in enumerate(y) if v >= 0.9 * pk)       # first bright frame: this one sits on the cut
    hold = rise
    while hold + 1 < len(y) and y[hold + 1] >= 0.8 * pk:
        hold += 1                                                   # last frame that is still close to the peak
    return k, len(y), rise, hold


def cut(clip, frame, i="b1"):
    """Returns (html, js, cut_time) for a burn whose first bright frame is frame `frame` of the film."""
    k, n, rise, hold = info(clip)
    start = (frame - rise) * FR + 0.0005
    t = frame * FR + 0.0005
    fade = max(2, hold - rise) * FR                                 # seconds after the cut where the fade begins
    frames = min(n, rise + int(round((fade + 0.16) / FR)) + 1)
    html = ('<div class="burn" id="%s"><video id="%sv" class="clip" src="assets/burns/%s" muted playsinline '
            'data-start="%.4f" data-duration="%.4f" data-media-start="0" data-track-index="10"></video></div>'
            % (i, i, k, start, frames * FR))
    return html, 'burnFade("#%s", fr(%d), %.3f);' % (i, frame, fade), t


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip", nargs="?")
    ap.add_argument("--cut", type=int, help="frame number of the new scene's first frame")
    ap.add_argument("--id", default="b1")
    ap.add_argument("--list", action="store_true")
    A = ap.parse_args()
    if A.list or not A.clip or A.cut is None:
        for k in sorted(DATA):
            _, n, rise, hold = info(k)
            print("%-10s %2d frames  bright from frame %2d to %2d (%.2f s near white)" % (k[:-4], n, rise, hold, (hold - rise + 1) * FR))
        raise SystemExit
    h, j, t = cut(A.clip, A.cut, A.id)
    print("// cut at %.4f s; whoosh_soft starts at %.3f" % (t, t - 0.21))
    print(h)
    print(j)
