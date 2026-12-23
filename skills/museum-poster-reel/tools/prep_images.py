"""Clean and size your own cut-out objects: drop stray specks, crop to the object, cap the long side, save WebP.

    prep_images.py <folder with your PNGs> <project>/assets/img

The PNGs need a transparent background and one of these names: magnet, telephone, hourglass, framed-bust, lilies, envelopes
(the name is the slot in the page, whatever is on the picture). Then run bake.py on the same folder."""
import sys, pathlib, cv2, numpy as np
G = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])
CAP = {"magnet": 1300, "telephone": 1300, "hourglass": 1500, "framed-bust": 1500, "lilies": 1300, "envelopes": 1300}
for name, cap in CAP.items():
    if not (G / f"{name}.png").exists(): continue
    im = cv2.imread(str(G / f"{name}.png"), cv2.IMREAD_UNCHANGED); a = im[..., 3]
    n, lab, stats, _ = cv2.connectedComponentsWithStats((a > 24).astype(np.uint8), 8)
    big = stats[1:, cv2.CC_STAT_AREA].max()
    keep = np.zeros_like(a, bool)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= big * 0.004: keep |= lab == i
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    a2 = np.where(keep, a, 0).astype(np.uint8)
    # pull the edge in a hair so no light fringe shows on dark or cream
    a2 = cv2.erode(a2, np.ones((3, 3), np.uint8)); a2 = cv2.GaussianBlur(a2, (0, 0), 0.8)
    ys, xs = np.where(a2 > 10); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    im = im.copy(); im[..., 3] = a2; im = im[y0:y1, x0:x1]
    s = cap / max(im.shape[:2])
    if s < 1: im = cv2.resize(im, (round(im.shape[1] * s), round(im.shape[0] * s)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(OUT / f"{name}.webp"), im, [cv2.IMWRITE_WEBP_QUALITY, 92])
    print(name, im.shape[1], "x", im.shape[0], "dropped specks:", n - 1 - int(sum(stats[i, cv2.CC_STAT_AREA] >= big * 0.004 for i in range(1, n))))
