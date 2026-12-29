#!/usr/bin/env bash
# From the repository root, pass the two original files in home, story order.
set -eu
mkdir -p videos
ffmpeg -v error -y -i "$1" -map 0:v:0 -map '0:a:0?' -vf scale=900:1200:flags=lanczos -c:v libx264 -preset medium -crf 21 -maxrate 3000k -bufsize 5000k -pix_fmt yuv420p -c:a aac -b:a 96k -map_metadata -1 -movflags +faststart videos/home.mp4
ffmpeg -v error -y -i "$2" -map 0:v:0 -map 0:a:0 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset veryfast -crf 22 -maxrate 1020k -bufsize 2040k -pix_fmt yuv420p -c:a copy -map_metadata -1 -movflags +faststart videos/our-story.mp4
