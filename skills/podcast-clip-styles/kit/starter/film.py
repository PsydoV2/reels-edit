"""STARTER. Two plain scenes so the run renders. Replace all of it: docs/METHOD.md says how, examples/bakery shows it done.

What is said, with times (python3 clip.py words gives every word):
__SENTENCES__
    python3 clip.py build      then      python3 clip.py snap
"""
import os, sys, pathlib
sys.path.insert(0, os.environ.get("CLIP_KIT") or str(pathlib.Path.home() / ".claude/skills/podcast-clip-styles"))
from kit.page import Film, ink, hero, heroline, pencil

f = Film(__file__)
f.plate_pos = "__PLATEPOS__"                      # which part of the footage stays in frame when it is cropped (the face)
f.font("ITight", "InterTight-Variable.ttf", weight="100 900")

# ---- the look (docs/LOOK.md): this one is deliberately plain. Design this film's own.
f.css('''
:root{--accent:#3B82F6;--ink:#141414}
#root{color:#F5F5F2}
.lead{font-family:ITight;font-weight:500;letter-spacing:-.02em}
.hero{font-family:ITight;font-weight:750;letter-spacing:-.045em}
.big{font-family:ITight;font-weight:750;letter-spacing:-.05em;font-size:150px}
.dk{color:var(--ink)}
''')

# ---- scenes, in the order they are said. One sentence = one scene = one picture idea.
__SCENES__

f.write()
