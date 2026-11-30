#!/bin/bash
# Rebuild a cut of this video from its code, voice and music, then check it and encode it.
#   ./build.sh vertical      9:16 for Instagram Stories/Reels and YouTube Shorts  -> output/gps-history-vertical.mp4
#   ./build.sh landscape     16:9 for YouTube                                     -> output/gps-history.mp4
# Each run also writes a smaller "-share" copy (under 30 MB) for phones.
set -euo pipefail
cd "$(dirname "$0")/anim"
mkdir -p ../output
cut="${1:-vertical}"
case "$cut" in
  vertical)  frames=vpngF; svgs=vsvgF; wav=vfilm.wav; out=gps-history-vertical
             python3 vfilm.py; python3 vfilm_sfx.py ;;
  landscape) frames=pngF; svgs=svgF; wav=film.wav; out=gps-history
             python3 film.py; python3 film_sfx.py ;;
  *) echo "usage: ./build.sh vertical|landscape"; exit 1 ;;
esac
python3 render.py "$svgs" "$frames" 14
python3 flicker_check.py "$frames"
ffmpeg -v error -y -framerate 30 -i "$frames/f%04d.png" -i "$wav" -c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p \
       -c:a aac -b:a 192k -shortest -movflags +faststart "../output/$out.mp4"
ffmpeg -v error -y -i "../output/$out.mp4" -c:v libx264 -preset slow -crf 26 -pix_fmt yuv420p \
       -c:a aac -b:a 160k -movflags +faststart "../output/$out-share.mp4"
ls -la "../output/$out.mp4" "../output/$out-share.mp4"
