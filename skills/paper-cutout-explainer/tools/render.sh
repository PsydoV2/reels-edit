#!/bin/bash
# Final render with real motion blur: the film at 239.76 fps (8 sub-frames per frame), the middle 4 averaged (a 180 degree
# shutter), one kept in 8 -> 29.97 fps, light grain, then the sound levelled to -14 LUFS under a limiter.
#   tools/render.sh <project name or folder> [--fast]       --fast: straight 29.97 fps, no blur, for a first look
set -euo pipefail
[ $# -ge 1 ] || { echo "usage: tools/render.sh <project> [--fast]"; exit 1; }
D="$1"; [ -f "$D/index.html" ] || D="${REELS_HOME:-$HOME/reels}/$1"
cd "$D"; mkdir -p renders final
if [ "${2:-}" = "--fast" ]; then npx --yes hyperframes@0.10.41 render . -o renders/fast.mp4 -f 30000/1001 -q standard --quiet; echo "$PWD/renders/fast.mp4"; exit; fi
npx --yes hyperframes@0.10.41 render . -o renders/master.mp4 -f 240000/1001 -q delivery --quiet
ffmpeg -v error -y -i renders/master.mp4 -filter_complex "[0:v]tmix=frames=4:weights='1 1 1 1',select='eq(mod(n\,8)\,5)',setpts=N/(30000/1001)/TB,noise=alls=3:allf=t+u,format=yuv420p[v]" \
  -map "[v]" -map 0:a -r 30000/1001 -c:v libx264 -crf 17 -preset slow -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a pcm_s16le renders/blend.mov
G=$(python3 - renders/blend.mov <<'P'
import re, subprocess, sys
def lufs(g):
    e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", sys.argv[1], "-vn", "-af", f"volume={g}dB,alimiter=limit=0.794:attack=2:release=60:level=false,ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"^\s+I:\s+(-?[\d.]+)", e, re.M)[-1])
g = 0.0
for _ in range(3): g = round(min(24.0, g - 14 - lufs(g)), 2)
print(g)
P
)
ffmpeg -v error -y -i renders/blend.mov -c:v copy -af "volume=${G}dB,alimiter=limit=0.794:attack=2:release=60:level=false" -c:a aac -b:a 256k -ar 48000 -movflags +faststart final/final.mp4
rm -f renders/master.mp4 renders/blend.mov
ffmpeg -hide_banner -nostats -i final/final.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" | tail -2
echo "$PWD/final/final.mp4"
