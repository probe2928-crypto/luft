#!/bin/sh
# 1초 시트(0–14초 + 마지막 프레임) + 0.5초 시트
V=${1:-out/initial-9x16.mp4}; mkdir -p work/f; rm -f work/f/*.png
for t in 0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 14.966; do ffmpeg -v error -ss $t -i $V -frames:v 1 -vf scale=270:-1 work/f/s_$(printf %06.3f $t).png; done
ffmpeg -v error -pattern_type glob -i 'work/f/s_*.png' -vf tile=8x2:padding=6:color=white -frames:v 1 -y work/sheet1s.png
ffmpeg -v error -i $V -vf "fps=2,scale=180:-1,tile=10x3:padding=4:color=white" -frames:v 1 -y work/sheet05.png
