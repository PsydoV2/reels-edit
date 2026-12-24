#!/bin/bash
# setup.sh: one-time setup for the YouTube skills. Safe to run again; it rebuilds the tools.
# Compiles the Swift tools into $REELS_HOME/_tools and makes the workspace folders.
# Needs macOS, the Xcode command line tools (swiftc), Node (npx), ffmpeg and Python 3.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
RH="${REELS_HOME:-$HOME/reels}"
GFX="${REELS_GFX:-$RH/_graphics}"
TOOLS="${REELS_TOOLS:-$RH/_tools}"
PY="${REELS_PY:-$HOME/.cache/reels-edit/venv/bin/python}"

need() { command -v "$1" >/dev/null || { echo "missing $1: $2"; exit 1; }; }
SWIFTC="$HERE/../../reels-shared/tools/swiftc"        # on Linux and WSL it links the ports in reels-shared/linux instead
MAC=0; [ "$(uname)" = Darwin ] && MAC=1
[ "$MAC" = 0 ] || need swiftc "install the Xcode command line tools: xcode-select --install"
need ffmpeg "brew install ffmpeg, or sudo apt install ffmpeg"
need npx "install Node 22 or newer"

mkdir -p "$TOOLS" "$GFX/_library/logos" "$GFX/_library/gifs"
for t in audio cutdiff grid render ocr matte isolate; do
  echo "building $t"
  "$SWIFTC" -O -suppress-warnings "$HERE/$t.swift" -o "$TOOLS/$t"
done

# stt2: word timings. macOS 26 and newer have a fast on-device transcriber; older ones use faster-whisper.
rm -f "$TOOLS/stt2"
if [ "$MAC" = 1 ] && [ "$(sw_vers -productVersion | cut -d. -f1)" -ge 26 ]; then
  echo "building stt2"
  "$SWIFTC" -O -suppress-warnings -parse-as-library "$HERE/stt2.swift" -o "$TOOLS/stt2"
else
  echo "stt2: faster-whisper ($PY)"
  printf '#!/bin/bash\nexec "%s" "%s/stt_whisper.py" "$@"\n' "$PY" "$HERE" > "$TOOLS/stt2"
  chmod +x "$TOOLS/stt2"
  [ -x "$PY" ] || echo "  note: that Python is missing. Run the repo's install.sh to make it."
fi

# render_reel (the flow edits and the hook intro use it) lives in long-video-to-reels
R="$HERE/../../long-video-to-reels/scripts/render_reel.swift"
if [ -f "$R" ]; then echo "building render_reel"; "$SWIFTC" -O -suppress-warnings "$R" -o "$TOOLS/render_reel"; fi

echo "ready: tools in $TOOLS"
