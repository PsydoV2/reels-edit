#!/usr/bin/env python3
"""new_preview.py <project> --clip CUT.mp4 [--from S] [--dur D] [--words words.json] [--voice voice.wav]
                              [--music track.wav | --no-music] [--hold S] [--crop-x 0.5]

Starts a big-word-app-cards project from a 16:9 clip that is ALREADY CUT (retakes and pauses removed).

It runs glass-ui-graphics' new_reel.py for the shared parts (src/base.mp4, voice, music bed, sound effects, fonts, film
burns, words.json/words.txt), then adds what this style needs instead of a cutout:

    assets/v/full.mp4   the real footage, 9:16 (1080x1920), the whole clip; every shot of the speaker plays this file
    assets/v/wide.mp4   the same clip 16:9 at 1280x720, for the player scene
    assets/v/grain.mp4  moving grain for the overlay, as long as the film
    assets/logos/       real logos (Claude, YouTube, Instagram, TikTok, X, LinkedIn, Facebook, Spotify, Apple Podcasts)
    index.html          the example film (17 s), to rewrite scene by scene for this clip (see SKILL.md)

--crop-x places the 9:16 window across the 16:9 frame: 0 = left edge, 0.5 = centre, 1 = right edge. Put the face
in the middle third (look at qa/crop.jpg, which this writes). All files keep the clip's timing, so a <video> of
full.mp4 at data-start T uses data-media-start T.
"""
import argparse, os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
GLASS = os.path.join(os.path.dirname(SKILL), "glass-ui-graphics", "tools", "new_reel.py")      # its sibling skill


def run(*a):
    subprocess.run(list(a), check=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project"); ap.add_argument("--clip", required=True)
    ap.add_argument("--from", dest="start"); ap.add_argument("--dur"); ap.add_argument("--words"); ap.add_argument("--voice")
    ap.add_argument("--music"); ap.add_argument("--no-music", action="store_true"); ap.add_argument("--hold")
    ap.add_argument("--crop-x", type=float, default=0.5)
    A = ap.parse_args()
    P = os.path.abspath(A.project)
    if not os.path.exists(GLASS):
        sys.exit("this skill needs glass-ui-graphics beside it (missing %s)" % GLASS)
    args = [sys.executable, GLASS, P, "--clip", A.clip]
    for k in ("start", "dur", "words", "voice", "music", "hold"):
        v = getattr(A, k)
        if v is not None:
            args += ["--from" if k == "start" else "--" + k, str(v)]
    if A.no_music:
        args.append("--no-music")
    run(*args)
    for f in ("cutout.json",):                      # glass-ui-graphics leftovers this style does not use
        if os.path.exists(P + "/" + f):
            os.remove(P + "/" + f)
    base = P + "/src/base.mp4"
    x = max(0.0, min(1.0, A.crop_x))
    crop = "crop=ih*9/16:ih:(iw-ih*9/16)*%.4f:0" % x
    run("ffmpeg", "-v", "error", "-y", "-i", base, "-vf", crop + ",scale=1080:1920:flags=lanczos,format=yuv420p",
        "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-g", "10", "-an", "-r", "30000/1001", P + "/assets/v/full.mp4")
    run("ffmpeg", "-v", "error", "-y", "-i", base, "-vf", "scale=1280:720:flags=lanczos,format=yuv420p",
        "-c:v", "libx264", "-crf", "16", "-g", "10", "-an", "-r", "30000/1001", P + "/assets/v/wide.mp4")
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", base],
                             capture_output=True, text=True).stdout)
    run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=gray:s=540x960:r=30000/1001:d=%.3f" % (d + 0.1),
        "-vf", "noise=alls=36:allf=t+u,format=yuv420p", "-c:v", "libx264", "-crf", "26", "-g", "10", P + "/assets/v/grain.mp4")
    shutil.copytree(SKILL + "/assets/logos", P + "/assets/logos", dirs_exist_ok=True)
    os.makedirs(P + "/qa", exist_ok=True)
    run("ffmpeg", "-v", "error", "-y", "-ss", "%.2f" % min(1.0, d / 2), "-i", P + "/assets/v/full.mp4", "-frames:v", "1",
        "-vf", "scale=540:960", P + "/qa/crop.jpg")
    shutil.copy(SKILL + "/examples/pottery-lesson/index.html", P + "/index.html")
    print("film %.3f s\nwrote assets/v/full.mp4, wide.mp4, grain.mp4, assets/logos, qa/crop.jpg\n"
          "index.html is the example film: rewrite its scenes, words and timings for this clip (SKILL.md step 3)" % d)


if __name__ == "__main__":
    main()
