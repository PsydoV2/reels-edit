#!/usr/bin/env python3
"""bake.py <project> [--at SECONDS] [--stills]: the footage files and stills every scene uses, framed from the face.

    assets/v/close.mp4     1080x1920, head and shoulders in the lower 60%, wall above the head for the words
    assets/v/wide.mp4      1080x1920, the speaker sits small and low. If the source has no picture that high, the top rows of
                           the wall are stretched upward (fine on a plain or slatted wall, not on shelves).
    assets/v/cut_col.webm  the real colour cutout of the speaker (alpha), cropped to everywhere they are in the clip
    assets/img/tA..tF.jpg  six duotone tiles cut from the speaker's own frame (orange or black and white) for the cross collage
    assets/img/polaroid.jpg  a square still of the face for the scrapbook board
    assets/v/plates.json   the numbers: crops, scales, where the face lands in each plate and in the cutout

It also writes the `/* BAKE */` block in index.html: the face in the close plate (--c-fx, --c-fy, --c-fw) and the wide
plate (--w-fx, --w-fy), the cutout's shape and where the face is inside it (--cut-ar, --cut-fx, --cut-fy, --cut-ff, so a
scene places the speaker by the face: --fx, --fy, --fw), and where the cutout sits when it must register over a plate
(--cc-* close, --cw-* wide).

--at T bakes one frame instead, into qa/bake/sheet_T.jpg: the close plate, the wide plate and the cutout alone on
magenta. Look at it before the full bake: is the speaker centred, is the stretched wall clean, is the cutout whole (no chair
headrest, mic whole or wholly gone)?
--stills makes only the tiles and the polaroid again (fast) and the sheet qa/bake/stills.jpg, after a change to
"tiles" or "polaroid" in bake.json.

bake.json (written by new_collage.py, edit it and bake again):
    mode            "subject": the subject lift (keeps the mic and anything held), limited to the person matte above
                    limit_above_y and inside no keep box.  "person": the person matte only (no mic, no chair).
    limit_above_y   y in 2560x1440 px, set by prep.py to just under the chin.
    keep_boxes      [[x, y, w, h], ...] in 2560x1440 px where the subject lift is kept above that line (a mic by the jaw).
    close           {"face_w": 463, "face_y": 1224}  the face width and face-centre y in the 1080x1920 close frame
    wide            {"face_w": 211, "face_y": 1322}  the same for the wide frame
    grade           the ffmpeg filter put on both plates (a light contrast and saturation lift)
    tiles           {"tA": {"at": 0.17, "box": [x, y, w, h], "tone": "orange" | "bw"}, ...}: `at` is a fraction of the
                    clip, `box` is in 2560x1440 px. Pick pieces of the speaker's own frame that are not the face: the desk, a
                    hand, the mic, the monitor edge (nothing readable), the wall.
    polaroid        {"at": 0.53, "k": 1.84}: a square 1.84 face-widths wide, centred on the face
The layouts in docs/style.md assume the two framings; change them only if the footage cannot give them.
If src/_keep.mp4 exists (chairkill.py) it is multiplied into the matte.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

DEFAULTS = {"mode": "subject", "limit_above_y": None, "keep_boxes": [], "close": {"face_w": 463, "face_y": 1224}, "wide": {"face_w": 211, "face_y": 1322},
            "grade": "eq=contrast=1.04:saturation=1.06",
            "tiles": {"tA": {"at": 0.17, "box": [1367, 507, 400, 533], "tone": "orange"}, "tB": {"at": 0.17, "box": [467, 1160, 392, 280], "tone": "bw"},
                      "tC": {"at": 0.17, "box": [920, 800, 405, 320], "tone": "bw"}, "tD": {"at": 0.5, "box": [267, 220, 533, 440], "tone": "orange"},
                      "tE": {"at": 0.17, "box": [0, 1133, 372, 307], "tone": "orange"}, "tF": {"at": 0.67, "box": [467, 533, 453, 400], "tone": "bw"}},
            "polaroid": {"at": 0.53, "k": 1.84}}
K = 1.0                                             # wide plate oversampling (no scene pushes in past 1.06)
WW, WH = int(1080 * K), int(1920 * K)
TONE = {"orange": "format=gray,curves=all='0/0 0.15/0.34 0.45/0.72 1/1',format=gbrp,curves=r='0/0.06 0.45/0.92 1/1':g='0/0.02 0.45/0.36 1/0.80':b='0/0 0.45/0.05 1/0.42'",
        "bw": "format=gray,curves=all='0/0.02 0.18/0.30 0.5/0.66 1/0.96',format=gbrp"}


def even(v):
    return int(round(v / 2)) * 2


def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])


def matte_graph(cfg, has_keep):
    g = "[1:v]setpts=PTS-STARTPTS,format=gray,scale=2560:1440:flags=bicubic[fgm];"
    if cfg["mode"] == "person":
        g += "[2:v]setpts=PTS-STARTPTS,format=gray,scale=2560:1440:flags=bicubic[mm0];[fgm]nullsink;"
    else:
        boxes = "".join(",drawbox=x=%d:y=%d:w=%d:h=%d:color=white:t=fill" % tuple(b) for b in cfg["keep_boxes"])
        y = cfg["limit_above_y"]
        if y is not None:
            boxes += ",drawbox=x=0:y=%d:w=2560:h=%d:color=white:t=fill" % (y, 1440 - y)
        g += ("[2:v]setpts=PTS-STARTPTS,format=gray,scale=2560:1440:flags=bicubic,lut=y='if(gt(val,170),255,0)',gblur=sigma=4,"
              "lut=y='if(gt(val,84),255,0)'%s,gblur=sigma=3[pm];[fgm][pm]blend=all_mode=multiply[mm0];" % boxes)
    if has_keep:
        g += "[3:v]setpts=PTS-STARTPTS,format=gray,scale=2560:1440[kp];[mm0][kp]blend=all_mode=multiply[mm];"
    else:
        g += "[mm0]null[mm];"
    return g


def cut_crop(cfg, ins, has_keep, SW, SH):
    """Where the speaker ever is in the clip (union of the matte), with a margin; the bottom edge is the frame's bottom."""
    g = matte_graph(cfg, has_keep) + "[mm]fps=6,scale=320:180[o]"
    raw = subprocess.run(["ffmpeg", "-v", "error", *ins, "-filter_complex", g, "-map", "[o]", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320)
    on = (F > 128).mean(axis=0) > 0.02
    ys, xs = np.where(on)
    assert len(xs), "the matte is empty: look at src/_fg.mp4 and src/_person.mp4"
    k = SW / 320
    x0, x1, y0 = xs.min() * k, (xs.max() + 1) * k, ys.min() * k
    mx, my = 0.04 * (x1 - x0), 0.06 * (SH - y0)
    x0, x1, y0 = max(0, x0 - mx), min(SW, x1 + mx), max(0, y0 - my)
    x0, y0 = int(x0) // 2 * 2, int(y0) // 2 * 2
    return [x0, y0, even(x1 - x0), (SH - y0) // 2 * 2]


def frame_wide(SW, SH, cx, cy, fw, T):
    """Scale and placement of the source in the 1080x1920 wide frame. Returns a dict in source and display px."""
    s = T["face_w"] / fw
    fy = T["face_y"]
    if 1080 / s > SW:
        s = 1080 / SW                                # source too narrow for that framing: the speaker gets bigger
    if fy - cy * s + SH * s < 1920:
        s = (1920 - fy) / (SH - cy)                  # not enough picture under the speaker: scale up until it reaches the bottom
    y0 = fy - cy * s                                 # display y of the source's top row
    top = even(max(0.0, y0) * K)                     # rows of stretched wall above the picture (in the baked file)
    if top < 12:
        top = 0
    pic_h = WH - top                               # picture rows in the baked file
    sy = 0.0 if top else max(0.0, -y0 / s)           # source row at the top of the picture
    sh = min(SH - sy, pic_h / (K * s))
    sw = 1080 / s
    sx = min(max(0.0, cx - sw / 2), SW - sw)
    return {"s": s, "top": top, "pic_h": pic_h, "crop": [even(sw), even(sh), int(sx) // 2 * 2, int(sy) // 2 * 2],
            "top_disp": top / K, "face": [round((cx - sx) * s, 1), round(top / K + (cy - sy) * s, 1)], "face_w": round(fw * s, 1)}


def frame_close(SW, SH, cx, cy, fw, T):
    s = T["face_w"] / fw
    s = max(s, 1080 / SW, 1920 / SH)
    sw, sh = 1080 / s, 1920 / s
    sx = min(max(0.0, cx - sw / 2), SW - sw)
    sy = min(max(0.0, cy - T["face_y"] / s), SH - sh)
    return {"s": s, "crop": [even(sw), even(sh), int(sx) // 2 * 2, int(sy) // 2 * 2], "face": [round((cx - sx) * s, 1), round((cy - sy) * s, 1)], "face_w": round(fw * s, 1)}


def stills(P, cfg, base, SW, SH, cx, cy, fw):
    """The six duotone tiles and the polaroid, cut from single frames of the clip."""
    I = P + "/assets/img"; os.makedirs(I, exist_ok=True); os.makedirs(P + "/qa/bake", exist_ok=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base], capture_output=True, text=True).stdout)
    q = SW / 2560
    made = []
    for name, t in sorted(cfg["tiles"].items()):
        x, y, w, h = (even(v * q) for v in t["box"])
        w, h = min(w, SW - x), min(h, SH - y)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % (dur * t["at"]), "-i", base, "-frames:v", "1",
                        "-vf", "crop=%d:%d:%d:%d,scale=600:-2:flags=lanczos,%s" % (w, h, x, y, TONE[t.get("tone", "orange")]), "-update", "1", "-q:v", "2", "%s/%s.jpg" % (I, name)], check=True)
        made.append("%s/%s.jpg" % (I, name))
    side = even(min(cfg["polaroid"]["k"] * fw, SW, SH))
    px, py = int(min(max(0, cx - side / 2), SW - side)) // 2 * 2, int(min(max(0, cy - side * 0.63), SH - side)) // 2 * 2
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "%.3f" % (dur * cfg["polaroid"]["at"]), "-i", base, "-frames:v", "1",
                    "-vf", "crop=%d:%d:%d:%d,scale=600:600:flags=lanczos,eq=saturation=0.8:contrast=1.08:brightness=0.04" % (side, side, px, py), "-update", "1", "-q:v", "2", I + "/polaroid.jpg"], check=True)
    made.append(I + "/polaroid.jpg")
    ins = [x for m in made for x in ("-i", m)]
    g = "".join("[%d]scale=-2:360[t%d];" % (i, i) for i in range(len(made))) + "".join("[t%d]" % i for i in range(len(made))) + "hstack=%d" % len(made)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", g, "-frames:v", "1", "-update", "1", "-q:v", "3", P + "/qa/bake/stills.jpg"], check=True)
    print("stills: %d tiles and the polaroid -> %s/qa/bake/stills.jpg (no face in a tile, nothing readable, the face whole in the polaroid)" % (len(made) - 1, P))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--at", type=float); ap.add_argument("--stills", action="store_true")
    A = ap.parse_args(); P = os.path.abspath(A.project)
    cfg = json.loads(json.dumps(DEFAULTS))
    if os.path.exists(P + "/bake.json"):
        for k, v in json.load(open(P + "/bake.json")).items():
            if k in ("wide", "close", "polaroid", "tiles") and isinstance(v, dict):
                cfg[k].update(v)
            elif k in cfg:
                cfg[k] = v
    base, fgm, pm, kp, fj = (P + "/src/" + n for n in ("base.mp4", "_fg.mp4", "_person.mp4", "_keep.mp4", "face.json"))
    for f in (base, fgm, pm, fj):
        assert os.path.exists(f), "missing %s: run prep.py first" % f
    has_keep = os.path.exists(kp)
    SW, SH = probe(base)
    assert abs(SW / SH - 16 / 9) < 0.02, "the source must be 16:9 (it is %dx%d)" % (SW, SH)
    q = SW / 2560
    f = json.load(open(fj)); cx, cy, fw = f["cx"] * q, f["cy"] * q, f["w"] * q
    if A.stills:
        stills(P, cfg, base, SW, SH, cx, cy, fw); return
    paths = [base, fgm, pm] + ([kp] if has_keep else [])
    ins = [x for p in paths for x in ("-i", p)]

    W = frame_wide(SW, SH, cx, cy, fw, cfg["wide"])
    C = frame_close(SW, SH, cx, cy, fw, cfg["close"])
    kx, ky, kw, kh = cut_crop(cfg, ins, has_keep, SW, SH)
    OW = even(min(kw, 1280)); OH = even(OW * kh / kw)
    wsw, wsh, wsx, wsy = W["crop"]; csw, csh, csx, csy = C["crop"]
    sW = 1080 / wsw; sC = 1080 / csw                 # the real scales after rounding
    V = {"cw-l": (kx - wsx) * sW, "cw-t": W["top_disp"] + (ky - wsy) * sW, "cw-w": kw * sW, "cw-h": kh * sW,
         "cc-l": (kx - csx) * sC, "cc-t": (ky - csy) * sC, "cc-w": kw * sC, "cc-h": kh * sC,
         "w-fx": W["face"][0], "w-fy": W["face"][1], "c-fx": C["face"][0], "c-fy": C["face"][1], "c-fw": C["face_w"]}
    cut_face = [round((cx - kx) / kw, 4), round((cy - ky) / kh, 4), round(fw / kw, 4)]      # the face in the cutout box, as fractions of its width / height / width
    css = ":root { " + " ".join("--%s: %.1fpx;" % (k, v) for k, v in V.items()) + " --cut-ar: %.4f; --cut-fx: %.4f; --cut-fy: %.4f; --cut-ff: %.4f; }" % (OW / OH, cut_face[0], cut_face[1], cut_face[2])

    wide = "[b1]crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos,%s" % (wsw, wsh, wsx, wsy, WW, W["pic_h"], cfg["grade"])
    if W["top"]:
        wide += ",split=2[w0][w1];[w1]crop=%d:6:0:2,scale=%d:%d:flags=bilinear,gblur=sigma=0.6[top];[top][w0]vstack,format=yuv420p[wide]" % (WW, WW, W["top"])
    else:
        wide += ",format=yuv420p[wide]"
    FG = matte_graph(cfg, has_keep) + (
        "[mm]scale={SW}:{SH}:flags=bicubic,gblur=sigma={e:.2f},lut=y='clip((val-96)*2.4,0,255)'[m0];"
        "[0:v]setpts=PTS-STARTPTS,split=3[b0][b1][b2];"
        "[b0]crop={csw}:{csh}:{csx}:{csy},scale=1080:1920:flags=lanczos,{gr},format=yuv420p[close];"
        "{wide};"
        "[b2]format=rgba[c0];[c0][m0]alphamerge,crop={kw}:{kh}:{kx}:{ky},scale={OW}:{OH}:flags=lanczos,format=yuva420p[cut]"
    ).format(SW=SW, SH=SH, gr=cfg["grade"], e=1.6 * SW / 3840, csw=csw, csh=csh, csx=csx, csy=csy, wide=wide, kw=kw, kh=kh, kx=kx, ky=ky, OW=OW, OH=OH)

    meta = {"source": [SW, SH], "face_source": [round(cx), round(cy), round(fw)], "wide": W, "close": C, "cut_crop": [kx, ky, kw, kh], "cut_size": [OW, OH], "cut_face": cut_face, "css": V}
    print("wide : face at %s, %d px wide (target y %d, %d wide)%s" % (W["face"], W["face_w"], cfg["wide"]["face_y"], cfg["wide"]["face_w"],
                                                                     ", %d px of stretched wall on top" % W["top_disp"] if W["top"] else ""))
    print("close: face at %s, %d px wide (target y %d, %d wide)" % (C["face"], C["face_w"], cfg["close"]["face_y"], cfg["close"]["face_w"]))
    print("cutout: %dx%d (width / height %.3f); the face centre is %.0f%% across and %.0f%% down it, %.0f%% of its width" % (OW, OH, OW / OH, cut_face[0] * 100, cut_face[1] * 100, cut_face[2] * 100))
    for n, fr_ in (("wide", W), ("close", C)):
        if abs(fr_["face"][1] - cfg[n]["face_y"]) > 30 or abs(fr_["face_w"] - cfg[n]["face_w"]) > 0.12 * cfg[n]["face_w"]:
            print("  note: the %s framing is off its target (the footage cannot give it); move the lockup rows by the difference, see docs/style.md" % n)

    if A.at is not None:
        T = P + "/qa/bake"; os.makedirs(T, exist_ok=True); t = "%.2f" % A.at
        sk = [x for p in paths for x in ("-ss", t, "-i", p)]
        show = FG + (";color=c=0xff00c8:s=%dx%d[mg];[mg][cut]overlay=format=auto,scale=-2:960[c];[close]scale=540:960[a];[wide]scale=540:960[b];[a][b][c]hstack=3[o]" % (OW, OH))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sk, "-filter_complex", show, "-map", "[o]", "-frames:v", "1", "-update", "1", "-q:v", "3", "%s/sheet_%s.jpg" % (T, t)], check=True)
        print("look at %s/sheet_%s.jpg (close, wide, and the cutout alone on magenta: clean edge, no chair, mic whole or gone)" % (T, t))
        return

    Vd = P + "/assets/v"; os.makedirs(Vd, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", FG,
                    "-map", "[close]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "15", "-an", Vd + "/close.mp4",
                    "-map", "[wide]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "15", "-an", Vd + "/wide.mp4",
                    "-map", "[cut]", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-row-mt", "1", "-cpu-used", "4", "-auto-alt-ref", "0", "-an", Vd + "/cut_col.webm"], check=True)
    json.dump(meta, open(Vd + "/plates.json", "w"), indent=1)
    stills(P, cfg, base, SW, SH, cx, cy, fw)
    idx = P + "/index.html"
    if os.path.exists(idx):
        s = open(idx, encoding="utf-8").read()
        s2, n = re.subn(r"(/\* BAKE:[^\n]*\*/\n)[^\n]*\n(/\* /BAKE \*/)", lambda m: m.group(1) + css + "\n" + m.group(2), s, count=1)
        if n:
            open(idx, "w", encoding="utf-8").write(s2); print("index.html: BAKE block written")
        else:
            print("index.html has no /* BAKE */ block; paste this into its <style>:\n" + css)
    print("baked", Vd)


if __name__ == "__main__":
    main()
