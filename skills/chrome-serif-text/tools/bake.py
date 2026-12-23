#!/usr/bin/env python3
"""bake.py <project> [--at SECONDS]: the two footage files the film plays, framed from where the face is.

    assets/v/plate.mp4   1080x1920, the graded room and speaker (a crop of the frame, nothing is stretched)
    assets/v/cut.webm    1080x1920 with alpha, the same picture with only the speaker in it; it sits over the words
    assets/v/plate.json  the crop and where the face lands (build.py sets the words' baseline from it)

--at T bakes one frame instead, into qa/bake/sheet_T.jpg: the plate, and the cutout on magenta. Look at it before the
full bake: is the speaker centred, is there wall above the head for the words, is the edge of the hair clean?

bake.json (written by new_chrome.py, edit it and bake again):
    face_w, face_y  329, 985: the face width and face-centre y wanted in the 1080x1920 frame. A 16:9 clip gives a full-height
                    crop at least, so a face that is already bigger than that stays bigger.
    mode            "subject": the subject lift (keeps the mic), limited to the person matte above limit_above_y.
                    "person": the person matte only (no mic, no chair).
    limit_above_y   y in 2560x1440 px, set by prep.py to just under the chin.
    keep_boxes      [[x, y, w, h], ...] in 2560x1440 px where the subject lift is kept above that line (a mic by the jaw).
    grade           the ffmpeg filter put on plate and cutout: warm, with lifted shadows. "null" leaves the footage alone.
"""
import argparse, json, os, subprocess

DEFAULTS = {"face_w": 329, "face_y": 985, "mode": "subject", "limit_above_y": None, "keep_boxes": [],
            "grade": "curves=all='0/0.05 0.25/0.30 0.6/0.69 1/0.97',colorbalance=rs=0.02:bs=-0.03:rm=0.03:bm=-0.05,eq=saturation=0.92"}


def even(v):
    return int(round(v / 2)) * 2


def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", p], capture_output=True, text=True).stdout.strip().split(",")
    return int(o[0]), int(o[1])


def matte(cfg):
    """Filter graph from [1:v] subject matte and [2:v] person matte (paired by frame number) to [mm], 2560x1440 gray."""
    t = "settb=1/30000,setpts=N*1001,format=gray,scale=2560:1440:flags=bicubic"
    if cfg["mode"] == "person":
        return "[1:v]nullsink;[2:v]%s[mm];" % t
    boxes = "".join(",drawbox=x=%d:y=%d:w=%d:h=%d:color=white:t=fill" % tuple(b) for b in cfg["keep_boxes"])
    y = cfg["limit_above_y"]
    if y is not None:
        boxes += ",drawbox=x=0:y=%d:w=2560:h=%d:color=white:t=fill" % (y, 1440 - y)
    return ("[1:v]%s[fgm];[2:v]%s,lut=y='if(gt(val,170),255,0)',gblur=sigma=4,lut=y='if(gt(val,84),255,0)'%s,gblur=sigma=3[pm];"
            "[fgm][pm]blend=all_mode=multiply[mm];" % (t, t, boxes))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--at", type=float)
    A = ap.parse_args(); P = os.path.abspath(A.project)
    cfg = dict(DEFAULTS); cfg.update({k: v for k, v in json.load(open(P + "/bake.json")).items() if k in DEFAULTS})
    base, fgm, pm, fj = (P + "/src/" + n for n in ("base.mp4", "_fg.mp4", "_person.mp4", "face.json"))
    for f in (base, fgm, pm, fj):
        assert os.path.exists(f), "missing %s: run prep.py first" % f
    SW, SH = probe(base)
    assert abs(SW / SH - 16 / 9) < 0.02, "the source must be 16:9 (it is %dx%d)" % (SW, SH)
    q = SW / 2560; f = json.load(open(fj)); cx, cy, fw = f["cx"] * q, f["cy"] * q, f["w"] * q
    s = max(cfg["face_w"] / fw, 1920 / SH)
    sw, sh = 1080 / s, 1920 / s
    sx = min(max(0.0, cx - sw / 2), SW - sw); sy = min(max(0.0, cy - cfg["face_y"] / s), SH - sh)
    crop = "crop=%d:%d:%d:%d,scale=1080:1920:flags=lanczos" % (min(even(sw), SW), min(even(sh), SH), int(sx) // 2 * 2, int(sy) // 2 * 2)
    face = {"face": [round((cx - sx) * s, 1), round((cy - sy) * s, 1)], "face_w": round(fw * s, 1)}
    print("plate: face at %s, %d px wide; room above the hair for the words: about %d px" % (face["face"], face["face_w"], face["face"][1] - 0.96 * face["face_w"]))
    if face["face"][1] - 0.74 * face["face_w"] < 560:
        print("  note: there is little wall above the head. The big words will be small or run into the top of the phone; film with more headroom.")
    g = matte(cfg) + ("[mm]%s,lut=y='clip((val-96)*2.4,0,255)'[m0];[0:v]settb=1/30000,setpts=N*1001,%s,%s,split=2[p0][p1];[p0]format=yuv420p[plate];"
                      "[p1]format=rgba[c0];[c0][m0]alphamerge,format=yuva420p[cut]" % (crop.replace("crop=", "scale=%d:%d:flags=bicubic,crop=" % (SW, SH), 1), crop, cfg["grade"] or "null"))
    if A.at is not None:
        os.makedirs(P + "/qa/bake", exist_ok=True); o = "%s/qa/bake/sheet_%.2f.jpg" % (P, A.at)
        ins = [x for p in (base, fgm, pm) for x in ("-ss", "%.3f" % A.at, "-i", p)]
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", g + ";color=c=0xff00c8:s=1080x1920[mg];[mg][cut]overlay=format=auto,scale=540:960[b];[plate]scale=540:960[a];[a][b]hstack[o]",
                        "-map", "[o]", "-frames:v", "1", "-update", "1", "-q:v", "3", o], check=True)
        print("look at", o); return
    V = P + "/assets/v"; os.makedirs(V, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", *[x for p in (base, fgm, pm) for x in ("-i", p)], "-filter_complex", g,
                    "-map", "[plate]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "15", "-r", "30000/1001", "-an", V + "/plate.mp4",
                    "-map", "[cut]", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "20", "-row-mt", "1", "-cpu-used", "4", "-auto-alt-ref", "0", "-r", "30000/1001", "-an", V + "/cut.webm"], check=True)
    json.dump(face, open(V + "/plate.json", "w"))
    print("baked", V)


if __name__ == "__main__":
    main()
