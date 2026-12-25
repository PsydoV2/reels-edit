"""show.py <list of pictures>: prints one small contact sheet as base64 (SMOKE_SHOW=1)"""
import base64, os, sys
import cv2, numpy as np

rows = []; row = []
for p in open(sys.argv[1], encoding="utf-8").read().split("\n"):
    im = cv2.imdecode(np.fromfile(p, np.uint8), 1) if p and os.path.getsize(p) else None
    if im is None: continue
    s = min(420 / im.shape[1], 330 / im.shape[0]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); c = np.zeros((350, 420, 3), np.uint8); c[:im.shape[0], :im.shape[1]] = im
    cv2.putText(c, "/".join(p.replace("\\", "/").split("/")[-3:])[-52:], (4, 345), 0, .42, (255, 255, 255), 1); row.append(c)
    if len(row) == 5: rows.append(np.hstack(row)); row = []
if row: rows.append(np.hstack(row + [np.zeros((350, 420, 3), np.uint8)] * (5 - len(row))))
if rows:
    b = base64.b64encode(cv2.imencode(".jpg", np.vstack(rows), [1, 62])[1]).decode(); print("\n".join("SHOW " + b[i:i + 4000] for i in range(0, len(b), 4000)))
