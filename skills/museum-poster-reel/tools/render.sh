#!/bin/bash
# Final render: master at 120 fps, each 30 fps frame = the average of 3 of every 4 master frames (a 270 degree shutter),
# a little film grain, then the sound is levelled to -14 LUFS under a limiter.
#   tools/render.sh <project name or folder>
set -euo pipefail
[ $# -ge 1 ] || { echo "usage: tools/render.sh <project>"; exit 1; }
D="$1"; [ -f "$D/index.html" ] || D="${REELS_HOME:-$HOME/reels}/$1"
cd "$D"; mkdir -p renders final
npx --yes hyperframes@0.10.41 render . -o renders/master.mp4 -f 120 -q delivery --quiet
ffmpeg -v error -y -i renders/master.mp4 -filter_complex "[0:v]tmix=frames=3:weights='1 1 1',select='eq(mod(n\,4)\,2)',setpts=N/30/TB,noise=alls=4:allf=t+u,format=yuv420p[v]" \
  -map "[v]" -map 0:a -r 30 -c:v libx264 -crf 20 -preset slow -c:a aac -b:a 256k -movflags +faststart renders/blend.mp4
loud() { ffmpeg -hide_banner -nostats -i "$1" -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}'; }
gain() { ffmpeg -v error -y -i renders/blend.mp4 -c:v copy -af "volume=$1dB,alimiter=limit=0.794:attack=2:release=60:level=false" -c:a aac -b:a 256k -movflags +faststart "$2"; }
G=$(python3 -c "print(round(-14 - ($(loud renders/blend.mp4)), 2))"); gain "$G" renders/lev.mp4
G2=$(python3 -c "print(round($G + (-14 - ($(loud renders/lev.mp4))), 2))"); gain "$G2" final/final.mp4      # the limiter takes a little off: make it up once
rm -f renders/blend.mp4 renders/master.mp4 renders/lev.mp4
ffmpeg -hide_banner -nostats -i final/final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tail -2
echo "$PWD/final/final.mp4"
