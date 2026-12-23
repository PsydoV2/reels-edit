#!/usr/bin/env python3
"""burn.py: the HTML tag and the script lines that put a film burn's white peak exactly on a cut.

    python3 tools/burn.py burn-02 --cut 195 --old 4 --new 6 --id b1   # scene 4 -> scene 6 on frame 195 (29.97 fps)
    python3 tools/burn.py burn-20 --open --id b0                     # the film opens out of a burn
    python3 tools/burn.py burn-43 --close 539 --id b9                # the film (539 frames long) ends on a burn's white
    python3 tools/burn.py --list                                      # the bundled clips and their brightest frame

The burns were made in code (reels-shared/tools/make_burns.py; your own burn footage works too) and are screen blended over everything. On a cut it starts a few frames early,
so red rises through the outgoing scene, its brightest frame is the first frame of the new scene, and the orange
tail is faded out instead of dropping off. Paste the tag after the scenes (with the other burns) and the lines in
the script. Rules: fast (about 0.3 s), peaking on the cut, 3 or 4 in a reel plus one in at
the start and one out at the end, and no clip twice.
"""
import argparse, json, os

FR = 1001 / 30000
HERE = os.path.dirname(os.path.abspath(__file__))
BURNS = os.path.join(HERE, "..", "assets", "burns")
DATA = {k: v for k, v in json.load(open(os.path.join(BURNS, "burns.json"))).items() if os.path.exists(os.path.join(BURNS, k))}
TAG = ('<div class="burn" id="%s"><video id="%sv" class="clip" src="assets/burns/%s" muted playsinline '
       'data-start="%.4f" data-duration="%.4f" data-media-start="%.4f" data-track-index="10"></video></div>')


def info(clip):
    k = clip if clip.endswith(".mp4") else clip + ".mp4"
    y = DATA[k]["yavg"]
    peak = max(range(len(y)), key=lambda i: y[i])                  # the brightest frame: this one sits on the cut
    last = max(i for i, v in enumerate(y) if v >= 0.97 * y[peak])  # the last frame that is still at the peak
    return k, len(y), peak, last


def cut(clip, frame, old=1, new=2, i="b1"):
    """(html, js) for a burn whose brightest frame is frame `frame` of the film, the first frame of scene `new`."""
    k, n, peak, _ = info(clip)
    start = max(0, frame - peak) * FR + 0.0005
    skip = max(0, peak - frame)
    end = start + (n - skip) * FR
    html = TAG % (i, i, k, start, (n - skip) * FR, skip * FR)
    js = 'burnCut(%d, %d, fr(%d)); tail("#%s", fr(%d), %.4f);' % (old, new, frame, i, frame + 2, end)
    return html, js


def opener(clip, i="b0"):
    k, n, peak, _ = info(clip)
    d = (n - peak) * FR
    return TAG % (i, i, k, 0, d, peak * FR), 'tail("#%s", 0.07, %.4f);' % (i, d)


def closer(clip, total, i="b9"):
    k, n, _, last = info(clip)
    f = last + 1
    return TAG % (i, i, k, (total - f) * FR + 0.0005, f * FR - 0.001, 0), "// %s needs no script line: its last frame is the film's last frame" % i


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip", nargs="?")
    ap.add_argument("--cut", type=int, help="frame number of the new scene's first frame")
    ap.add_argument("--old", type=int, default=1, help="number of the scene that ends on the cut")
    ap.add_argument("--new", type=int, default=2, help="number of the scene that starts on the cut")
    ap.add_argument("--open", action="store_true", help="the film starts on this burn's peak")
    ap.add_argument("--close", type=int, metavar="FRAMES", help="the film is this many frames long and ends on this burn's peak")
    ap.add_argument("--id", default="b1")
    ap.add_argument("--list", action="store_true")
    A = ap.parse_args()
    if A.list or not A.clip or (A.cut is None and not A.open and A.close is None):
        for k in sorted(DATA):
            _, n, peak, last = info(k)
            print("%-10s %2d frames (%.2f s), brightest on frame %2d, still at the peak on frame %2d" % (k[:-4], n, n * FR, peak, last))
        raise SystemExit
    h, j = opener(A.clip, A.id) if A.open else closer(A.clip, A.close, A.id) if A.close is not None else cut(A.clip, A.cut, A.old, A.new, A.id)
    print(h)
    print(j)
