#!/usr/bin/env python3
"""burn.py: the HTML tag and the tail() line that put a film burn over a scene change.

    python3 tools/burn.py burn-20 --cut 195 --id b1    # scene change on frame 195 (29.97 fps frame number)
    python3 tools/burn.py burn-44 --close 17.9846 --id b9   # the film ends on the burn's peak (pass END)
    python3 tools/burn.py --list                            # the bundled clips, their length and peak frame

In this style a burn is a light leak, not a cut: it is screen blended at 60% (.burn in the kit) and its brightest
frame sits in the middle of the 8-frame dissolve, 4 frames after the new scene's first frame (--lead 0 puts it on
that frame instead). The clips are 1080x1920 and made in code
(reels-shared/tools/make_burns.py; your own burn footage works too); the timing is counted in frames from
assets/burns/burns.json (peak_frame). Paste the tag before the <audio> tags and the tail() line in the script.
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


def tag(i, clip, start, dur, media=0.0, style=""):
    return ('<div class="burn" id="%s"%s><video id="%sv" class="clip" src="assets/burns/%s" muted playsinline '
            'data-start="%.4f" data-duration="%.4f" data-media-start="%.4f" data-track-index="10"></video></div>'
            % (i, style, i, clip, start, dur, media))


def cut(clip, frame, i="b1", lead=4):
    """A burn whose peak sits `lead` frames after the new scene's first frame. Returns (html, js, peak_time)."""
    k, n, pk, hold = info(clip)
    peak = frame + lead
    start = (peak - pk) * FR + 0.0005
    t = peak * FR + 0.0005
    a, b = t + (hold - pk + 1) * FR, start + n * FR
    return tag(i, k, start, n * FR), 'tail("#%s", %.4f, %.4f);' % (i, a, b), t


def closing(clip, end, i="b9"):
    """The film ends on the burn's peak, at full strength (the one place the burn covers the speaker)."""
    k, n, pk, hold = info(clip)
    last = int(end / FR + 1e-6) - 1                # the last frame that is rendered
    start = (last - pk) * FR + 0.0005
    return tag(i, k, start, end - start, style=' style="opacity:.9"'), "", start


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip", nargs="?")
    ap.add_argument("--cut", type=int, help="frame number of the new scene's first frame")
    ap.add_argument("--lead", type=int, default=4, help="frames from the scene change to the burn's peak (default 4)")
    ap.add_argument("--close", type=float, help="END of the film in seconds")
    ap.add_argument("--id", default="b1")
    ap.add_argument("--list", action="store_true")
    A = ap.parse_args()
    if A.list or not A.clip:
        for k in sorted(DATA):
            _, n, pk, hold = info(k)
            print("%-20s %2d frames  peak %2d  white until %2d" % (k[:-4], n, pk, hold))
        raise SystemExit
    if A.close:
        h, j, t = closing(A.clip, A.close, A.id)
    else:
        h, j, t = cut(A.clip, A.cut, A.id, A.lead)
        print("// peak at %.4f s; whoosh_soft for this change starts at %.3f (scene change - 0.38)" % (t, A.cut * FR - 0.38))
    print(h)
    if j:
        print(j)
