"""Write src/scenes/00a_code.js: real lines of this film's own code (CODE_LINES), for a codeCard() to scroll through."""
import json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / "src" / "film.src.html").read_text().splitlines()
scenes = [f for f in sorted((root / "src" / "scenes").glob("[0-9][0-9]_*.js")) if not f.name.startswith("00")]
pick = []
def grab(lines, start_pat, n):
    for i, l in enumerate(lines):
        if re.search(start_pat, l):
            return lines[i:i + n]
    return []
pick += grab(src, r"function say\(lines", 18)
pick += [""] + grab(src, r"function layoutPhrase", 30)
for f in scenes:
    if f.name.startswith("00"): continue
    pick += [""] + f.read_text().splitlines()[:14]
pick = [l.rstrip() for l in pick][:140]
ind = min((len(l) - len(l.lstrip()) for l in pick if l.strip()), default=0)
pick = [l[ind:] if len(l) >= ind else l for l in pick]
pick = [l if len(l) <= 74 else l[:73] + "…" for l in pick]
pick = [l.replace("{{FONT_TEXT}}", "Inter") for l in pick]
(root / "src" / "scenes" / "00a_code.js").write_text("        const CODE_LINES = " + json.dumps(pick) + ";\n")
print(len(pick), "lines")
