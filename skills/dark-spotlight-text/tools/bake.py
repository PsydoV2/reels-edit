#!/usr/bin/env python3
"""bake.py <project> [--at SECONDS]: the three footage files every scene uses, framed from where the face is.

    assets/v/wide.mp4      1296x2304 (shown at 1080x1920, so the 1.2x click push-in stays sharp). The speaker sits small and
                           low, the whole upper half is free for the type. If the source has no picture that high,
                           the top rows of the wall are stretched upward (it sits under the dark vignette).
    assets/v/close.mp4     1080x1920, a tight crop for the drop-in word scene
    assets/v/cut_col.webm  the real colour cutout of the speaker (alpha), cropped to everywhere they are in the clip
    assets/v/plates.json   the numbers: crops, scales, where the face lands in each plate

It also writes the `/* BAKE */` block in index.html: CSS variables that place the cutout exactly over each plate
(--cw-* wide, --cc-* close) and give the face centre (--w-fx/--w-fy, --c-fx/--c-fy), so no scene carries those numbers.

--at T bakes one frame instead, into qa/bake/sheet_T.jpg: the wide and close plates as the film shows them (dark room,
the cutout on top, brighter) and the cutout alone on magenta. Look at it before the full bake: is the speaker centred, is the stretched wall clean, is the
cutout whole (no chair headrest, mic whole or wholly gone)?

bake.json (written by new_spot.py, edit it and bake again):
    mode            "subject": the subject lift (keeps the mic and what the speaker holds), limited to the person matte above
                    limit_above_y and inside no keep box.  "person": the person matte only (no mic, no chair).
    limit_above_y   y in 2560x1440 px, set by prep.py to just under the chin.
    keep_boxes      [[x, y, w, h], ...] in 2560x1440 px where the subject lift is kept above that line (a mic by the jaw).
    wide            {"face_w": 205, "face_y": 1315}  the face width and face-centre y in the 1080x1920 wide frame
    close           {"face_w": 450, "face_y": 1209}  the same for the close frame
The layouts in docs/style.md assume those two framings; change them only if the footage cannot give them.
If src/_keep.mp4 exists (chairkill.py) it is multiplied into the matte.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np

DEFAULTS = {"mode": "subject", "limit_above_y": None, "keep_boxes": [], "wide": {"face_w": 205, "face_y": 1315}, "close": {"face_w": 450, "face_y": 1209}}
K = 1.2                                             # wide plate oversampling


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
    pic_h = 2304 - top                               # picture rows in the baked file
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--at", type=float)
    A = ap.parse_args(); P = os.path.abspath(A.project)
    cfg = json.loads(json.dumps(DEFAULTS))
    if os.path.exists(P + "/bake.json"):
        for k, v in json.load(open(P + "/bake.json")).items():
            if k in ("wide", "close") and isinstance(v, dict):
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
         "w-fx": W["face"][0], "w-fy": W["face"][1], "c-fx": C["face"][0], "c-fy": C["face"][1]}
    css = ":root { " + " ".join("--%s: %.1fpx;" % (k, v) for k, v in V.items()) + " }"

    wide = "[b1]crop=%d:%d:%d:%d,scale=1296:%d:flags=lanczos" % (wsw, wsh, wsx, wsy, W["pic_h"])
    if W["top"]:
        wide += ",split=2[w0][w1];[w1]crop=1296:7:0:2,scale=1296:%d:flags=bilinear,gblur=sigma=0.7[top];[top][w0]vstack,format=yuv420p[wide]" % W["top"]
    else:
        wide += ",format=yuv420p[wide]"
    FG = matte_graph(cfg, has_keep) + (
        "[mm]scale={SW}:{SH}:flags=bicubic,gblur=sigma={e:.2f},lut=y='clip((val-96)*2.4,0,255)'[m0];"
        "[0:v]setpts=PTS-STARTPTS,split=3[b0][b1][b2];"
        "[b0]crop={csw}:{csh}:{csx}:{csy},scale=1080:1920:flags=lanczos,format=yuv420p[close];"
        "{wide};"
        "[b2]format=rgba[c0];[c0][m0]alphamerge,crop={kw}:{kh}:{kx}:{ky},scale={OW}:{OH}:flags=lanczos,format=yuva420p[cut]"
    ).format(SW=SW, SH=SH, e=1.6 * SW / 3840, csw=csw, csh=csh, csx=csx, csy=csy, wide=wide, kw=kw, kh=kh, kx=kx, ky=ky, OW=OW, OH=OH)

    meta = {"source": [SW, SH], "face_source": [round(cx), round(cy), round(fw)], "wide": W, "close": C, "cut_crop": [kx, ky, kw, kh], "cut_size": [OW, OH], "css": V}
    print("wide : face at %s, %d px wide (target y %d, %d wide)%s" % (W["face"], W["face_w"], cfg["wide"]["face_y"], cfg["wide"]["face_w"],
                                                                     ", %d px of stretched wall on top" % W["top_disp"] if W["top"] else ""))
    print("close: face at %s, %d px wide (target y %d, %d wide)" % (C["face"], C["face_w"], cfg["close"]["face_y"], cfg["close"]["face_w"]))
    for n, fr_ in (("wide", W), ("close", C)):
        if abs(fr_["face"][1] - cfg[n]["face_y"]) > 30 or abs(fr_["face_w"] - cfg[n]["face_w"]) > 0.12 * cfg[n]["face_w"]:
            print("  note: the %s framing is off its target (the footage cannot give it); move the lockup rows by the difference, see docs/style.md" % n)

    if A.at is not None:
        T = P + "/qa/bake"; os.makedirs(T, exist_ok=True); t = "%.2f" % A.at
        sk = [x for p in paths for x in ("-ss", t, "-i", p)]
        show = FG + (";[cut]split=3[k1][k2][k3];color=c=0xff00c8:s=%dx%d[mg];[mg][k3]overlay=format=auto,scale=-2:960[c];" % (OW, OH) +
                     "[wide]scale=1080:1920,eq=brightness=-0.16:saturation=0.8[wd];[k1]scale=%d:%d[k1s];[wd][k1s]overlay=%d:%d:format=auto,scale=540:960[a];"
                     "[close]eq=brightness=-0.16:saturation=0.8[cd];[k2]scale=%d:%d[k2s];[cd][k2s]overlay=%d:%d:format=auto,scale=540:960[b];[a][b][c]hstack=3[o]"
                     % (even(V["cw-w"]), even(V["cw-h"]), round(V["cw-l"]), round(V["cw-t"]), even(V["cc-w"]), even(V["cc-h"]), round(V["cc-l"]), round(V["cc-t"])))
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sk, "-filter_complex", show, "-map", "[o]", "-frames:v", "1", "-update", "1", "-q:v", "3", "%s/sheet_%s.jpg" % (T, t)], check=True)
        print("look at %s/sheet_%s.jpg (wide, close, and the cutout alone on magenta: clean edge, no chair, mic whole or gone)" % (T, t))
        return

    Vd = P + "/assets/v"; os.makedirs(Vd, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", FG,
                    "-map", "[close]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "15", "-an", Vd + "/close.mp4",
                    "-map", "[wide]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "15", "-an", Vd + "/wide.mp4",
                    "-map", "[cut]", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-row-mt", "1", "-cpu-used", "4", "-auto-alt-ref", "0", "-an", Vd + "/cut_col.webm"], check=True)
    json.dump(meta, open(Vd + "/plates.json", "w"), indent=1)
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
