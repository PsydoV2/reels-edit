"""QA sheets from final/final.mp4: the whole film, a close strip over every change, full-size hold frames -> qa/
sheets.py <project name or folder>"""
import json, os, pathlib, sys, cv2, numpy as np
R = pathlib.Path(sys.argv[1]); R = R if (R / "index.html").exists() else pathlib.Path(os.environ.get("REELS_HOME", os.path.expanduser("~/reels"))) / sys.argv[1]
V = R / "final" / "final.mp4"; Q = R / "qa"; Q.mkdir(exist_ok=True)
T = json.loads((R / "times.json").read_text()); w = {t["key"]: t["s"] for t in T if t["key"]}; END = T[-1]["e"] + 1.16
cap = cv2.VideoCapture(str(V)); N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); FPS = cap.get(cv2.CAP_PROP_FPS)
def grab(n):
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, min(N - 1, n))); ok, f = cap.read(); return f
def sheet(frames, cols, w, out, labels):
    ims = []
    for n, lab in zip(frames, labels):
        f = grab(n); f = cv2.resize(f, (w, round(w * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
        cv2.putText(f, lab, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(f, lab, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA); ims.append(f)
    while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(str(Q / out), np.vstack([np.hstack(ims[i:i + cols]) for i in range(0, len(ims), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
fr = [round(i * (N - 1) / 39) for i in range(40)]; sheet(fr, 10, 216, "sheet_full.jpg", [f"{n / FPS:.2f}" for n in fr])
for name, c in (("1to2", w["you2"] - 0.28), ("2to3", w["every"] - 0.42), ("slide", w["they"] - 0.14), ("3to4", w["so"] - 0.26), ("4to5", w["turn"] - 0.22), ("5to6", w["because"] - 0.2), ("end", END - 0.3)):
    a = round((c - 0.42) * FPS); fr = list(range(a, a + 26)); sheet(fr, 13, 200, f"strip_{name}.jpg", [f"{n / FPS:.2f}" for n in fr])
for name, t in (("first", 0.0), ("1", w["orders"] + 0.33), ("2", w["got"] + 0.24), ("3a", w["wait"] + 0.27), ("3b", w["new_"] + 0.23), ("4", w["back"] + 0.21), ("5a", w["ringB"] + 0.19), ("5b", w["sale"] + 0.31), ("6", w["wins"] + 0.82)):
    cv2.imwrite(str(Q / f"hold_{name}.jpg"), grab(round(t * FPS)), [cv2.IMWRITE_JPEG_QUALITY, 92])
print(N, "frames at", FPS)
