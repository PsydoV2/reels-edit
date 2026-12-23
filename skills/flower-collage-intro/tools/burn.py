#!/usr/bin/env python3
"""burn.py: the HTML tag and the tail() line that put a film burn's white peak exactly on a cut.

    python3 tools/burn.py burn-44 --cut 194 --id b1     # a cut on frame 194 (29.97 fps frame number)
    python3 tools/burn.py burn-20 --open --id b0       # the film opens on the burn's peak and clears
    python3 tools/burn.py burn-43 --close 18.62 --id b3  # the film ends on the burn's peak (pass END)
    python3 tools/burn.py --list                            # the bundled clips, their length and peak frame

A burn is footage, screen blended over everything. The cut hides under its brightest frame, so the timing is
counted in frames from assets/burns/burns.json (peak_frame). Paste the tag after #fx, the tail() line in the script.
"""
import argparse, json, os

FR = 1001 / 30000
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "..", "assets", "burns", "burns.json")))


def info(clip):
    k = clip if clip.endswith(".mp4") else clip + ".mp4"
    d = DATA[k]
    y, pk = d["yavg"], d["peak_frame"]
    hold = pk
    while hold + 1 < len(y) and y[hold + 1] >= 0.8 * y[pk]:
        hold += 1                                  # last frame that is still close to white
    return k, d["frames"], pk, hold


def tag(i, clip, start, dur, media=0.0):
    return ('<div class="burn" id="%s" data-layout-allow-occlusion><video data-layout-allow-occlusion id="%sv" class="clip" src="assets/burns/%s" muted playsinline '
            'data-start="%.4f" data-duration="%.4f" data-media-start="%.4f" data-track-index="10"></video></div>'
            % (i, i, clip, start, dur, media))


def cut(clip, frame, i="b1"):
    """A burn whose peak sits on the first frame of the new scene. Returns (html, js, cut_time)."""
    k, n, pk, hold = info(clip)
    start = (frame - pk) * FR + 0.0005
    t = frame * FR + 0.0005
    a, b = t + (hold - pk + 1) * FR, start + n * FR
    return tag(i, k, start, n * FR), 'tail("#%s", %.4f, %.4f);' % (i, a, b), t


def opening(clip, i="b0"):
    k, n, pk, hold = info(clip)
    dur = (n - pk) * FR
    return tag(i, k, 0, dur, pk * FR), 'tail("#%s", %.4f, %.4f);' % (i, min(hold - pk + 1, 3) * FR, dur), 0.0


def closing(clip, end, i="b9"):
    k, n, pk, hold = info(clip)
    last = int(end / FR + 1e-6) - 1                # the last frame that is rendered
    start = (last - pk) * FR + 0.0005
    return tag(i, k, start, end - start), "", start


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("clip", nargs="?")
    ap.add_argument("--cut", type=int, help="frame number of the new scene's first frame")
    ap.add_argument("--open", action="store_true")
    ap.add_argument("--close", type=float, help="END of the film in seconds")
    ap.add_argument("--id", default="b1")
    ap.add_argument("--list", action="store_true")
    A = ap.parse_args()
    if A.list or not A.clip:
        for k in sorted(DATA):
            _, n, pk, hold = info(k)
            print("%-20s %2d frames  peak %2d  white until %2d" % (k[:-4], n, pk, hold))
        raise SystemExit
    if A.open:
        h, j, t = opening(A.clip, A.id)
    elif A.close:
        h, j, t = closing(A.clip, A.close, A.id)
    else:
        h, j, t = cut(A.clip, A.cut, A.id)
        print("// cut time: const T = %d * FR + 0.0005;   whoosh1 starts at %.3f (its peak is 0.38 s in)" % (A.cut, t - 0.38))
    print(h)
    if j:
        print(j)
