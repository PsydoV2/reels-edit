#!/usr/bin/env python3
"""new_collage.py <project_dir> --clip CUT.mp4 [--from S] [--dur D] [--words words.json] [--voice voice.wav]
                                [--music track.wav | --no-music]

Starts a scrapbook-collage project (HyperFrames, 1080x1920, 29.97 fps) from a 16:9 clip that is ALREADY CUT (retakes
and pauses removed). It writes:

    src/base.mp4            the clip, video only, 29.97 fps (what the plates, the mattes and the cutout are made from)
    assets/audio/voice.wav  the clip's sound (or --voice, the cleaned voice track of the same cut)
    assets/audio/music.wav  the music bed trimmed to the film with a fade in and out (reels-shared's bed-upbeat by default)
    assets/{fonts,burns} and the sound effects in assets/audio
    words.json, words.txt   word timings shifted to the clip (if --words is given), for timing every word
    jumps.txt               the frames where the clip itself jump-cuts (tools/jumps.py): scene cuts belong on them
    bake.json               cutout, framing, tile and polaroid settings for tools/bake.py
    index.html              the kit plus five starter scenes (close, wide, cross collage, scrapbook board, close)
                            with placeholder words, already joined by two swipes and two film burns

The film is exactly as long as the clip. Then run: tools/prep.py <project>, tools/bake.py <project> --at 3,
tools/bake.py <project>, and write the scenes (SKILL.md).
"""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import burn  # noqa: E402
import jumps  # noqa: E402

FR = 1001 / 30000
HF = 9                                              # half a swipe, in frames
MUSIC = os.path.normpath(SKILL + "/../reels-shared/kit/music/bed-upbeat.wav")      # another track: --music
C1F, C2F, C3F = 45, 105, 165                        # starter cuts (frames): 1.5 s, 3.5 s, 5.5 s; the last cut is 2.2 s before the end
SFX_LEN = {"shutter": 0.37, "swish1": 0.67, "swish2": 0.19, "whoosh_soft": 0.90, "whoosh1": 0.90, "tick1": 0.17, "tick2": 0.19, "ding2": 1.20, "pop1": 0.26, "pop2": 0.19, "riser1": 1.00}


def run(*a):
    subprocess.run(list(a), check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def sfx_tags(S):
    """S = [(name, time, volume)]: one <audio> per sound, on tracks 22+ so that no two on a track overlap."""
    free, out = {}, []
    for i, (name, t, vol) in enumerate(sorted(S, key=lambda s: s[1])):
        t = max(0, t); d = SFX_LEN[name]
        k = next(k for k in range(22, 40) if free.get(k, -1) <= t)
        free[k] = t + d + 0.02
        out.append('<audio id="fx%02d" class="clip" src="assets/audio/%s.wav" data-start="%.3f" data-duration="%.2f" data-track-index="%d" data-volume="%.2f"></audio>' % (i, name, t, d, k, vol))
    return "\n".join(out)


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
    for d in ("src", "assets/audio", "assets/v", "assets/img", "qa/snap", "renders"):
        os.makedirs(P + "/" + d, exist_ok=True)
    for d in ("fonts", "burns"):
        shutil.copytree(SKILL + "/assets/" + d, P + "/assets/" + d, dirs_exist_ok=True)
    for f in os.listdir(SKILL + "/assets/sfx"):
        shutil.copy(SKILL + "/assets/sfx/" + f, P + "/assets/audio/" + f)

    cut = ["-ss", "%.3f" % A.start] + (["-t", "%.3f" % A.dur] if A.dur else [])
    run("ffmpeg", "-v", "error", "-y", *cut, "-i", A.clip, "-an", "-vf", "fps=30000/1001", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", P + "/src/base.mp4")
    if subprocess.run(["ffmpeg", "-v", "error", "-y", *cut, "-i", A.voice or A.clip, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", P + "/assets/audio/voice.wav"]).returncode:
        sys.exit("no sound in %s: pass --voice with the cut's voice track" % (A.voice or A.clip))
    clip = dur(P + "/src/base.mp4")
    n = int(round(clip / FR)) - 1                    # one frame short of the clip, so no plate runs out on the last frame
    if n < C3F + 195:
        sys.exit("the clip is %.1f s; the starter needs at least 12 s" % clip)
    C4F = n - 66
    END = round(n * FR, 4)
    voice = min(dur(P + "/assets/audio/voice.wav"), END - 0.01)
    t = lambda f: f * FR + 0.0005
    C1, C2, C3, C4 = t(C1F), t(C2F), t(C3F), t(C4F)
    P5 = C4 + 1.25

    music = ""
    if not A.no_music and A.music and os.path.exists(A.music):
        run("ffmpeg", "-v", "error", "-y", "-i", A.music, "-t", "%.3f" % END, "-af", "afade=t=in:d=0.15,afade=t=out:st=%.3f:d=0.68" % (END - 0.68), "-ac", "2", "-ar", "48000", P + "/assets/audio/music.wav")
        music = '<audio id="mu" class="clip" src="assets/audio/music.wav" data-start="0" data-duration="%.2f" data-track-index="21" data-volume="0.28"></audio>' % (END - 0.005)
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

    # the starter's sound: a shutter on the tracker box, a swish on each swipe and text swipe, a soft whoosh into each burn,
    # ticks on the numbers and the ticks, a pop under each card, a ding on the alert
    S = [("shutter", 0.03, 0.22), ("swish2", C1 - 0.06, 0.30), ("swish1", C1 + 0.9, 0.26), ("whoosh_soft", C2 - 0.37, 0.30),
         ("tick1", C2 + 0.83, 0.42), ("tick2", C2 + 1.0, 0.42), ("tick1", C2 + 1.17, 0.42), ("swish2", C3 - 0.06, 0.30),
         ("pop1", C3 + 0.26, 0.45), ("ding2", C3 + 1.26, 0.30), ("pop2", C3 + 1.75, 0.45), ("tick2", C3 + 3.15, 0.42), ("tick1", C3 + 3.8, 0.42), ("tick2", C3 + 4.2, 0.42),
         ("whoosh_soft", C4 - 0.37, 0.30), ("pop1", C4 + 0.3, 0.45), ("swish2", P5 - 0.03, 0.26)]

    burns = [burn.opener("burn-20", "b0"), burn.cut("burn-33", C2F, 2, 3, "b1"), burn.cut("burn-02", C4F, 4, 5, "b2"), burn.closer("burn-43", n, "b3")]
    S5S = t(C4F)
    rep = {"__KIT_CSS__": open(SKILL + "/engine/kit.css").read().rstrip(), "__KIT_JS__": open(SKILL + "/engine/kit.js").read().rstrip(),
           "__END__": "%.4f" % END, "__VOICE__": "%.2f" % voice, "__MUSIC__": music, "__SFX__": sfx_tags(S),
           "__BURNS__": "\n".join(b[0] for b in burns), "__BURNJS__": "\n".join("  " + b[1] for b in burns),
           "__C1F__": str(C1F), "__C2F__": str(C2F), "__C3F__": str(C3F), "__C4F__": str(C4F),
           # each video's window is its scene's, widened by half a swipe on a side that swipes
           "__S1D__": "%.4f" % ((C1F + HF) * FR), "__S2S__": "%.4f" % t(C1F - HF), "__S2D__": "%.4f" % ((C2F - C1F + HF) * FR),
           "__S3S__": "%.4f" % C2, "__S3D__": "%.4f" % ((C3F - C2F + HF) * FR), "__S4S__": "%.4f" % t(C3F - HF), "__S4D__": "%.4f" % ((C4F - C3F + HF) * FR),
           "__S5S__": "%.4f" % S5S, "__S5D__": "%.4f" % (END - S5S)}
    h = open(SKILL + "/engine/template.html", encoding="utf-8").read()
    for a, b in rep.items():
        h = h.replace(a, b)
    open(P + "/index.html", "w", encoding="utf-8").write(h)
    name = os.path.basename(P)
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
               "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True},
               "authoringSkill": "hyperframes"}, open(P + "/hyperframes.json", "w"), indent=2)
    json.dump({"id": name, "name": name}, open(P + "/meta.json", "w"))
    json.dump({"name": name, "private": True, "type": "module"}, open(P + "/package.json", "w"), indent=2)
    import bake
    json.dump(bake.DEFAULTS, open(P + "/bake.json", "w"), indent=1)
    open(P + "/.gitignore", "w").write("renders/\nqa/\nassets/audio/\nassets/v/\nassets/img/\nsrc/\nnode_modules/\n.hyperframes/\n")
    print("project: %s\nclip %.2f s, film %.4f s (%d frames)\nnext: prep.py, bake.py --at 1, bake.py, then the scenes in index.html" % (P, clip, END, n))


if __name__ == "__main__":
    main()
