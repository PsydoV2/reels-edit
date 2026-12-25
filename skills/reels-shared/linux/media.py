"""The small helpers of the video skills on Linux: cut scores, contact sheets, text recognition, voice isolation."""
import csv, json, os, re, shutil, subprocess, sys, tempfile

import cv2, numpy as np

from ff import FF, FR

F = float(FR)


def _grab(src, t, vf="null"):
    r = subprocess.run([FF, "-v", "error", "-ss", f"{max(0, t):.5f}", "-i", src, "-frames:v", "1", "-vf", vf, "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r, np.uint8), cv2.IMREAD_COLOR) if r else None


def cutdiff(a):
    """cutdiff <src> <edl.json>: per cut, the mean luma difference (0-255) between the frames either side, centre region"""
    segs = json.load(open(a[1]))["segments"]
    def luma(f):
        im = _grab(a[0], f * F - .002, "scale=128:72:flags=area")
        if im is None: raise SystemExit(f"no frame {f} in {a[0]}")
        b, g, r = im[5:39, 46:84].astype(np.float64).transpose(2, 0, 1); return .299 * r + .587 * g + .114 * b
    print(",".join(f"{np.abs(luma(p[1] - 1) - luma(q[0])).mean():.2f}" for p, q in zip(segs, segs[1:])))


def _sheet(a, aspect, zones=False):
    out, cols, tw, files = a[0], int(a[1]), int(float(a[2])), a[3:]; th = round(tw * aspect); rows = -(-len(files) // cols); sheet = np.zeros((th * rows, tw * cols, 3), np.uint8); k = tw / 1080
    for i, f in enumerate(files):
        im = cv2.imread(f)
        if im is None: continue
        im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        if zones:                                                  # the phone apps' own buttons, see reels-shared/docs/safe-area.md
            for x, y, w, h in ((0, 0, 1080, 270), (0, 1590, 1080, 330), (890, 1150, 190, 440), (0, 0, 100, 1920), (980, 0, 100, 1920)):
                cv2.rectangle(im, (int(x * k) + 1, int(y * k) + 1), (int((x + w) * k) - 2, int((y + h) * k) - 2), (38, 38, 255), 1)
        t = os.path.splitext(os.path.basename(f))[0]; (w, h), _ = cv2.getTextSize(t, cv2.FONT_HERSHEY_SIMPLEX, .5, 1); cv2.rectangle(im, (4, 4), (10 + w, 12 + h), (0, 0, 0), -1)
        cv2.putText(im, t, (6, 7 + h), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 255), 1, cv2.LINE_AA); r, c = divmod(i, cols); sheet[r * th:(r + 1) * th, c * tw:(c + 1) * tw] = im
    cv2.imwrite(out, sheet, [cv2.IMWRITE_JPEG_QUALITY, 85])


def grid(a): _sheet(a, 9 / 16)
def vgrid(a): _sheet(a, 16 / 9, True)


LANGS = {"en": "eng", "de": "deu", "es": "spa", "fr": "fra", "pt": "por", "it": "ita", "nl": "nld", "pl": "pol", "sv": "swe", "da": "dan", "tr": "tur", "ja": "jpn", "ko": "kor", "zh": "chi_sim", "ru": "rus", "uk": "ukr"}


def ocr(a):
    """ocr <image|video> <out.json> [--at SECONDS] [--find "phrase"]...: text on a picture, with Tesseract. Same JSON as ocr.swift."""
    if len(a) < 2: raise SystemExit(ocr.__doc__)
    if not shutil.which("tesseract"): raise SystemExit("missing tesseract: " + ("winget install UB-Mannheim.TesseractOCR" if sys.platform == "win32" else "sudo apt install tesseract-ocr"))
    src, out, at, finds, i = a[0], a[1], 0., [], 2
    while i < len(a) - 1:
        if a[i] == "--at": at = float(a[i + 1]); i += 1
        elif a[i] == "--find": finds.append(a[i + 1]); i += 1
        i += 1
    im = _grab(src, at) if src.lower().endswith((".mp4", ".mov", ".m4v", ".mkv", ".webm")) else cv2.imread(src)
    if im is None: raise SystemExit(f"can't read {src}")
    H, W = im.shape[:2]; k = 2 if max(H, W) < 2200 else 1; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); g = cv2.resize(g, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC) if k > 1 else g      # small UI type reads better enlarged
    have = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True).stdout.split(); want = LANGS.get(os.environ.get("REELS_LANG", "en").split("-")[0].lower())
    lang = "+".join(dict.fromkeys(q for q in (want, "eng") if q in have)) or "eng"
    r = subprocess.run(["tesseract", "-", "-", "-l", lang, "--psm", "11", "tsv"], input=cv2.imencode(".png", g)[1].tobytes(), capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode()[-300:])
    rows = {}
    for w in csv.DictReader(r.stdout.decode("utf-8").splitlines(), delimiter="\t", quoting=csv.QUOTE_NONE):
        if w["level"] == "5" and w["text"].strip() and float(w["conf"]) >= 30:
            rows.setdefault((w["block_num"], w["par_num"], w["line_num"]), []).append((w["text"], [int(w[q]) / k for q in ("left", "top", "width", "height")], float(w["conf"]) / 100))
    def box(ws): x, y = min(b[0] for _, b, _ in ws), min(b[1] for _, b, _ in ws); return [float(round(v)) for v in (x, y, max(b[0] + b[2] for _, b, _ in ws) - x, max(b[1] + b[3] for _, b, _ in ws) - y)]
    L = sorted(((" ".join(t for t, _, _ in ws), box(ws), min(c for _, _, c in ws), ws) for ws in rows.values()), key=lambda l: (round(l[1][1] / (.008 * H)), l[1][0])); R = [l[1] for l in L]
    # a phrase is looked for along paragraphs: each line goes on in the nearest line just under it that overlaps it
    nxt, taken = {}, set()
    for i, p in enumerate(R):
        c = [j for j, q in enumerate(R) if j != i and q[1] > p[1] + p[3] * .5 and min(p[0] + p[2], q[0] + q[2]) - max(p[0], q[0]) > .3 * min(p[2], q[2]) and q[1] - p[1] - p[3] < 1.6 * max(p[3], q[3])]
        j = min(c, key=lambda j: R[j][1], default=None)
        if j is not None and j not in taken: nxt[i] = j; taken.add(j)
    chains = []
    for i in range(len(L)):
        if i not in taken:
            c = [i]
            while c[-1] in nxt: c.append(nxt[c[-1]])
            chains.append(c)
    found = {}
    for ph in finds:
        pat = re.compile(r"\s+".join(re.escape(q).replace(r"\-", r"-\s*") for q in ph.split()), re.I); hits = []
        for c in chains:
            words = [(i, *w) for i in c for w in L[i][3]]; flat, span = "", []
            for w in words: span.append((len(flat), len(flat) + len(w[1]))); flat += w[1] + " "
            for m in pat.finditer(flat):
                on = {}
                for w, (s, e) in zip(words, span):
                    if s < m.end() and e > m.start(): on.setdefault(w[0], []).append(w[1:])
                if on and len(hits) < 6: hits.append([box(v) for v in on.values()])
        found[ph] = hits
    json.dump({"source": src, "at": at, "size": [W, H], "lines": [{"text": t, "rect": b, "conf": c} for t, b, c, _ in L], "finds": found}, open(out, "w"), indent=2, ensure_ascii=False, sort_keys=True)
    print(f"{len(L)} lines read from {os.path.basename(src)} ({W}x{H})")
    for p, v in sorted(found.items()): print(f'  find "{p}":', ", ".join(f"{len(q)} line(s)" for q in v) or "NOT FOUND")


def isolate(a):
    """isolate <in.wav> <out.wav> [wet% = 100]: only the voice, with DeepFilterNet (48 kHz)"""
    import models
    wet = float(a[2]) / 100 if len(a) > 2 else 1.
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([FF, "-v", "error", "-y", "-i", a[0], "-ar", "48000", "-c:a", "pcm_s16le", f"{d}/in.wav"], check=True)
        r = subprocess.run([models.get("deepfilter"), "-D", "-o", f"{d}/out", f"{d}/in.wav"], capture_output=True, text=True)
        if r.returncode: sys.exit("voice isolation failed: " + (r.stderr or r.stdout)[-400:])
        subprocess.run([FF, "-v", "error", "-y", "-i", f"{d}/out/in.wav", "-i", f"{d}/in.wav", "-filter_complex", f"[0:a]volume={wet}[w];[1:a]volume={1 - wet}[x];[w][x]amix=inputs=2:normalize=0:duration=longest", "-c:a", "pcm_s16le", a[1]], check=True)
    print("done")
