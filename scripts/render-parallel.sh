#!/usr/bin/env bash
# Render a short in N parallel chunks (default: one per CPU core) and join them with the audio.
# A single render keeps only one core busy (software GL), so this is about N times faster.
# Usage: [DRAFT=1] scripts/render-parallel.sh shorts/<name> [N]   (DRAFT=1: no SSAO / MSAA, 3D drawn at 3/4 size: about 5x faster)
set -euo pipefail
dir=${1%/}; n=${2:-$(nproc)}; name=$(basename "$dir")
fps=$(python3 -c "import json;print(json.load(open('$dir/script.json')).get('fps',30))")
dur=$(python3 -c "import json;print(json.load(open('$dir/build/timeline.json'))['duration'])")
frames=$(python3 -c "print(round($dur*$fps))")
list="$dir/build/parts.txt"; : > "$list"; pids=()
for ((k = 0; k < n; k++)); do
  a=$((frames * k / n)); b=$((frames * (k + 1) / n))
  node scripts/render.mjs "$dir" ${DRAFT:+--draft --glscale ${GLSCALE:-0.75}} --from "$a" --to "$b" > "$dir/build/part$k.log" 2>&1 & pids+=($!)
  echo "file '../$name.part$a.mp4'" >> "$list"
done
fail=0; for p in "${pids[@]}"; do wait "$p" || fail=1; done
[ $fail = 0 ] || { echo "a chunk failed: see $dir/build/part*.log" >&2; exit 1; }
ffmpeg -y -loglevel error -f concat -safe 0 -i "$list" -i "$dir/build/voice.wav" -map 0:v -map 1:a -c:v copy \
  -af apad -t "$dur" -c:a aac -b:a 192k -ar 48000 -movflags +faststart "$dir/$name.mp4"
rm -f "$dir"/"$name".part*.mp4 "$list"
echo "[render] $dir/$name.mp4 ($frames frames)"
# a green-screen clip over the result ("overlayVideo" in script.json), e.g. an explosion over a frozen last frame
python3 scripts/overlay_video.py "$dir"
