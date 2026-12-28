#!/bin/bash
# Part 1 up to the black behind the clock (its first 909 frames) + part 2 (ballroom/), faded into part 3 (now/) where both stand in the same pose, the song unbroken under all -> mom-dad-backstory-full.mp4
set -e; cd "$(dirname "$0")"
read -r AT D END <<< "$(python3 -c "
import json
d = lambda p: json.load(open(p + '/build/timeline.json'))['duration']
t3 = round((0.0425 + 0.4875 * 65) * 60) / 60; e2 = 909 / 60 + d('ballroom'); print(t3, round(e2 - t3, 5), t3 + d('now'))")"
ffmpeg -y -loglevel error -i mom-dad-backstory.mp4 -i ballroom/ballroom.mp4 -i now/now.mp4 -i song.mp3 -filter_complex "[0:v]trim=end_frame=909,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[2:v]setpts=PTS-STARTPTS,fps=60,settb=1/60[c];[a][b]concat=n=2:v=1,fps=60,settb=1/60[ab];[ab][c]xfade=transition=fade:duration=$D:offset=$AT,fade=t=out:st=$(python3 -c "print($END-0.2)"):d=0.2[v];[3:a]atrim=end=$END,afade=t=out:st=$(python3 -c "print($END-0.8)"):d=0.8[s]" \
  -map "[v]" -map "[s]" -r 60 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart mom-dad-backstory-full.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height -of csv mom-dad-backstory-full.mp4
