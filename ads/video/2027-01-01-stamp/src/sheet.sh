#!/bin/sh
# 정확한 시점 seek로 시트(12/25 교훈: fps=2 필터는 0.25초 어긋남)
# work/sheet1s.png = 0–14초 + 마지막 프레임(14.966) 16장, work/sheet05.png = 0.5초 간격 30장
V=${1:-out/stamp-9x16.mp4}; mkdir -p work/f; rm -f work/f/*.png
for t in $(seq 0 0.5 14.5) 14.966; do ffmpeg -v error -ss $t -i $V -frames:v 1 -vf scale=270:-1 work/f/s_$(printf %06.3f $t).png; done
ls work/f/s_*.png | awk -F_ '{t=$2; sub(".png","",t); if (t+0==int(t+0) || t=="14.966") print}' > work/f/one.txt
ffmpeg -v error -y $(awk '{printf "-i %s ", $0}' work/f/one.txt) -filter_complex "$(n=$(wc -l < work/f/one.txt); i=0; s=''; while [ $i -lt $n ]; do s="$s[$i:v]"; i=$((i+1)); done; echo "${s}xstack=inputs=$n:layout=$(python3 -c "print('|'.join(f'{(i%8)*276}_{(i//8)*486}' for i in range($n)))"):fill=white")" -frames:v 1 work/sheet1s.png
ffmpeg -v error -y -pattern_type glob -i 'work/f/s_*.png' -vf "scale=180:-1,tile=11x3:padding=4:color=white" -frames:v 1 work/sheet05.png
