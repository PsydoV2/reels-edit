#!/usr/bin/env python3
"""new_film.py <project_dir> --clip CUT.mp4 [--from S] [--dur D] [--words words.json] [--voice voice.wav]
                             [--music track.wav | --no-music]

Starts a glowing-keywords project (HyperFrames, 1080x1920, 29.97 fps) from a clip that is ALREADY CUT (retakes and pauses
removed) and filmed wide enough that there is room to crop a 9:16 frame around the speaker (16:9 in 4K is ideal).

    src/base.mp4            the clip, video only, 29.97 fps (never changed again; the plate and the cutout come from it)
    src/cuts.json           jump cuts found inside the clip (first frame of each new shot), also written into index.html
    assets/audio/voice.wav  the clip's sound (or --voice, the cleaned voice track of the same cut)
    assets/audio/music.wav  the music bed trimmed to the film with a fade out (reels-shared's bed-upbeat by default)
    assets/fonts, and the sound effects in assets/audio
    words.json, words.txt   word timings shifted to the clip (if --words is given): every word lands on its frame
    bake.json               framing settings for tools/bake.py
    index.html              the kit plus a starter (one lockup, one tableau) built from the first words

The film is the clip plus a 0.7 s hold on its last good frame, so the final tableau can be read.
Then: tools/prep.py <project>, tools/bake.py <project> --at 1, tools/bake.py <project>, and write the scenes.
"""
import argparse, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import gt  # noqa: E402

FR = gt.FR


def spans(ws):
    return "".join('<span class="w">%s</span>' % w for w in ws)


def clean(w):
    return re.sub(r"[^\w’'-]", "", w)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--clip", required=True)
    ap.add_argument("--from", dest="start", type=float, default=0.0); ap.add_argument("--dur", type=float)
    ap.add_argument("--words"); ap.add_argument("--voice"); ap.add_argument("--music", default=gt.MUSIC)
    ap.add_argument("--no-music", action="store_true"); ap.add_argument("--hold", type=float, default=0.7)
    A = ap.parse_args()
    P = os.path.abspath(A.project)
    if os.path.exists(P + "/index.html"):
        sys.exit("there is already a project at %s (index.html exists); pick another folder" % P)
    for d in ("src", "assets/audio", "assets/v", "assets/img", "assets/fonts", "qa", "renders"):
        os.makedirs(P + "/" + d, exist_ok=True)
    shutil.copytree(SKILL + "/assets/fonts", P + "/assets/fonts", dirs_exist_ok=True)
    for f in os.listdir(SKILL + "/assets/sfx"):
        shutil.copy(SKILL + "/assets/sfx/" + f, P + "/assets/audio/" + f)

    cut = ["-ss", "%.3f" % A.start] + (["-t", "%.3f" % A.dur] if A.dur else [])
    gt.run("ffmpeg", "-v", "error", "-y", *cut, "-i", A.clip, "-an", "-vf", "fps=30000/1001", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", P + "/src/base.mp4")
    gt.run("ffmpeg", "-v", "error", "-y", *cut, "-i", A.voice or A.clip, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", P + "/assets/audio/voice.wav")
    SW, SH, N = gt.probe(P + "/src/base.mp4")
    clip = N * FR
    if clip < 5:
        sys.exit("the clip is %.1f s; the starter needs at least 5 s" % clip)
    if SW / SH < 1.2:
        print("note: the clip is %dx%d. The look wants wall above the head; a clip that is already vertical leaves little room for the words." % (SW, SH))
    HOLD = round(N * FR, 4)
    END = round((N + round(A.hold / FR)) * FR, 4)
    voice = min(gt.dur(P + "/assets/audio/voice.wav"), END - 0.01)

    cuts = gt.find_cuts(P + "/src/base.mp4")
    json.dump([{"frame": f, "t": round(f * FR, 4)} for f in cuts], open(P + "/src/cuts.json", "w"))
    print("jump cuts inside the clip:", ", ".join("frame %d (%.4f s)" % (f, f * FR) for f in cuts) or "none")

    music, msrc = "", None
    if not A.no_music and A.music and os.path.exists(A.music):
        msrc = os.path.abspath(A.music)
        gt.make_music(msrc, P + "/assets/audio/music.wav", END)
        music = '<audio id="mu" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="%.2f" data-track-index="21" data-volume="0.26"></audio>' % (END - 0.005)
    elif not A.no_music:
        print("music not found at %s: add assets/audio/music.wav and its <audio id=\"mu\"> tag yourself" % A.music)

    Wd = []
    if A.words:
        raw = json.load(open(A.words)); raw = raw.get("words", raw) if isinstance(raw, dict) else raw
        g = lambda x, ks: next(x[k] for k in ks if k in x)
        for x in raw:
            s, e = g(x, ("s", "start")) - A.start, g(x, ("e", "end")) - A.start
            if -0.05 <= s < clip:
                Wd.append({"w": str(g(x, ("w", "word", "text"))).strip(), "s": round(max(0, s), 3), "e": round(e, 3)})
        json.dump(Wd, open(P + "/words.json", "w"))
        open(P + "/words.txt", "w").write("\n".join("%6.2f  %6.2f  f%-4d %s" % (w["s"], w["e"], round(w["s"] / FR), w["w"]) for w in Wd) + "\n")
        print("words.txt: %d words (start, end, frame, word)" % len(Wd))
    if len(Wd) < 8 or Wd[7]["s"] > clip - 0.6:
        if A.words:
            print("the starter needs 8 words inside the clip; using placeholder words instead")
        Wd = [{"w": w, "s": 0.1 + 0.32 * i, "e": 0.4 + 0.32 * i} for i, w in enumerate("put your words here one big idea now".split())]
    w, t = [x["w"] for x in Wd], [x["s"] for x in Wd]
    t1out = min(t[7] if t[7] - t[6] > 0.5 else t[6] + 1.2, HOLD - 0.3)
    c1s = max(0, round((t[6] - 0.2) / FR)) * FR
    R = {
        "__KIT_CSS__": open(SKILL + "/engine/kit.css").read().rstrip(), "__LAYOUT_CSS__": gt.layout_css(gt.DEFAULT_LAYOUT),
        "__KIT_JS__": open(SKILL + "/engine/kit.js").read().rstrip(), "__END__": "%.4f" % END, "__HOLD__": "%.4f" % HOLD, "__HOLDD__": "%.4f" % (END - HOLD),
        "__VOICE__": "%.2f" % voice, "__MUSIC__": music, "__CUTS__": json.dumps([round(f * FR, 4) for f in cuts]),
        "__L1_LEAD__": spans(w[0:2]), "__L1_KEY__": clean(w[2]).lower(), "__L1_NOTE__": "%s %s / %s" % (w[0], w[1], w[2]),
        "__L1_TIMES__": "[%.2f, %.2f]" % (t[0], t[1]), "__L1_KT__": "%.2f" % t[2], "__L1_OUT__": "%.2f" % t[3], "__L1_T0__": "%.2f" % t[0],
        "__L1_END__": "%.2f" % (t[4] + 0.3), "__L1_SMEAR__": "%.2f" % (t[4] - 0.05),
        "__T1_LEAD__": spans(w[3:5]), "__T1_KEY__": clean(w[5]).lower(), "__T1_NOTE__": "%s %s / %s" % (w[3], w[4], w[5]),
        "__T1_TIMES__": "[%.2f, %.2f]" % (t[3], t[4]), "__T1_KT__": "%.2f" % t[5], "__T1_T0__": "%.2f" % t[3], "__T1_OUT__": "%.2f" % t1out,
        "__W_SCR__": clean(w[6]).lower(), "__SCR_T__": "%.2f" % t[6], "__C1S__": "%.4f" % c1s, "__C1D__": "%.4f" % (round((t1out + 0.4 - c1s) / FR) * FR),
        "__FX_ZOOM__": "%.3f" % max(0, t[3] - 0.42), "__FX_POP1__": "%.3f" % (t[5] + 0.09), "__FX_POP2__": "%.3f" % (t[5] + 0.18), "__FX_POP3__": "%.3f" % (t[5] + 0.27),
    }
    s = open(SKILL + "/engine/template.html", encoding="utf-8").read()
    for a in sorted(R, key=len, reverse=True):
        s = s.replace(a, R[a])
    left = re.findall(r"__[A-Z0-9_]+__", s)
    assert not left, "template placeholders left: %s" % left
    open(P + "/index.html", "w", encoding="utf-8").write(s)
    name = os.path.basename(P)
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
               "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True},
               "authoringSkill": "hyperframes"}, open(P + "/hyperframes.json", "w"), indent=2)
    json.dump({"id": name, "name": name}, open(P + "/meta.json", "w"))
    json.dump({"name": name, "private": True, "type": "module"}, open(P + "/package.json", "w"), indent=2)
    json.dump({"face_w": gt.FACE_W, "eye_y": gt.EYE_Y, "face_x": gt.FACE_X, "top": "stretch", "freeze": None, "hold": A.hold}, open(P + "/bake.json", "w"), indent=1)
    json.dump({"music": msrc, "source": os.path.abspath(A.clip), "from": A.start, "frames": N}, open(P + "/project.json", "w"), indent=1)
    print("project: %s\nclip %dx%d, %d frames (%.2f s); film %.4f s with a %.1f s hold\nnext: prep.py, bake.py --at 1, bake.py, then the scenes in index.html" % (P, SW, SH, N, clip, END, A.hold))


if __name__ == "__main__":
    main()
