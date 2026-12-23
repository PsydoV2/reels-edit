#!/usr/bin/env python3
"""bake.py <project> [--at SECONDS] [--freeze FRAME] [--hold SECONDS]

Bakes the two footage files a glowing-keywords film is made of, from src/base.mp4, src/_person.mp4 and src/face.json:

    assets/v/plate.mp4     1350x2400 (shown at 1080x1920, so the 1.2x zoom stays sharp): a 9:16 frame cropped around
                           the speaker with the eye line at y 1252, the wall above extended upward. No grade, so the cutout
                           sits on it without a seam. The last frame is held for the end hold.
    assets/v/cut_col.webm  the speaker in colour with alpha, same pixels as the plate (the white flash, and the head that
                           covers the script words)
    assets/img/cut_end.png the cutout on the freeze frame, for the hold
    assets/v/layout.json   every number below, in 1080x1920 px

and writes into index.html: the layout block (camera origin, cutout box, head mask), HEAD, END and HOLD, the plate,
still and music durations, and CUTS without any cut after the freeze frame.

--at T      bake one frame into qa/bake/ instead (check_T.jpg: the frame with the head mask, the word band and the
            phone safe area drawn on it, and the seam check). Look at it before the full bake.
--freeze N  hold on source frame N instead of the last one (the speaker blinks, or the shot changes: see qa/endframes.jpg).
            If the clip has a jump cut in its last 15 frames the frame before it is used.
--hold S    length of the hold (0.7). Both are remembered in bake.json.

bake.json:  face_w   width of the face box in the film, px (204). Bigger = tighter on the speaker.
            eye_y    where the eye line sits (1252). The film is lowered if the frame cannot reach the bottom.
            face_x   the face centre x (540).
            top      "stretch" (the top rows pulled upward: right for a plain or vertical-line
                     wall) or "mirror" (the top of the frame flipped and blurred: for a busy wall).
"""
import argparse, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gt  # noqa: E402

FR, K = gt.FR, 1.25           # K: plate px per film px
PW, PH = 1350, 2400


def ev(x):
    return int(round(x / 2)) * 2


def matte_box(pm, SW, SH):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", pm, "-vf", "fps=6,scale=320:180,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 180, 320)
    on = (F > 128).mean(axis=0) > 0.02
    ys, xs = np.where(on)
    assert len(xs), "the person matte is empty: look at src/_person.mp4"
    k = SW / 320
    return xs.min() * k, ys.min() * k, (xs.max() + 1) * k


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--at", type=float); ap.add_argument("--freeze", type=int); ap.add_argument("--hold", type=float)
    A = ap.parse_args(); P = os.path.abspath(A.project)
    base, pm, fj = P + "/src/base.mp4", P + "/src/_person.mp4", P + "/src/face.json"
    for f in (base, pm, fj):
        assert os.path.exists(f), "missing %s: run prep.py first" % f
    cfg = {"face_w": gt.FACE_W, "eye_y": gt.EYE_Y, "face_x": gt.FACE_X, "top": "stretch", "freeze": None, "hold": 0.7}
    if os.path.exists(P + "/bake.json"):
        cfg.update(json.load(open(P + "/bake.json")))
    SW, SH, N = gt.probe(base)
    face = json.load(open(fj))
    cuts = [c["frame"] for c in json.load(open(P + "/src/cuts.json"))] if os.path.exists(P + "/src/cuts.json") else []

    # ---- framing: source px -> film px ----
    CW = min(SW, ev(face["w"] * gt.W / cfg["face_w"]))
    sx = gt.W / CW
    x0 = int(max(0, min(SW - CW, round(face["cx"] - cfg["face_x"] / sx))))
    ytop = cfg["eye_y"] - face["eye_y"] * sx            # where the top of the source frame lands in the film
    lowered = max(0.0, gt.H - (ytop + SH * sx))         # the frame must reach the bottom of the film
    ytop += lowered
    cy0 = int(max(0, round(-ytop / sx)))
    cy1 = int(min(SH, round((gt.H - ytop) / sx)))
    FHp = min(PH, ev((cy1 - cy0) * sx * K))             # footage height in the plate
    THp = PH - FHp                                      # wall extension above it
    ft, sy = THp / K, (FHp / K) / (cy1 - cy0)
    fx, fy, fw, fh = (face["cx"] - x0) * sx, ft + (face["cy"] - cy0) * sy, face["w"] * sx, face["h"] * sy
    # ---- cutout box: the matte's reach over the whole clip, inside the plate crop ----
    mx0, my0, mx1 = matte_box(pm, SW, SH)
    pad = 0.03 * (mx1 - mx0)
    bx0 = max(x0, int(mx0 - pad) // 2 * 2); bx1 = min(x0 + CW, ev(mx1 + pad))
    by0 = max(cy0, int(my0 - 0.06 * (SH - my0)) // 2 * 2); by1 = cy1 // 2 * 2
    mw, mh = (bx1 - bx0) // 2 * 2, (by1 - by0) // 2 * 2
    ow, oh = ev(mw * sx * K), ev(mh * sy * K)
    cut = [round((bx0 - x0) * sx, 1), round(ft + (by0 - cy0) * sy, 1), round(mw * sx, 1), round(mh * sy, 1)]
    hy = fy - 0.095 * fh
    L = {"cut": cut, "head_in_cut": [round(fx - cut[0]), round(hy - cut[1]), round(0.86 * fw), round(1.155 * fh)], "head": [round(fx), round(hy)],
         "origin": [round(fx), round(fy + 0.6 * fh)], "lockup_top": 540, "face": [round(fx), round(fy), round(fw), round(fh)], "eye_y": round(fy - 0.22 * fh),
         "lowered": round(lowered), "source_crop": [x0, cy0, CW, cy1 - cy0], "cut_source": [bx0, by0, mw, mh], "cut_px": [ow, oh], "scale": round(sx, 5)}

    # ---- hold ----
    if A.hold is not None:
        cfg["hold"] = A.hold
    if A.freeze is not None:
        cfg["freeze"] = A.freeze
    late = [c for c in cuts if c >= N - 15]
    F = cfg["freeze"] if cfg["freeze"] is not None else (late[0] - 1 if late else N - 1)
    F = max(1, min(N - 1, F))
    HOLD = round((F + 1) * FR, 4)
    END = round((F + 1 + round(cfg["hold"] / FR)) * FR, 4)
    L.update({"freeze": F, "HOLD": HOLD, "END": END})

    top = ("[w1]crop=%d:8:0:2,scale=%d:%d:flags=bilinear,gblur=sigma=0.8[top];" % (PW, PW, THp) if cfg["top"] == "stretch"
           else "[w1]crop=%d:%d:0:0,vflip,scale=%d:%d:flags=bilinear,gblur=sigma=26[top];" % (PW, min(FHp, THp), PW, THp))
    e = 1.6 * SW / 3840

    def graph(trim, pad_s):
        tr = (",trim=end_frame=%d" % (F + 1)) if trim else ""
        tp = (",tpad=stop_mode=clone:stop_duration=%.3f" % pad_s) if trim else ""
        g = "[0:v]setpts=PTS-STARTPTS%s,split=2[v0][v1];" % tr
        g += "[v0]null%s,crop=%d:%d:%d:%d,scale=%d:%d:flags=lanczos" % (tp, CW, cy1 - cy0, x0, cy0, PW, FHp)
        g += (",split=2[w0][w1];" + top + "[top][w0]vstack,format=yuv420p[plate];") if THp > 0 else ",format=yuv420p[plate];"
        g += ("[1:v]setpts=PTS-STARTPTS%s,format=gray,scale=%d:%d:flags=bicubic,crop=%d:%d:%d:%d,gblur=sigma=%.2f,lut=y='clip((val-96)*2.4,0,255)'[m];"
              "[v1]crop=%d:%d:%d:%d,format=rgba[c];[c][m]alphamerge,scale=%d:%d:flags=lanczos,format=yuva420p[cut]") % (tr, SW, SH, mw, mh, bx0, by0, e, mw, mh, bx0, by0, ow, oh)
        return g

    if A.at is not None:
        import cv2
        T = P + "/qa/bake"; os.makedirs(T, exist_ok=True); t = "%.2f" % A.at
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-i", base, "-ss", t, "-i", pm, "-filter_complex", graph(False, 0),
                        "-map", "[plate]", "-frames:v", "1", "-update", "1", "%s/plate_%s.png" % (T, t), "-map", "[cut]", "-frames:v", "1", "-update", "1", "-pix_fmt", "rgba", "%s/cut_%s.png" % (T, t)], check=True)
        pl = cv2.resize(cv2.imread("%s/plate_%s.png" % (T, t)), (gt.W, gt.H), interpolation=cv2.INTER_AREA).astype(np.float32)
        cu = cv2.imread("%s/cut_%s.png" % (T, t), cv2.IMREAD_UNCHANGED)
        cw_, ch_ = int(round(cut[2])), int(round(cut[3])); lx, ly = int(round(cut[0])), int(round(cut[1]))
        cu = cv2.resize(cu, (cw_, ch_), interpolation=cv2.INTER_AREA).astype(np.float32)
        ch_ = min(ch_, gt.H - ly); cu = cu[:ch_]
        a = cu[:, :, 3:4] / 255
        under = pl[ly:ly + ch_, lx:lx + cw_]
        solid = cv2.erode((a[:, :, 0] > 0.98).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        seam = float(np.abs(cu[:, :, :3] - under)[solid].mean()) if solid.any() else -1
        out = pl.copy()
        out[ly:ly + ch_, lx:lx + cw_] = under * (1 - a * 0.35) + np.array([255, 160, 40], np.float32) * a * 0.35     # the cutout, tinted blue
        out = out.astype(np.uint8)
        hx, hy_ = L["head"]; rx, ry = L["head_in_cut"][2], L["head_in_cut"][3]
        cv2.ellipse(out, (hx, hy_), (rx, ry), 0, 0, 360, (60, 255, 255), 3)                                            # head mask (yellow)
        cv2.rectangle(out, (100, 270), (980, 1590), (80, 220, 80), 3)                                                  # phone safe area (green)
        cv2.rectangle(out, (150, 540), (930, 850), (255, 255, 255), 2)                                                 # where the lockups sit (white)
        cv2.line(out, (0, int(ft)), (gt.W, int(ft)), (80, 80, 255), 2)                                                 # top of the real footage (red)
        cv2.imwrite("%s/check_%s.jpg" % (T, t), out, [cv2.IMWRITE_JPEG_QUALITY, 88])
        gap = hy_ - ry - 850
        print(json.dumps(L))
        print("seam check: mean difference inside the cutout %.2f (under 3 is right)" % seam)
        print("room between the word band and the hair: %d px%s" % (gap, "" if gap > 60 else "  <- tight: lower eye_y or raise face_w in bake.json"))
        if lowered > 1:
            print("the film sits %d px lower than the example because the source frame ends close under the eye line" % lowered)
        print("look at %s/check_%s.jpg" % (T, t))
        return

    V = P + "/assets/v"; os.makedirs(V, exist_ok=True); os.makedirs(P + "/assets/img", exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", base, "-i", pm, "-filter_complex", graph(True, END - HOLD + 0.2),
                    "-map", "[plate]", "-c:v", "libx264", "-crf", "15", "-preset", "medium", "-g", "15", "-pix_fmt", "yuv420p", "-an", V + "/plate.mp4",
                    "-map", "[cut]", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", "0", "-crf", "18", "-row-mt", "1", "-cpu-used", "4", "-auto-alt-ref", "0", "-an", V + "/cut_col.webm"], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", V + "/cut_col.webm", "-vf", "select=eq(n\\,%d)" % F, "-frames:v", "1", "-update", "1", "-pix_fmt", "rgba", P + "/assets/img/cut_end.png"], check=True)
    json.dump(L, open(V + "/layout.json", "w"), indent=1)
    json.dump(cfg, open(P + "/bake.json", "w"), indent=1)
    gt.set_layout(P, L)
    gt.set_timing(P, END, HOLD)
    kept = gt.set_cuts(P, [c for c in cuts if c < F - 2])
    print("baked %s\nhead centre %s, cutout box %s, camera origin %s" % (V, L["head"], cut, L["origin"]))
    print("holds on frame %d: HOLD %.4f, END %.4f (%d frames); source cuts kept: %s" % (F, HOLD, END, round(END / FR), kept))


if __name__ == "__main__":
    main()
