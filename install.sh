#!/bin/bash
# install.sh: put the video styles into Claude Code. Safe to run again (it updates what is there).
#
#   ./install.sh                      every style
#   ./install.sh NAME [NAME ...]      only these, plus the helpers they need
#   ./install.sh --list               the names
#   ./install.sh --skills-only ...    copy the files, skip the Python and HyperFrames setup
#
#   CLAUDE_SKILLS_DIR   where skills go   (default ~/.claude/skills)
#   REELS_HOME          where projects go (default ~/reels)
set -euo pipefail
cd "$(dirname "$0")"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"; WORK="${REELS_HOME:-$HOME/reels}"; VENV="$HOME/.cache/reels-edit/venv"
SETUP=1; NAMES=()
for a in "$@"; do case "$a" in
  --list) python3 -c 'import json
g=None
for n,s in json.load(open("skills.json"))["skills"].items():
    if s["group"]!=g: g=s["group"]; print("\n"+g)
    print("  "+n)'; exit 0;;
  --skills-only) SETUP=0;;
  -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
  -*) echo "unknown option $a (try --help)"; exit 1;;
  *) NAMES+=("$a");;
esac; done

command -v python3 >/dev/null || { echo "missing python3: run  xcode-select --install"; exit 1; }
LIST=$(python3 - ${NAMES[@]+"${NAMES[@]}"} <<'PY'
import json, sys
d = json.load(open("skills.json")); S = d["skills"]; want = sys.argv[1:] or list(S); out = list(d["always"])
bad = [n for n in want if n not in S and n not in out]
if bad: sys.exit("no style called " + ", ".join(bad) + ". Run ./install.sh --list")
def add(n):
    if n in out: return
    out.append(n)
    for k in S[n]["needs"]: add(k)
for n in want: add(n)
print("\n".join(out))
PY
)

mkdir -p "$DEST" "$WORK"
STAMP=".installed-by-reels-edit"
for n in $LIST; do
  if [ -e "$DEST/$n" ] && [ ! -e "$DEST/$n/$STAMP" ]; then echo "skipped $n: $DEST/$n is already there and did not come from this repo. Move it away to install this one."; continue; fi
  rm -rf "$DEST/$n.new"; cp -R "skills/$n" "$DEST/$n.new"; touch "$DEST/$n.new/$STAMP"
  rm -rf "$DEST/$n"; mv "$DEST/$n.new" "$DEST/$n"; echo "installed $n"
done
[ "$SETUP" = 1 ] || exit 0

echo; MISSING=0
need() { command -v "$1" >/dev/null || { echo "missing $1: $2"; MISSING=1; }; }
need ffmpeg "brew install ffmpeg"; need ffprobe "brew install ffmpeg"; need node "brew install node (22 or newer)"
[ "$(uname)" = Darwin ] && need swiftc "xcode-select --install (used to cut people out of their background)"
[ "$(uname)" = Darwin ] || echo "note: this is not a Mac. Styles that cut the speaker out of the background need macOS."

if ! "$VENV/bin/python" -c "import cv2, mediapipe, faster_whisper, scipy, fontTools, PIL" 2>/dev/null; then
  echo "setting up Python in $VENV (a few minutes, once)"
  if command -v uv >/dev/null; then uv venv -q --clear --python 3.11 "$VENV"; uv pip install -q --python "$VENV/bin/python" -r requirements.txt
  else
    PY=""; for c in python3.12 python3.11 python3.10; do command -v $c >/dev/null && PY=$c && break; done
    if [ -n "$PY" ]; then "$PY" -m venv --clear "$VENV" && "$VENV/bin/python" -m pip install -q -U pip && "$VENV/bin/python" -m pip install -q -r requirements.txt
    else echo "missing Python 3.10 to 3.12: brew install uv, then run this again"; MISSING=1; fi
  fi
fi
if command -v npx >/dev/null; then echo "installing the HyperFrames skills (the renderer the styles use)"; npx --yes hyperframes@0.10.41 skills || { echo "HyperFrames skills did not install. Run:  npx hyperframes@0.10.41 skills"; MISSING=1; }; fi

echo; if [ "$MISSING" = 0 ]; then echo "Ready. Start Claude Code and say, for example:"; else echo "Install what is listed as missing above, then run this again. After that, start Claude Code and say, for example:"; fi
echo '  "Edit ~/Movies/clip.mp4 in the giant-text-behind-head style"'
echo "Projects go in $WORK."
