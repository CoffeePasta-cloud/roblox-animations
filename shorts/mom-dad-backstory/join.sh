#!/bin/bash
# Part 1 up to the black behind the bookcase (its first 909 frames) + part 2 (ballroom/), the song unbroken under both -> mom-dad-backstory-full.mp4
set -e; cd "$(dirname "$0")"; END=$(python3 -c "import json;print(909/60+json.load(open('ballroom/build/timeline.json'))['duration'])")
ffmpeg -y -loglevel error -i mom-dad-backstory.mp4 -i ballroom/ballroom.mp4 -i song.mp3 -filter_complex "[0:v]trim=end_frame=909,setpts=PTS-STARTPTS[a];[1:v]setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1,fade=t=out:st=$(python3 -c "print($END-0.3)"):d=0.3[v];[2:a]atrim=end=$END,afade=t=out:st=$(python3 -c "print($END-0.35)"):d=0.35[s]" \
  -map "[v]" -map "[s]" -r 60 -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart mom-dad-backstory-full.mp4
ffprobe -v error -show_entries stream=codec_type,nb_frames,duration,width,height -of csv mom-dad-backstory-full.mp4
