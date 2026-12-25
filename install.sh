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
OS=$(uname); case "$OS" in MINGW*|MSYS*|CYGWIN*) OS=Windows; export PYTHONUTF8=1;; esac
# any Python 3 will do for reading skills.json. On Windows "python3" can be a stub that only opens the Microsoft Store.
PYTHON=""; for c in python3 python; do "$c" -c 'import sys; sys.exit(sys.version_info < (3,))' >/dev/null 2>&1 && PYTHON=$c && break; done
[ -n "$PYTHON" ] || { command -v uv >/dev/null && PYTHON="uv run -q --no-project --python 3.11 python"; }
if [ -z "$PYTHON" ]; then
  case "$OS" in Darwin) H="xcode-select --install";; Windows) H="winget install astral-sh.uv   and open a new Git Bash window";; *) H="sudo apt install python3";; esac
  echo "missing python3: run  $H"; exit 1
fi
for a in "$@"; do case "$a" in
  --list) $PYTHON -c 'import json
g=None
for n,s in json.load(open("skills.json"))["skills"].items():
    if s["group"]!=g: g=s["group"]; print("\n"+g)
    print("  "+n)'; exit 0;;
  --skills-only) SETUP=0;;
  -h|--help) sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; exit 0;;
  -*) echo "unknown option $a (try --help)"; exit 1;;
  *) NAMES+=("$a");;
esac; done

LIST=$($PYTHON - ${NAMES[@]+"${NAMES[@]}"} <<'PY'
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
LIST=${LIST//$'\r'/}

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
if [ "$OS" = Darwin ]; then
  need ffmpeg "brew install ffmpeg"; need ffprobe "brew install ffmpeg"; need node "brew install node (22 or newer)"
  need swiftc "xcode-select --install (used to cut people out of their background)"
elif [ "$OS" = Windows ]; then
  new="and open a new Git Bash window"
  need ffmpeg "winget install Gyan.FFmpeg   $new"; need node "winget install OpenJS.NodeJS.LTS   $new"; need uv "winget install astral-sh.uv   $new"
  command -v tesseract >/dev/null || [ -f "$PROGRAMFILES/Tesseract-OCR/tesseract.exe" ] || { echo "missing tesseract: winget install UB-Mannheim.TesseractOCR"; MISSING=1; }
  export npm_config_cache="$(cygpath -m "$HOME/.npm")"       # some styles look for the renderer there
else
  # Linux and WSL. The packages: ffmpeg, Tesseract (reads text on screenshots), what
  # OpenCV and headless Chrome link to, and fonts. Ubuntu 24.04 and Debian 13 renamed a few of them to ...t64.
  if command -v dpkg-query >/dev/null; then
    T=""; if apt-cache show libasound2t64 >/dev/null 2>&1; then T=t64; fi
    LACK=""; VPKG=""; command -v uv >/dev/null || VPKG=python3-venv
    for p in $VPKG ffmpeg tesseract-ocr libgl1 fonts-liberation fonts-noto-color-emoji fonts-urw-base35 \
      libnss3 libgbm1 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libpango-1.0-0 libcairo2 libdbus-1-3 \
      libglib2.0-0$T libasound2$T libatk1.0-0$T libatk-bridge2.0-0$T libatspi2.0-0$T libcups2$T; do
      dpkg-query -W -f='${Status}' "$p" 2>/dev/null | grep "ok installed" >/dev/null || LACK="$LACK $p"
    done
    if [ -n "$LACK" ]; then echo "missing packages: run  sudo apt update && sudo apt install -y$LACK"; MISSING=1; fi
  else
    for c in ffmpeg ffprobe tesseract flock; do need $c "install it with your package manager"; done
  fi
  if command -v ffmpeg >/dev/null && ! ffmpeg -hide_banner -h full 2>/dev/null | grep -- "^-fps_mode" >/dev/null; then
    echo "ffmpeg is too old: 5.1 or newer is needed (Ubuntu 24.04 has 6.1)"; MISSING=1; fi
  case "$(command -v node || true)" in /mnt/*) echo "node is the Windows one ($(command -v node)): install Node inside WSL as well"; MISSING=1; NODE_BAD=1;; esac
  need node "install Node 22 or newer, for example with nvm (github.com/nvm-sh/nvm):  nvm install 22"
fi
if [ -z "${NODE_BAD:-}" ] && command -v node >/dev/null && [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 22 ]; then echo "node is too old ($(node -v)): 22 or newer is needed"; MISSING=1; fi

windows_python() {      # the names the skills use for Python, and the layer that lets their Python code run on Windows
  local w="$HOME/.cache/reels-edit/win" p; mkdir -p "$VENV/bin" "$w"
  p='#!/bin/bash
export PYTHONUTF8=1
exec "$HOME/.cache/reels-edit/venv/Scripts/python.exe" "$@"'
  echo "$p" > "$VENV/bin/python"; echo "$p" > "$w/python3"; chmod +x "$VENV/bin/python" "$w/python3"
  printf '@set PYTHONUTF8=1\r\n@"%%USERPROFILE%%\\.cache\\reels-edit\\venv\\Scripts\\python.exe" %%*\r\n' > "$w/python3.cmd"
  "$VENV/bin/python" -c 'import sys; open(sys.argv[1], "w").write("import sys; sys.path.append(%s); import reels_win\n" % ascii(sys.argv[2]))' "$VENV/Lib/site-packages/reels_win.pth" "$DEST/reels-shared/windows"
}
if [ "$OS" = Windows ] && [ -f "$VENV/Scripts/python.exe" ]; then windows_python; fi
if ! "$VENV/bin/python" -c "import cv2, mediapipe, faster_whisper, scipy, fontTools, PIL, onnxruntime, sys; sys.platform != 'darwin' and __import__('numba')" 2>/dev/null; then
  echo "setting up Python in $VENV (a few minutes, once)"
  if [ "$OS" = Windows ]; then command -v uv >/dev/null && uv venv -q --clear --python 3.11 "$VENV" && uv pip install -q --python "$VENV/Scripts/python.exe" -r requirements.txt && windows_python || true
  elif command -v uv >/dev/null; then uv venv -q --clear --python 3.11 "$VENV"; uv pip install -q --python "$VENV/bin/python" -r requirements.txt
  else
    PY=""; for c in python3.12 python3.11 python3.10; do command -v $c >/dev/null && PY=$c && break; done
    if [ -n "$PY" ]; then "$PY" -m venv --clear "$VENV" && "$VENV/bin/python" -m pip install -q -U pip && "$VENV/bin/python" -m pip install -q -r requirements.txt
    else echo "missing Python 3.10 to 3.12: install uv ($([ "$OS" = Darwin ] && echo "brew install uv" || echo "docs.astral.sh/uv")), then run this again"; MISSING=1; fi
  fi
  "$VENV/bin/python" -c "import cv2, mediapipe, faster_whisper" 2>/dev/null || { echo "the Python setup did not finish: see the messages above, then run this again"; MISSING=1; }
fi
if [ "$OS" != Darwin ] && [ -x "$VENV/bin/python" ]; then
  echo "getting the cutout and voice models (230 MB, once)"
  "$VENV/bin/python" "$DEST/reels-shared/linux/models.py" >/dev/null || { echo "the models did not download. Run this again, or they are fetched when a style first needs them."; MISSING=1; }
fi
if [ -z "${NODE_BAD:-}" ] && command -v npx >/dev/null; then echo "installing the HyperFrames skills (the renderer the styles use)"; npx --yes hyperframes@0.10.41 skills || { echo "HyperFrames skills did not install. Run:  npx hyperframes@0.10.41 skills"; MISSING=1; }
  if [ "$OS" != Darwin ]; then npx --yes hyperframes@0.10.41 browser ensure >/dev/null 2>&1 && "$DEST/reels-shared/tools/chrome" --version >/dev/null 2>&1 || { echo "Chrome for the renderer does not start. See:  npx hyperframes@0.10.41 doctor"; MISSING=1; }; fi
fi

if [ "$OS" = Windows ]; then
  # Claude Code on Windows prefers PowerShell, and these skills are written for bash. This starts it with Git Bash and the
  # right paths, for this window only: no setting of yours is changed.
  START="$WORK/Start Claude Code.cmd"
  sed 's/$/\r/' > "$START" <<'CMD'
@echo off
rem Starts Claude Code for the reels-edit skills. Written by install.sh.
set "PATH=%USERPROFILE%\.cache\reels-edit\win;%USERPROFILE%\.local\bin;%PATH%;%ProgramFiles%\Tesseract-OCR"
set "PYTHONUTF8=1"
set "npm_config_cache=%USERPROFILE%\.npm"
set "CLAUDE_CODE_USE_POWERSHELL_TOOL=0"
cd /d "%~dp0"
call claude --append-system-prompt "Run the reels-edit skills with the Bash tool (Git Bash). Put double quotes around variables that hold paths, such as \"$PY\" and \"$S/tools/x.py\": the user folder can have a space in its name. Give paths to tools as C:/Users/... with forward slashes." %*
if errorlevel 1 pause
CMD
fi

echo; if [ "$MISSING" = 0 ]; then echo "Ready. Start Claude Code and say, for example:"; else echo "Install what is listed as missing above, then run this again. After that, start Claude Code and say, for example:"; fi
CLIP="~/Movies/clip.mp4"; [ "$OS" = Windows ] && CLIP="C:/Users/YOU/Videos/clip.mp4"; grep -qi microsoft /proc/version 2>/dev/null && CLIP="/mnt/c/Users/YOU/Videos/clip.mp4"
echo "  \"Edit $CLIP in the giant-text-behind-head style\""
echo "Projects go in $WORK."
if [ "$OS" = Windows ]; then echo "Always start Claude Code with this file (double-click it): $(cygpath -w "$START")"; fi
