#!/usr/bin/env python3
"""new_chrome.py <project_dir> --clip CUT.mp4 [--from S] [--dur D] [--words words.json] [--voice voice.wav]
                               [--music track.wav | --no-music]

Starts a chrome-serif-text project (HyperFrames, 1080x1920, 29.97 fps) from a 16:9 clip that is ALREADY CUT (retakes
and pauses removed), 10 to 30 s long. It writes:

    src/base.mp4            the clip, video only, 29.97 fps (what the plate, the mattes and the cutout are made from)
    assets/audio/voice.wav  the clip's sound (or --voice, the cleaned voice track of the same cut)
    assets/audio/music.wav  the music bed (reels-shared's bed-warm-pulse by default)
    assets/{fonts,burns,img} and the sound effects in assets/audio
    words.json, words.txt   word timings shifted to the clip (if --words is given), for timing every word
    jumps.txt               the frames where the clip itself jump-cuts (tools/jumps.py)
    bake.json               framing, grade and cutout settings for tools/bake.py
    plan.json               the film: words, chips, card, bars, graph, burns, camera. It starts as the example's plan
                            stretched to this clip's length, with the example's words: rewrite all of it

Then run: prep.py, bake.py --at 1, bake.py, edit plan.json, build.py, mix.py, build.py (SKILL.md).
"""
import argparse, json, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bake  # noqa: E402
import jumps  # noqa: E402

FR = 1001 / 30000
MUSIC = os.path.normpath(SKILL + "/../reels-shared/kit/music/bed-warm-pulse.wav")      # another track: --music
EXAMPLE = SKILL + "/examples/bake-bread/plan.json"
EXAMPLE_FRAMES = 540


def run(*a):
    subprocess.run(list(a), check=True)


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p], capture_output=True, text=True).stdout)


def fit(plan, n, J):
    """The example's plan with every time scaled to a film of n frames; a burn moves onto a jump cut that is close by."""
    k = n / EXAMPLE_FRAMES
    near = {}
    for b in plan["burns"]:
        f = round(b["frame"] * k)
        close = [j for j in J if abs(j - f) <= 20 and j not in near.values()]
        near[b["frame"]] = min(close, key=lambda j: abs(j - f)) if close else f

    def walk(x, key=""):
        if isinstance(x, dict):
            return {a: walk(b, a) for a, b in x.items()}
        if isinstance(x, list):
            return [walk(b, key) for b in x]
        if isinstance(x, (int, float)) and not isinstance(x, bool):
            if key in ("frame", "out_frame", "from_frame", "to_frame"):
                return near.get(x, round(x * k))
            if key in ("in", "out", "from", "to", "confetti") or key.startswith("t_"):
                return round(x * k, 2)
        return x
    return walk(plan)


def dump(p):
    """plan.json with one line per item, so it is easy to edit by hand."""
    out, items = ["{"], list(p.items())
    for i, (k, v) in enumerate(items):
        end = "," if i < len(items) - 1 else ""
        body = "[\n  %s\n ]" % ",\n  ".join(json.dumps(x, ensure_ascii=False) for x in v) if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
        out.append(' "%s": %s%s' % (k, body, end))
    return "\n".join(out) + "\n}\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--clip", required=True)
    ap.add_argument("--from", dest="start", type=float, default=0.0); ap.add_argument("--dur", type=float)
    ap.add_argument("--words"); ap.add_argument("--voice"); ap.add_argument("--music", default=MUSIC)
    ap.add_argument("--no-music", action="store_true")
    A = ap.parse_args()
    P = os.path.abspath(A.project)
    if os.path.exists(P + "/plan.json"):
        sys.exit("there is already a project at %s (plan.json exists); pick another folder" % P)
    for d in ("src", "assets/audio", "assets/v", "qa/snap", "renders"):
        os.makedirs(P + "/" + d, exist_ok=True)
    for d in ("fonts", "burns", "img"):
        shutil.copytree(SKILL + "/assets/" + d, P + "/assets/" + d, dirs_exist_ok=True)
    for f in os.listdir(SKILL + "/assets/sfx"):
        shutil.copy(SKILL + "/assets/sfx/" + f, P + "/assets/audio/" + f)

    cut = ["-ss", "%.3f" % A.start] + (["-t", "%.3f" % A.dur] if A.dur else [])
    run("ffmpeg", "-v", "error", "-y", *cut, "-i", A.clip, "-an", "-vf", "fps=30000/1001", "-c:v", "libx264", "-crf", "10", "-preset", "fast", "-pix_fmt", "yuv420p", P + "/src/base.mp4")
    if subprocess.run(["ffmpeg", "-v", "error", "-y", *cut, "-i", A.voice or A.clip, "-vn", "-ac", "2", "-ar", "48000", "-c:a", "pcm_s16le", P + "/assets/audio/voice.wav"]).returncode:
        sys.exit("no sound in %s: pass --voice with the cut's voice track" % (A.voice or A.clip))
    clip = dur(P + "/src/base.mp4")
    n = int(round(clip / FR)) - 1                    # one frame short of the clip, so the plate never runs out
    if n * FR < 9.9:
        sys.exit("the clip is %.1f s; this look needs at least 10 s" % clip)
    if not A.no_music:
        if os.path.exists(A.music):
            shutil.copy(A.music, P + "/assets/audio/music.wav") if A.music.endswith(".wav") else run("ffmpeg", "-v", "error", "-y", "-i", A.music, P + "/assets/audio/music.wav")
        else:
            print("music not found at %s: the mix will be voice and effects only" % A.music)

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

    plan = {"frames": n}
    plan.update(fit(json.load(open(EXAMPLE)), n, J))
    open(P + "/plan.json", "w").write(dump(plan))
    json.dump(bake.DEFAULTS, open(P + "/bake.json", "w"), indent=1)
    name = os.path.basename(P)
    json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json", "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
               "paths": {"blocks": "compositions", "components": "compositions/components", "assets": "assets"}, "media": {"autoProxy": True},
               "authoringSkill": "hyperframes"}, open(P + "/hyperframes.json", "w"), indent=2)
    json.dump({"id": name, "name": name}, open(P + "/meta.json", "w"))
    json.dump({"name": name, "private": True, "type": "module"}, open(P + "/package.json", "w"), indent=2)
    open(P + "/.gitignore", "w").write("renders/\nqa/\nassets/audio/\nassets/v/\nsrc/\nnode_modules/\n.hyperframes/\n")
    print("project: %s\nclip %.2f s, film %.4f s (%d frames)\nnext: prep.py, bake.py --at 1, bake.py, then rewrite plan.json" % (P, clip, n * FR, n))


if __name__ == "__main__":
    main()
