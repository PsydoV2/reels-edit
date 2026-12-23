#!/usr/bin/env python3
"""One frame at the moment each sentence's last word finishes. In every frame the whole sentence must still be
on screen: a scene that starts leaving before its last word has been said is the commonest timing fault, and
it appears whenever the pacing is tightened.

    python3 tools/lastwords.py [cols=6] [tile_width=380]      → work/snap/lastwords.jpg
"""
import json, pathlib, subprocess, sys
root = pathlib.Path(__file__).resolve().parent.parent
words = json.load(open(root / "work" / "words.json")); n = 0; last = []
for ln in (root / "script.txt").read_text().splitlines():
    k = len(ln.split())
    if k: n += k; last.append(n - 1)
for i in range(len(words) - 1):                      # also sentence ends inside a line
    if words[i][0][-1] in ".?!" and i not in last: last.append(i)
last = sorted(set(i for i in last if i < len(words)))
times = ",".join(str(round(words[i][2] + 0.04, 2)) for i in last)
print("last words:", " | ".join(f"{words[i][0]}@{words[i][2]}" for i in last))
subprocess.run([sys.executable, "tools/snap.py", "lastwords", times, sys.argv[1] if len(sys.argv) > 1 else "6", sys.argv[2] if len(sys.argv) > 2 else "380"], cwd=root)
