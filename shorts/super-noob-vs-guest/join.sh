#!/usr/bin/env bash
# Scenes 1-7 and the black cards joined into one file, small enough to send (below 100 MB).
# Scene 1 is the short itself (super-noob-vs-guest.mp4), moved to scenes/s01.mp4 after its render.
set -euo pipefail
cd "$(dirname "$0")"; B=build/join; mkdir -p $B; OUT=${1:-part1.mp4}; V="fps=60,scale=1920:1080,format=yuv420p,setsar=1"
card() { ffmpeg -y -loglevel error -loop 1 -framerate 60 -t "$2" -i "art/$1.png" -f lavfi -t "$2" -i anullsrc=r=48000:cl=stereo -vf "$V,fade=t=in:d=0.25,fade=t=out:st=$(python3 -c "print($2-.3)"):d=0.3" -c:v libx264 -preset veryfast -crf 14 -c:a pcm_s16le $B/$1.mov; }
card title 3.2 & card week 2.2 & wait
i=0; : > $B/in.txt; args=(); fc=""
for f in scenes/s01.mp4 $B/title.mov $B/week.mov scenes/s02/s02.mp4 scenes/s03/s03.mp4 scenes/s04/s04.mp4 scenes/s05/s05.mp4 scenes/s06/s06.mp4 scenes/s07/s07.mp4; do
  args+=(-i "$f"); x=""; case $f in *s07.mp4) x=",fade=t=out:st=21.3:d=0.9";; esac
  fc+="[$i:v]$V,setpts=PTS-STARTPTS$x[v$i];[$i:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a$i];"; i=$((i+1))
done
for ((k=0;k<i;k++)); do fc+="[v$k][a$k]"; done; fc+="concat=n=$i:v=1:a=1[v][a]"
ffmpeg -y -loglevel error "${args[@]}" -filter_complex "$fc" -map "[v]" -map "[a]" -c:v libx264 -preset fast -crf 21 -maxrate 2600k -bufsize 7800k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart "$OUT"
ls -la "$OUT"; ffprobe -v error -show_entries format=duration,size "$OUT"
