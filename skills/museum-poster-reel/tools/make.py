"""Start and time a museum poster reel.

    make.py new <name> [--narration voice.wav] [--music calm|steady|warm-pulse|upbeat|<file>|none]
        copies the template to $REELS_HOME/<name> (default ~/reels/<name>). With a narration it finds the word times and
        sets them. Without one the voice is silent and the template's own times are used, so it always runs.
    make.py build <name> [--music ...]
        after editing times.json (or replacing work/narration.wav): writes the times, the length and the sound into the page
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent; HOME = pathlib.Path(os.environ.get("REELS_HOME", os.path.expanduser("~/reels")))
SHARED = next((p for p in (ROOT.parent / "reels-shared", pathlib.Path.home() / ".claude/skills/reels-shared") if p.exists()), ROOT.parent / "reels-shared")
PEAK = {"whoosh_soft": (.324, .9), "whoosh-1": (.379, .9), "riser-1": (.829, 1.0), "swish-1": (.193, .672), "ding-2": (.038, 1.2), "tick-1": (.011, .176), "tick-2": (.011, .193)}      # loudest moment, length


def run(*c, **k): return subprocess.run([str(x) for x in c], check=True, **k)


def lufs(f):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(f), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"^\s+I:\s+(-?[\d.]+)", e, re.M); return float(m[-1]) if m else -70.0


def time_words(d):
    """fill times.json from the narration. Works by itself when the narration has the same number of words as the template's script."""
    raw = d / "work" / "heard.json"; run(sys.executable, SHARED / "tools" / "transcribe.py", d / "work" / "narration.wav", "-o", raw)
    heard = json.loads(raw.read_text()); T = json.loads((d / "times.json").read_text())
    print("  ".join(f'{h["w"]}@{h["s"]:.2f}' for h in heard))
    if len(heard) != len(T):
        print(f"\nThe narration has {len(heard)} words, the template's script has {len(T)}. The times above are yours: set each \"s\" in {d / 'times.json'} by hand\n(one row per word, \"key\" is the name the page uses), change the words in index.html, then run: make.py build {d.name}"); return
    for t, h in zip(T, heard): t.update(w=h["w"].strip(), s=round(h["s"], 3), e=round(h["e"], 3))
    save(d, T); print("word times set. The page still shows the template's words: change them in index.html, scene by scene")


def save(d, T): (d / "times.json").write_text("[\n" + ",\n".join(" " + json.dumps(t) for t in T) + "\n]\n")


def build(d, music):
    T = json.loads((d / "times.json").read_text()); V = {t["key"]: t["s"] for t in T if t["key"]}; end = round(T[-1]["e"] + 1.16, 2); au = d / "assets" / "audio"; au.mkdir(parents=True, exist_ok=True)
    nar = d / "work" / "narration.wav"
    run("ffmpeg", "-v", "error", "-y", *(["-i", nar] if nar.exists() else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]), "-af", "apad", "-t", end, "-ar", 48000, "-ac", 2, au / "voice.wav")
    tags = [("vo", "voice", 0, end - .01, 20, 1)]; (au / "music.wav").unlink(missing_ok=True)
    if music != "none":
        src = pathlib.Path(music) if pathlib.Path(music).is_file() else SHARED / "kit" / "music" / f"bed-{music}.wav"
        gain = (lufs(au / "voice.wav") if nar.exists() else -15) - 12 - lufs(src)
        run("ffmpeg", "-v", "error", "-y", "-stream_loop", -1, "-i", src, "-t", end, "-af", f"volume={gain:.2f}dB,afade=t=in:d=0.3,afade=t=out:st={end - 1.4:.2f}:d=1.4", "-ar", 48000, "-ac", 2, au / "music.wav")
        tags.append(("mu", "music", 0, end - .01, 21, 1))
    c = {"T12": V["you2"] - .28, "T23": V["every"] - .42, "PAN": V["they"] - .08, "T34": V["so"] - .26, "T45": V["turn"] - .22, "T56": V["because"] - .18}      # the scene changes, the same sums as in index.html
    for n, (s, at, v) in enumerate([("whoosh_soft", c["T12"], .24), ("whoosh_soft", c["T34"], .26), ("whoosh-1", c["T45"], .2), ("riser-1", c["T23"], .15), ("riser-1", c["T56"], .15), ("swish-1", c["PAN"], .16),
                                     ("ding-2", V["ret"], .09), ("tick-1", V["more"], .1), ("tick-1", V["orders"], .1), ("tick-2", V["ring"], .1), ("tick-2", V["back"], .1)]):
        shutil.copy(SHARED / "kit" / "sfx" / f"{s}.wav", au / f"{s}.wav"); p, L = PEAK[s]; st = max(0, at - p); tags.append((f"fx{n:02d}", s, st, min(L - .005, end - st - .01), 30 + n, v))
    h = (d / "index.html").read_text()
    h = re.sub(r"const V = \{.*?\};/\*TIMES\*/", lambda m: "const V = {" + ", ".join(f"{k}: {v}" for k, v in V.items()) + "};/*TIMES*/", h)
    h = re.sub(r"<!--AUDIO-->.*?<!--/AUDIO-->", lambda m: "<!--AUDIO-->" + "\n".join(f'<audio id="{i}" class="clip" src="assets/audio/{f}.wav" data-start="{a:.3f}" data-duration="{L:.3f}" data-track-index="{k}" data-volume="{v}"></audio>' for i, f, a, L, k, v in tags) + "<!--/AUDIO-->", h, flags=re.S)
    h = re.sub(r'(<div id="root"[^>]*data-duration=")[\d.]+', lambda m: m[1] + str(end), h); (d / "index.html").write_text(h)
    print(f"{d / 'index.html'}: {end} s, changes at " + ", ".join(f"{v:.2f}" for v in c.values()) + ("" if nar.exists() else ", silent voice"))


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument("cmd", choices=["new", "build"]); ap.add_argument("name"); ap.add_argument("--narration"); ap.add_argument("--music", default="calm"); a = ap.parse_args(); d = HOME / a.name
if a.cmd == "new":
    if d.exists(): sys.exit(f"{d} exists already")
    shutil.copytree(ROOT / "template", d)
    for x in ("work", "qa", "renders", "final"): (d / x).mkdir()
    if a.narration: run("ffmpeg", "-v", "error", "-y", "-i", a.narration, "-vn", "-ar", 48000, "-ac", 2, d / "work" / "narration.wav"); time_words(d)
build(d, a.music)
