#!/bin/bash
# finish.sh <composition dir> <reel dir> <deliver path.mp4>
# Muxes the rendered picture (video.mp4) with the reel's mixed audio (edit_audio.wav: the voice on both channels plus
# the SFX bus), runs qa.py, and copies the result to the delivery path only if QA passes. A 4x-oversampled limiter at
# -2.4 dBFS keeps the AAC's true peak under -1 dBTP: AAC adds intersample peaks the wav mix doesn't show.
# (An older form with the tools folder as the third of four arguments still works.)
set -euo pipefail
P="$1"; RD="$2"
if [ $# -ge 4 ]; then TOOLS="$3"; OUT="$4"; else TOOLS="${REELS_TOOLS:-${REELS_HOME:-$HOME/reels}/_tools}"; OUT="$3"; fi
FF="${FFMPEG:-ffmpeg}"
D=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['total'])" "$RD/cuts.json")
F=$(python3 -c "import sys;print(round(float(sys.argv[1])-0.06,3))" "$D")
"$FF" -y -v error -i "$P/video.mp4" -i "$RD/edit_audio.wav" -map 0:v:0 -map 1:a:0 \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -profile:v high -r 30000/1001 \
  -c:a aac -b:a 256k -ar 48000 -ac 2 -af "pan=stereo|c0=c1|c1=c1,aresample=192000,alimiter=limit=0.76:attack=1:release=60:level=0,aresample=48000,afade=t=out:st=$F:d=0.06" \
  -t "$D" -movflags +faststart "$P/final.mp4"
python3 "$(dirname "$0")/qa.py" "$P/final.mp4" "$RD" "$TOOLS"
mkdir -p "$(dirname "$OUT")"
cp "$P/final.mp4" "$OUT"
echo "delivered: $OUT"
