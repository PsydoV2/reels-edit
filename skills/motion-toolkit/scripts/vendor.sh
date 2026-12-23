#!/usr/bin/env bash
# Copy ae-motion.js into a HyperFrames project.
#   bash vendor.sh <project-dir>
# Then load it in index.html <head>, GSAP first:
#   <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
#   <script src="assets/ae-motion.js"></script>
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
dest="${1:?usage: vendor.sh <project-dir>}"
mkdir -p "$dest/assets"
cp "$here/ae-motion.js" "$dest/assets/ae-motion.js"
echo "copied into $dest/assets: ae-motion.js (load GSAP before it)"
