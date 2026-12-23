#!/usr/bin/env python3
"""new_spot.py <project_dir> --clip CUT.mp4 [--from S] [--dur D] [--words words.json] [--voice voice.wav]
                             [--music track.wav | --no-music]

Starts a dark-spotlight-text project (HyperFrames, 1080x1920, 29.97 fps) from a 16:9 clip that is ALREADY CUT (retakes
and pauses removed). It writes:

    src/base.mp4            the clip, video only, 29.97 fps (what the plates, the mattes and the cutout are made from)
    assets/audio/voice.wav  the clip's sound (or --voice, the cleaned voice track of the same cut)
    assets/audio/music.wav  the music bed trimmed to the film with a fade out (reels-shared's bed-steady by default)
    assets/{fonts,burns} and the sound effects in assets/audio
    words.json, words.txt   word timings shifted to the clip (if --words is given), for timing every word
    jumps.txt               the frames where the clip itself jump-cuts (tools/jumps.py): scene cuts belong on them
    bake.json               cutout and framing settings for tools/bake.py
    index.html              the kit plus three starter scenes (wide, black card, close) that already render

The film is exactly as long as the clip. Then run: tools/prep.py <project>, tools/bake.py <project> --at 1,
tools/bake.py <project>, and write the scenes (SKILL.md).
"""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import burn  # noqa: E402
import jumps  # noqa: E402

FR = 1001 / 30000
MUSIC = os.path.normpath(SKILL + "/../reels-shared/kit/music/bed-steady.wav")      # another track: --music
C1F, C2F = 136, 194                                 # starter cuts (frames): 4.54 s and 6.47 s


def run(*a):
    subprocess.run(list(a), check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def sfx(i, name, t, d, vol, track):
    return '<audio id="fx%02d" class="clip" src="assets/audio/%s.wav" data-start="%.3f" data-duration="%.2f" data-track-index="%d" data-volume="%.2f"></audio>' % (i, name, max(0, t), d, track, vol)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--clip", required=True)
    ap.add_argument("--from", dest="start", type=float, default=0.0); ap.add_argument("--dur", type=float)
    ap.add_argument("--words"); ap.add_argument("--voice"); ap.add_argument("--music", default=MUSIC)
    ap.add_argument("--no-music", action="store_true")
    A = ap.parse_args()
    P = os.path.abspath(A.project)
    if os.path.exists(P + "/index.html"):
        sys.exit("there is already a project at %s (index.html exists); pick another folder" % P)
    for d in ("src", "assets/audio", "assets/v", "qa/snap", "renders"):
        os.makedirs(P + "/" + d, exist_ok=True)
    for d in ("fonts", "burns"):
        shutil.copytree(SKILL + "/assets/" + d, P + "/assets/" + d, dirs_exist_ok=True)
    for f in os.listdir(SKILL + "/assets/sfx"):
        shutil.copy(SKILL + "/assets/sfx/" + f, P + "/assets/audio/" + f)

    cut = ["-ss", "%.3f" % A.start] + (["-t", "%.3f" % A.dur] if A.dur else [])
    run("ffmpeg", "-v", "error", "-y", *cut, "-i", A.clip, "-an", "-vf", "fps=30000/1001", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", P + "/src/base.mp4")
    run("ffmpeg", "-v", "error", "-y", *cut, "-i", A.voice or A.clip, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", P + "/assets/audio/voice.wav")
    clip = dur(P + "/src/base.mp4")
    n = int(round(clip / FR)) - 1                    # one frame short of the clip, so no plate runs out on the last frame
    if n < C2F + 100:
        sys.exit("the clip is %.1f s; the starter needs at least 10 s" % clip)
    END = round(n * FR, 4)
    voice = min(dur(P + "/assets/audio/voice.wav"), END - 0.01)
    C1, C2 = C1F * FR + 0.0005, C2F * FR + 0.0005

    music = ""
    if not A.no_music and A.music and os.path.exists(A.music):
        run("ffmpeg", "-v", "error", "-y", "-i", A.music, "-t", "%.3f" % END, "-af", "afade=t=out:st=%.3f:d=1.6" % (END - 1.6), "-ac", "2", "-ar", "48000", P + "/assets/audio/music.wav")
        music = '<audio id="mu" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="%.2f" data-track-index="21" data-volume="0.26"></audio>' % (END - 0.005)
    elif not A.no_music:
        print("music not found at %s: add assets/audio/music.wav and its <audio> tag yourself" % A.music)

    if A.words:
        raw = json.load(open(A.words)); raw = raw.get("words", raw) if isinstance(raw, dict) else raw
        g = lambda x, ks: next(x[k] for k in ks if k in x)
        W = []
        for x in raw:
            s, e = g(x, ("s", "start")) - A.start, g(x, ("e", "end")) - A.start
            if -0.05 <= s < clip:
                W.append({"w": str(g(x, ("w", "word", "text"))).strip(), "s": round(max(0, s), 3), "e": round(e, 3)})
        json.dump(W, open(P + "/words.json", "w"))
        open(P + "/words.txt", "w").write("\n".join("%6.2f  %6.2f  f%-4d %s" % (w["s"], w["e"], round(w["s"] / FR), w["w"]) for w in W) + "\n")
        print("words.txt: %d words (start, end, frame, word)" % len(W))

    J = jumps.find(P + "/src/base.mp4")
    open(P + "/jumps.txt", "w").write("".join("f%-5d %7.3f s\n" % (f, f * FR) for f in J) or "no jump cuts found in the clip\n")
    print("jumps.txt: the clip jump-cuts on frames", J if J else "(none)")

    # the starter's sound: a soft whoosh under every scene change and the click, ticks on the loader squares, a pop under each big word
    S = [("whoosh_soft", 0.0, 0.90, 0.28, 22), ("tick1", 0.17, 0.17, 0.24, 23), ("tick2", 0.37, 0.19, 0.24, 24), ("swish2", 1.30, 0.19, 0.30, 23),
         ("tick2", 1.95, 0.19, 0.50, 24), ("whoosh_soft", 1.99, 0.90, 0.24, 22), ("swish2", 2.42, 0.19, 0.20, 23), ("pop1", 3.165, 0.26, 0.42, 24),
         ("ding2", 3.18, 1.20, 0.22, 25), ("swish1", C1 - 0.52, 0.67, 0.22, 23), ("whoosh1", C1 - 0.22, 0.90, 0.28, 22),
         ("swish2", C1 + 1.15, 0.19, 0.30, 23), ("pop2", C1 + 1.19, 0.19, 0.40, 24), ("whoosh_soft", C2 - 0.21, 0.90, 0.28, 22),
         ("tick1", C2 + 1.26, 0.17, 0.28, 23), ("tick2", C2 + 1.50, 0.11, 0.28, 24), ("tick1", C2 + 1.62, 0.11, 0.28, 23), ("tick2", C2 + 1.74, 0.19, 0.28, 24),
         ("tick1", C2 + 2.10, 0.17, 0.28, 23), ("pop1", C2 + 2.38, 0.26, 0.42, 24), ("pop2", C2 + 2.98, 0.19, 0.42, 23)]
    sfx_html = "\n".join(sfx(i, *s) for i, s in enumerate(S))

    bh, bj, _ = burn.cut("burn-33", C2F, "b1")
    t = open(SKILL + "/engine/template.html", encoding="utf-8").read()
    for a, b in (("__KIT_CSS__", open(SKILL + "/engine/kit.css").read().rstrip()), ("__KIT_JS__", open(SKILL + "/engine/kit.js").read().rstrip()),
                 ("__END__", "%.4f" % END), ("__VOICE__", "%.2f" % voice), ("__MUSIC__", music), ("__SFX__", sfx_html), ("__BURN__", bh), ("__BURNJS__", bj),
                 ("__C1F__", str(C1F)), ("__C2F__", str(C2F)), ("__C1__", "%.4f" % C1), ("__C2__", "%.4f" % C2), ("__S3DUR__", "%.4f" % (END - C2))):
        t = t.replace(a, b)
    open(P + "/index.html", "w", encoding="utf-8").write(t)
    name = os.path.basename(P)
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
               "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True},
               "authoringSkill": "hyperframes"}, open(P + "/hyperframes.json", "w"), indent=2)
    json.dump({"id": name, "name": name}, open(P + "/meta.json", "w"))
    json.dump({"name": name, "private": True, "type": "module"}, open(P + "/package.json", "w"), indent=2)
    json.dump({"mode": "subject", "limit_above_y": None, "keep_boxes": [], "wide": {"face_w": 205, "face_y": 1315}, "close": {"face_w": 450, "face_y": 1209}}, open(P + "/bake.json", "w"), indent=1)
    open(P + "/.gitignore", "w").write("renders/\nqa/\nassets/audio/\nassets/v/\nsrc/\nnode_modules/\n.hyperframes/\n")
    print("project: %s\nclip %.2f s, film %.4f s (%d frames)\nnext: prep.py, bake.py --at 1, bake.py, then the scenes in index.html" % (P, clip, END, n))


if __name__ == "__main__":
    main()
