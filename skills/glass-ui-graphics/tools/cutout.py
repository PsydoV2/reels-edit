#!/usr/bin/env python3
"""cutout.py <project> [--at SECONDS]: the speaker in colour with a clean alpha edge, framed the way the studio scenes need.

    assets/v/cut.webm   1370x1318 VP9 with alpha, 29.97 fps, the whole clip (the kit's .cutw box is this size)
    assets/v/cut.json   where it was cropped from, and where the face sits inside it

The crop is anchored on the face (src/face.json from prep.py) so that every clip lands the same way in the kit's
.cutw box (left -104, top 805): head centred, top of the hair near y 910, shoulders running off both sides and the
bottom of the frame. Other framings: crop or zoom below.

--at T bakes one frame over the navy studio at reel size into qa/cutout/sheet_T.jpg: look at it before the full
bake, at two or three moments including one with the hands up.

cutout.json (written by new_reel.py and prep.py; edit it and run again):
    mode            "subject": the subject lift (keeps the mic and what the speaker holds), limited to the person matte above
                    limit_above_y and inside no keep box.  "person": the person matte only (no mic, no chair).
    limit_above_y   y in 2560x1440 px, set by prep.py to just under the chin. Above it only the person matte counts.
    keep_boxes      [[x, y, w, h], ...] in 2560x1440 px where the subject lift is kept above that line (a mic by the jaw).
    crop            null = from the face; or [x, y, w, h] in source px (aspect 1370:1318), may run past the frame.
    zoom            1.0 = the default size; 0.9 makes the speaker smaller in frame, 1.1 larger.
    subject         the ffmpeg grade for the speaker.
If src/_keep.mp4 exists (chairkill.py) it is multiplied into the matte.
"""
import argparse, json, os, subprocess

OW, OH = 1370, 1318
# where the face sits in the cutout: centre (fraction of the crop) and width (fraction of crop width)
FX, FY, FW = 0.439, 0.306, 0.230
DEFAULTS = {"mode": "subject", "limit_above_y": None, "keep_boxes": [], "crop": None, "zoom": 1.0, "subject": "eq=saturation=0.96:contrast=1.05"}
NAVY = "0x0c2c5f"


def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])


def matte_graph(cfg, has_keep):
    # Every input is put on the same clock by frame number (settb + setpts=N*1001). The Vision mattes are written
    # with timestamps rounded to 1/600 s, the clip's are exact 1001/30000 s, so by timestamps a matte frame is
    # sometimes a hair later than its clip frame and ffmpeg pairs the clip frame with the matte before it: the
    # matte ran one frame late in every other block of 25 frames. It showed as a flash of the room at a jump cut.
    g = "[1:v]settb=1/30000,setpts=N*1001,format=gray,scale=2560:1440:flags=bicubic[fgm];"
    if cfg["mode"] == "person":
        g += "[2:v]settb=1/30000,setpts=N*1001,format=gray,scale=2560:1440:flags=bicubic[mm0];[fgm]nullsink;"
    else:
        boxes = "".join(",drawbox=x=%d:y=%d:w=%d:h=%d:color=white:t=fill" % tuple(b) for b in cfg["keep_boxes"])
        y = cfg["limit_above_y"]
        if y is not None:
            boxes += ",drawbox=x=0:y=%d:w=2560:h=%d:color=white:t=fill" % (y, 1440 - y)
        g += ("[2:v]settb=1/30000,setpts=N*1001,format=gray,scale=2560:1440:flags=bicubic,lut=y='if(gt(val,170),255,0)',gblur=sigma=4,"
              "lut=y='if(gt(val,84),255,0)'%s,gblur=sigma=3[pm];[fgm][pm]blend=all_mode=multiply[mm0];" % boxes)
    if has_keep:
        g += "[3:v]settb=1/30000,setpts=N*1001,format=gray,scale=2560:1440[kp];[mm0][kp]blend=all_mode=multiply[mm];"
    else:
        g += "[mm0]null[mm];"
    return g


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--at", type=float)
    A = ap.parse_args(); P = os.path.abspath(A.project)
    cfg = dict(DEFAULTS)
    if os.path.exists(P + "/cutout.json"):
        cfg.update({k: v for k, v in json.load(open(P + "/cutout.json")).items() if k in DEFAULTS})
    base, fgm, pm, kp = (P + "/src/" + n for n in ("base.mp4", "_fg.mp4", "_person.mp4", "_keep.mp4"))
    for f in (base, fgm, pm):
        assert os.path.exists(f), "missing %s: run prep.py first" % f
    has_keep = os.path.exists(kp)
    SW, SH = probe(base)
    assert abs(SW / SH - 16 / 9) < 0.02, "the source is %dx%d; the mattes and face position assume a 16:9 clip" % (SW, SH)
    q = SW / 2560
    crop = cfg["crop"]
    fj = P + "/src/face.json"
    face = json.load(open(fj)) if os.path.exists(fj) else None
    if not crop:
        assert face, "no src/face.json: run prep.py, or set crop in cutout.json"
        cw = face["w"] * q / FW / cfg["zoom"]; ch = cw * OH / OW
        crop = [round(face["cx"] * q - FX * cw), round(face["cy"] * q - FY * ch), int(round(cw)) // 2 * 2, int(round(ch)) // 2 * 2]
    cx, cy, cw, ch = crop
    ML, MT, MR, MB = max(0, -cx), max(0, -cy), max(0, cx + cw - SW), max(0, cy + ch - SH)
    k = SW / 3840
    FG = matte_graph(cfg, has_keep) + (
        "[mm]scale={SW}:{SH}:flags=bicubic,gblur=sigma={e:.2f},lut=y='clip((val-96)*2.4,0,255)'[m0];"
        "[0:v]settb=1/30000,setpts=N*1001,format=gbrp,{subj},format=rgba[c0a];"
        "[c0a][m0]alphamerge,pad={pw}:{ph}:{ML}:{MT}:color=black@0,crop={cw}:{ch}:{px}:{py},scale={OW}:{OH}:flags=lanczos,format=yuva420p[cut]"
    ).format(SW=SW, SH=SH, e=1.6 * k, subj=cfg["subject"], pw=SW + ML + MR, ph=SH + MT + MB, ML=ML, MT=MT, cw=cw, ch=ch, px=cx + ML, py=cy + MT, OW=OW, OH=OH)
    meta = {"source": [SW, SH], "crop": crop, "size": [OW, OH], "mode": cfg["mode"], "box": {"left": -104, "top": 805}}
    if face:
        fxp, fyp, fwp = (face["cx"] * q - cx) / cw, (face["cy"] * q - cy) / ch, face["w"] * q / cw
        meta["face_in_cut"] = [round(fxp, 3), round(fyp, 3)]
        meta["face_on_screen"] = {"cx": round(-104 + fxp * OW), "cy": round(805 + fyp * OH), "hair_top_y": round(805 + fyp * OH - 0.95 * fwp * OW)}
    paths = [base, fgm, pm] + ([kp] if has_keep else [])
    if A.at is not None:
        T = P + "/qa/cutout"; os.makedirs(T, exist_ok=True); t = "%.2f" % A.at
        sk = [x for p in paths for x in ("-ss", t, "-i", p)]
        g = FG + ";color=c=%s:s=1080x1920[bg];[bg][cut]overlay=x=-104:y=805:format=auto,drawbox=x=100:y=270:w=880:h=1320:color=lime@0.5:t=2,scale=540:960[o]" % NAVY
        subprocess.run(["ffmpeg", "-v", "error", "-y", *sk, "-filter_complex", g, "-map", "[o]", "-frames:v", "1", "-update", "1", "-q:v", "3", "%s/sheet_%s.jpg" % (T, t)], check=True)
        print("crop", crop, "| face on screen", meta.get("face_on_screen"), "| look at %s/sheet_%s.jpg (green = phone safe box)" % (T, t))
        return
    V = P + "/assets/v"; os.makedirs(V, exist_ok=True)
    ins = [x for p in paths for x in ("-i", p)]
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", FG, "-map", "[cut]", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
                    "-b:v", "0", "-crf", "18", "-row-mt", "1", "-cpu-used", "4", "-auto-alt-ref", "0", "-an", V + "/cut.webm"], check=True)
    json.dump(meta, open(V + "/cut.json", "w"), indent=1)
    print("baked", V + "/cut.webm", json.dumps(meta))


if __name__ == "__main__":
    main()
