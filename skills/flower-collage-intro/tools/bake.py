#!/usr/bin/env python3
"""bake.py <project> [--at SECONDS]: the two footage files every scene uses, from src/base.mp4 and the mattes.

    assets/v/foot.mp4      2560x1440: the room graded to navy monochrome, the speaker in natural colour (footage scenes)
    assets/v/cut_bw.webm   1264x1216 with alpha: the speaker as a black-and-white paper sticker (white outline, orange
                           offset shadow), held on twos for the stop-motion look (collage and dark scenes)
    assets/v/cut.json      where the sticker was cropped from, and where the face sits inside it

--at T bakes one frame instead, into qa/bake/ (foot_T.jpg, cut_T.png, sheet_T.jpg): look at it before the full bake.

bake.json (written by new_intro.py, edit it and bake again):
    mode            "subject": the subject lift (keeps the mic and anything held), limited to the person matte above
                    limit_above_y and inside no keep box.  "person": the person matte only (no mic, no chair).
    limit_above_y   y in 2560x1440 px, set by prep.py to just under the chin. Above it only the person matte counts.
    keep_boxes      [[x, y, w, h], ...] in 2560x1440 px where the subject lift is kept above that line (a mic by the jaw).
    crop            null = found from the matte (bottom edge is the frame's bottom); or [x, y, w, h] in source px.
    accent          the sticker shadow colour, [r, g, b].
    navy / bw       the ffmpeg grade chains for the room and for the sticker.
If src/_keep.mp4 exists (chairkill.py) it is multiplied into the matte.
"""
import argparse, json, os, subprocess, sys
import numpy as np

AR = 1264 / 1216
DEFAULTS = {
    "mode": "subject", "limit_above_y": None, "keep_boxes": [], "crop": None, "accent": [255, 122, 46],
    "navy": "hue=s=0,curves=all='0/0 0.25/0.14 0.6/0.48 1/0.92',lutrgb=r='val*0.31+5':g='val*0.38+8':b='val*0.70+18'",
    "subject": "eq=saturation=0.96:contrast=1.05",
    "bw": "hue=s=0,curves=all='0/0.09 0.12/0.24 0.35/0.50 0.7/0.84 1/1'",
}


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


def find_crop(P, cfg, ins, has_keep, SW, SH):
    """Union of the matte over the clip -> a crop with the sticker's aspect, bottom on the frame's bottom."""
    g = matte_graph(cfg, has_keep) + "[mm]fps=6,scale=320:180[o]"
    raw = subprocess.run(["ffmpeg", "-v", "error", *ins, "-filter_complex", g, "-map", "[o]", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320)
    on = (F > 128).mean(axis=0) > 0.02
    ys, xs = np.where(on)
    assert len(xs), "the matte is empty: look at src/_fg.mp4 and src/_person.mp4"
    k = SW / 320
    x0, x1, y0 = xs.min() * k, (xs.max() + 1) * k, ys.min() * k
    bw, bh = x1 - x0, SH - y0
    x0, x1, y0 = x0 - 0.02 * bw, x1 + 0.02 * bw, y0 - 0.05 * bh
    w, h = x1 - x0, SH - y0
    if w / h < AR:
        c = (x0 + x1) / 2; w = h * AR; x0 = c - w / 2
    else:
        h = w / AR; y0 = SH - h
    return [int(round(x0)), int(round(y0)), int(round(w)) // 2 * 2, int(round(h)) // 2 * 2]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("project"); ap.add_argument("--at", type=float)
    A = ap.parse_args(); P = os.path.abspath(A.project)
    cfg = dict(DEFAULTS)
    if os.path.exists(P + "/bake.json"):
        cfg.update({k: v for k, v in json.load(open(P + "/bake.json")).items() if k in DEFAULTS})
    base, fgm, pm, kp = (P + "/src/" + n for n in ("base.mp4", "_fg.mp4", "_person.mp4", "_keep.mp4"))
    for f in (base, fgm, pm):
        assert os.path.exists(f), "missing %s: run prep.py first" % f
    has_keep = os.path.exists(kp)
    SW, SH = probe(base)
    paths = [base, fgm, pm] + ([kp] if has_keep else [])
    ins = [x for p in paths for x in ("-i", p)]
    crop = cfg["crop"] or find_crop(P, cfg, ins, has_keep, SW, SH)
    cx, cy, cw, ch = crop
    ML, MT, MR = max(0, -cx), max(0, -cy), max(0, cx + cw - SW)
    OW = min(1264, cw) // 2 * 2; OH = int(round(OW / AR)) // 2 * 2
    s = OW / 1264                                   # outline and shadow sizes follow the sticker's size
    k = SW / 3840
    r, gch, b = cfg["accent"]
    FG = matte_graph(cfg, has_keep) + (
        "[mm]scale={SW}:{SH}:flags=bicubic,gblur=sigma={e:.2f},lut=y='clip((val-96)*2.4,0,255)',split=2[m0][m2];"
        "[0:v]setpts=PTS-STARTPTS,format=gbrp,split=3[b0][b1][b2];"
        "[b0]scale=2560:1440:flags=lanczos,{navy}[bg];"
        "[b1]{subj},format=rgba[c0a];[c0a][m0]alphamerge,scale=2560:1440:flags=lanczos[fgs];"
        "[bg][fgs]overlay=format=auto,format=yuv420p[foot];"
        "[b2]{bw},format=rgba[g0a];[g0a][m2]alphamerge,pad={pw}:{ph}:{ML}:{MT}:color=black@0,crop={cw}:{ch}:{px}:{py},"
        "scale={OW}:{OH}:flags=lanczos,format=rgba,split=3[a0][a1][a2];"
        "[a0]alphaextract,gblur=sigma={o1:.2f},lut=y='if(gt(val,36),255,0)',gblur=sigma=1.1,split=2[om0][om1];"
        "[a1]lutrgb=r=255:g=255:b=255,split=2[w0][w1];[w0][om0]alphamerge[wl];"
        "[w1]lutrgb=r={r}:g={g}:b={b}[cy];[om1]pad={sw}:{sh}:{sx}:{sy}:black,crop={OW}:{OH}:0:0[sm];[cy][sm]alphamerge[sh];"
        "[sh][wl]overlay=format=auto[t1];[t1][a2]overlay=format=auto,fps=30000/2002,fps=30000/1001,format=yuva420p[cutbw]"
    ).format(SW=SW, SH=SH, e=1.6 * k, navy=cfg["navy"], subj=cfg["subject"], bw=cfg["bw"], pw=SW + ML + MR, ph=SH + MT, ML=ML, MT=MT,
             cw=cw, ch=ch, px=cx + ML, py=cy + MT, OW=OW, OH=OH, o1=5 * s, r=r, g=gch, b=b,
             sw=OW + int(26 * s), sh=OH + int(18 * s), sx=int(26 * s), sy=int(18 * s))
    meta = {"source": [SW, SH], "crop": crop, "size": [OW, OH], "mode": cfg["mode"]}
    fj = P + "/src/face.json"
    if os.path.exists(fj):
        f = json.load(open(fj)); q = SW / 2560
        meta["face_in_cut"] = [round((f["cx"] * q - cx) / cw, 3), round((f["cy"] * q - cy) / ch, 3)]
        meta["face_width_in_cut"] = round(f["w"] * q / cw, 3)
    if A.at is not None:
        T = P + "/qa/bake"; os.makedirs(T, exist_ok=True); t = "%.2f" % A.at
        sk = [x for p in paths for x in ("-ss", t, "-i", p)]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sk, "-filter_complex", FG, "-map", "[foot]", "-frames:v", "1", "-update", "1", "-q:v", "2", "%s/foot_%s.jpg" % (T, t),
                        "-map", "[cutbw]", "-frames:v", "1", "-update", "1", "%s/cut_%s.png" % (T, t)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "%s/foot_%s.jpg" % (T, t), "-i", "%s/cut_%s.png" % (T, t), "-filter_complex",
                        "[0]scale=1280:720[a];color=c=0xfbe6d2:s=748x720[bg];[1]scale=748:720[c];[bg][c]overlay=format=auto[b];[a][b]hstack",
                        "-frames:v", "1", "-update", "1", "-q:v", "3", "%s/sheet_%s.jpg" % (T, t)], check=True)
        print("crop", crop, "->", OW, "x", OH, "| look at %s/sheet_%s.jpg" % (T, t))
        return
    V = P + "/assets/v"; os.makedirs(V, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", FG,
                    "-map", "[foot]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-pix_fmt", "yuv420p", "-an", V + "/foot.mp4",
                    "-map", "[cutbw]", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-row-mt", "1", "-cpu-used", "4", "-auto-alt-ref", "0", "-an", V + "/cut_bw.webm"], check=True)
    json.dump(meta, open(V + "/cut.json", "w"), indent=1)
    print("baked", V, json.dumps(meta))


if __name__ == "__main__":
    main()
