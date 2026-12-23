#!/usr/bin/env python3
"""phoneview.py <reel.mp4 | frame.png ...> [--at 1,5,9.5 | --n 8] [-o sheet.jpg] [--tile 300] [--print]

Shows a 9:16 reel (1080x1920) the way an iPhone shows it in Instagram Reels, so nothing important ends up cropped
or under the app's buttons. For each frame it draws two tiles side by side:

  left   the full frame with the rule drawn on it: grey = cut off by the phone, red = under Instagram's own UI,
         green line = the safe box. Words, numbers, logos, faces, card edges and labels stay inside the green line.
  right  what the phone shows: the sides cropped, with a mock of the header, the buttons, the handle and the caption.

Measured by lining an iPhone screenshot of a posted reel up against its file (docs/safe-area.md).
All numbers are in the 1080x1920 frame. Other sizes are scaled to it first.

    --at     times in seconds (video input). Default: --n 8 frames spread over the video
    --print  print the numbers and exit
"""
import argparse, os, subprocess, sys, tempfile
import cv2, numpy as np

W, H = 1080, 1920
SAFE = dict(
    crop=(52, 1028),         # the phone shows only this x range (iPhone 9:19.5; the video is scaled past the screen's sides)
    box=(100, 270, 980, 1590),   # safe box: x0, y0, x1, y1 (iPhone-aspect width with a margin, clear of header and handle)
    rail=(890, 1150),        # below y 1150 keep x under 890: like, comment, repost, send, save and the audio tile sit there
    header=242,              # "Reels / Friends" tabs and the status bar end here
    handle=1610,             # profile picture and handle start here; caption line 1740, progress bar 1883
)


def frames_from(path, times, n):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout or 0)
    if not times:
        times = [round(dur * (i + 0.5) / n, 2) for i in range(n)]
    out, tmp = [], tempfile.mkdtemp()
    for t in times:
        f = os.path.join(tmp, "%08.3f.png" % t)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", path, "-frames:v", "1", "-update", "1", f], check=True)
        if os.path.exists(f):
            out.append(("%.2fs" % t, cv2.imread(f)))
    return out


def fit(im):
    if im.shape[1] != W or im.shape[0] != H:
        im = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
    return im


def tint(im, x0, y0, x1, y1, col, a):
    roi = im[y0:y1, x0:x1].astype(np.float32)
    im[y0:y1, x0:x1] = (roi * (1 - a) + np.array(col, np.float32) * a).astype(np.uint8)


def guide(im):
    g = im.copy()
    c0, c1 = SAFE["crop"]; x0, y0, x1, y1 = SAFE["box"]; rx, ry = SAFE["rail"]
    RED, GREEN = (40, 40, 235), (90, 230, 90)
    tint(g, 0, 0, W, y0, RED, .38); tint(g, 0, y1, W, H, RED, .38); tint(g, rx, ry, W, y1, RED, .38)
    tint(g, 0, 0, c0, H, (0, 0, 0), .72); tint(g, c1, 0, W, H, (0, 0, 0), .72)
    pts = np.array([[x0, y0], [x1, y0], [x1, ry], [rx, ry], [rx, y1], [x0, y1]], np.int32)
    cv2.polylines(g, [pts], True, GREEN, 6, cv2.LINE_AA)
    return g


def phone(im):
    c0, c1 = SAFE["crop"]
    p = im[:, c0:c1].copy()
    p = cv2.copyMakeBorder(p, 0, 202, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0))   # the tab bar sits under the video
    WHT = (255, 255, 255); F = cv2.FONT_HERSHEY_SIMPLEX
    x = lambda v: int(v - c0)
    cv2.putText(p, "Reels", (x(330), 222), F, 1.9, WHT, 5, cv2.LINE_AA)
    cv2.putText(p, "Friends", (x(520), 222), F, 1.9, (200, 200, 200), 5, cv2.LINE_AA)
    cv2.line(p, (x(110), 196), (x(150), 196), WHT, 5, cv2.LINE_AA); cv2.line(p, (x(130), 176), (x(130), 216), WHT, 5, cv2.LINE_AA)
    for y in (1225, 1335, 1445, 1560, 1675):                                        # like, comment, repost, send, save
        cv2.circle(p, (x(954), y), 30, WHT, 5, cv2.LINE_AA)
    cv2.rectangle(p, (x(920), 1765), (x(988), 1833), WHT, 5, cv2.LINE_AA)           # audio tile
    cv2.circle(p, (x(137), 1650), 40, WHT, -1, cv2.LINE_AA)                         # profile picture
    cv2.putText(p, "yourhandle", (x(196), 1662), F, 1.2, WHT, 3, cv2.LINE_AA)
    cv2.putText(p, "The caption sits on this line ...", (x(92), 1752), F, 1.15, WHT, 3, cv2.LINE_AA)
    cv2.putText(p, "Followed by ...", (x(240), 1826), F, 1.0, (210, 210, 210), 2, cv2.LINE_AA)
    cv2.line(p, (x(92), 1883), (x(985), 1883), (150, 150, 150), 4, cv2.LINE_AA)
    cv2.rectangle(p, (x(112), 1940), (x(968), 2090), (70, 70, 70), -1, cv2.LINE_AA)   # tab bar
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", nargs="*"); ap.add_argument("--at"); ap.add_argument("--n", type=int, default=8)
    ap.add_argument("-o", "--out", default="phoneview.jpg"); ap.add_argument("--tile", type=int, default=300)
    ap.add_argument("--print", action="store_true")
    A = ap.parse_args()
    if A.print or not A.src:
        x0, y0, x1, y1 = SAFE["box"]
        print("frame 1080x1920\nphone shows x %d-%d\nsafe box x %d-%d, y %d-%d (%d x %d)\nbelow y %d keep x under %d (buttons)\n"
              "header ends y %d, handle starts y %d" % (*SAFE["crop"], x0, x1, y0, y1, x1 - x0, y1 - y0, SAFE["rail"][1], SAFE["rail"][0],
                                                       SAFE["header"], SAFE["handle"]))
        return
    items = []
    for s in A.src:
        if s.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
            items.append((os.path.splitext(os.path.basename(s))[0], cv2.imread(s)))
        else:
            items += frames_from(s, [float(t) for t in A.at.split(",")] if A.at else None, A.n)
    items = [(n, fit(i)) for n, i in items if i is not None]
    if not items:
        sys.exit("no frames")
    tw = A.tile; th = int(tw * H / W); pw = int(th * 976 / 2122); gap = 10
    cells = []
    for name, im in items:
        a = cv2.resize(guide(im), (tw, th), interpolation=cv2.INTER_AREA)
        b = cv2.resize(phone(im), (pw, th), interpolation=cv2.INTER_AREA)
        cell = np.full((th + 30, tw + pw + gap, 3), 24, np.uint8)
        cell[30:, :tw] = a; cell[30:, tw + gap:] = b
        cv2.putText(cell, name + "   file | phone", (6, 21), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 230, 255), 1, cv2.LINE_AA)
        cells.append(cell)
    cols = min(len(cells), max(1, 1900 // (cells[0].shape[1] + 14)))
    rows = []
    for i in range(0, len(cells), cols):
        row = cells[i:i + cols] + [np.full_like(cells[0], 24)] * (cols - len(cells[i:i + cols]))
        rows.append(cv2.hconcat([cv2.copyMakeBorder(c, 0, 14, 0, 14, cv2.BORDER_CONSTANT, value=(24, 24, 24)) for c in row]))
    cv2.imwrite(A.out, cv2.vconcat(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print("wrote", A.out, "(%d frames)" % len(items))


if __name__ == "__main__":
    main()
