#!/usr/bin/env python3
"""Assemble the film: inject the word timings, size and theme into the engine, inline the scene files in
name order, and write compositions/film.html and index.html. Audio tracks are mounted only if they exist,
so the picture can be built and snapshotted before there is a voice.

    python3 src/build.py
"""
import json, pathlib

root = pathlib.Path(__file__).resolve().parent.parent
cfg = json.load(open(root / "project.json"))
words = json.load(open(root / "work" / "words.json"))
W, H = cfg["size"]
lines = []; n = 0
for ln in (root / "script.txt").read_text().splitlines():      # each script line as [first word, last word]
    k = len(ln.split())
    if k: lines.append([n, min(n + k, len(words)) - 1]); n += k
DUR = round(words[-1][2] + cfg["tail"], 1)
data = (
    "const WORDS=" + json.dumps(words, separators=(",", ":"), ensure_ascii=False) + ";\n"
    "      const DUR=" + str(DUR) + ";\n"
    "      const SIZE=" + json.dumps([W, H]) + ";\n"
    "      const THEME=" + json.dumps(cfg["theme"]) + ";\n"
    "      const HANDLE=" + json.dumps(cfg.get("handle", "")) + ";\n"
    "      const LINES=" + json.dumps([l for l in lines if l[0] < len(words)]) + ";"
)
# motion-toolkit (window.AE, ~/.claude/skills/motion-toolkit) is the motion layer. It's copied once into assets/ so the project keeps
# the version it was built with (delete assets/ae-motion.js to take a newer one), then loaded after GSAP in the page and in
# the composition (loading it twice is harmless).
ae_src = pathlib.Path.home() / ".claude" / "skills" / "motion-toolkit" / "ae-motion.js"
ae_dst = root / "assets" / "ae-motion.js"
if not ae_dst.exists() and ae_src.exists():
    ae_dst.parent.mkdir(parents=True, exist_ok=True); ae_dst.write_bytes(ae_src.read_bytes())
if not ae_dst.exists(): print("!! no assets/ae-motion.js and no ~/.claude/skills/motion-toolkit: the camera and AE calls will fail")
ae_tag = '    <script src="assets/ae-motion.js"></script>' if ae_dst.exists() else ""
src = (root / "src" / "film.src.html").read_text().replace("<!--AE_MOTION-->", ae_tag.strip())
scenes = "\n".join(f.read_text() for f in sorted((root / "src" / "scenes").glob("*.js")))
assert "/*__DATA__*/" in src and "/*__SCENES__*/" in src
src = src.replace("/*__DATA__*/", data).replace("/*__SCENES__*/", scenes)
hud = cfg.get("hud", {})
for k, v in {"W": W, "H": H, "HUD_LEFT": hud.get("left", ""), "HUD_RIGHT": hud.get("right", ""), "FONT_TEXT": cfg.get("fonts", {}).get("text", "Montserrat")}.items():
    src = src.replace("{{" + k + "}}", str(v))
# generated footage: src/plates.json lists every use of a clip; times are a word index plus an offset, or seconds
pj = root / "src" / "plates.json"
if pj.exists() and "<!--PLATES-->" in src:
    Wt = [w[1] for w in words]; tags = []
    at = lambda v: round(max(0.0, Wt[v["w"]] + v.get("o", 0.0)) if isinstance(v, dict) else float(v), 3)
    for n, pl in enumerate(json.load(open(pj))):
        a0 = at(pl["start"]); a1 = min(at(pl["end"]), DUR); rate = pl.get("rate", 1.0); ms = pl.get("media_start", 0.0)
        need = ms + (a1 - a0) * rate
        if "length" in pl and need > pl["length"] + 0.05: print(f"!! plate {pl['id']} needs {need:.2f} s of a {pl['length']} s clip: lower its rate or shorten it")
        poster = f'<img id="i-{pl["id"]}" src="{pl["poster"]}" alt="" />' if pl.get("poster") else ""
        tags.append(f'        <div class="pl" id="w-{pl["id"]}"><video id="v-{pl["id"]}" class="clip" muted playsinline src="{pl["src"]}" data-start="{a0}" data-duration="{round(a1 - a0, 3)}" data-media-start="{ms}" data-playback-rate="{rate}" data-track-index="{10 + n}"></video>{poster}</div>')
    src = src.replace("<!--PLATES-->", "\n".join(tags))
(root / "compositions").mkdir(exist_ok=True)
(root / "compositions" / "film.html").write_text(src)

tracks = []
for i, (name, dur) in enumerate((("vo", round(words[-1][2] + 0.15, 2)), ("music", DUR), ("sfx", DUR))):
    if (root / "assets" / "audio" / f"{name}.wav").exists():
        tracks.append(f'      <audio id="{name}" class="clip" src="assets/audio/{name}.wav" data-start="0" data-duration="{dur}" data-track-index="{i + 2}" data-volume="1"></audio>')
idx = (root / "src" / "index.src.html").read_text()
for k, v in {"W": W, "H": H, "DUR": DUR, "AUDIO": "\n".join(tracks), "AE_MOTION": ae_tag}.items():
    idx = idx.replace("{{" + k + "}}", str(v))
(root / "index.html").write_text(idx)
print(f"built: {len(words)} words, {DUR} s, {W}x{H}, {len(list((root / 'src' / 'scenes').glob('*.js')))} scene files, audio: {[t.split('id=')[1].split(chr(34))[1] for t in tracks] or 'none yet'}")
