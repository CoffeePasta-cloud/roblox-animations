#!/usr/bin/env bash
# Render a short in N parallel chunks (default: one per CPU core) and join them with the audio.
# A single render keeps only one core busy (software GL), so this is about N times faster.
# Usage: scripts/render-parallel.sh shorts/<name> [N]
set -euo pipefail
dir=${1%/}; n=${2:-$(nproc)}; name=$(basename "$dir")
fps=$(python3 -c "import json;print(json.load(open('$dir/script.json')).get('fps',30))")
dur=$(python3 -c "import json;print(json.load(open('$dir/build/timeline.json'))['duration'])")
frames=$(python3 -c "print(round($dur*$fps))")
# chunks of about equal work, not equal length: a frame with true motion blur ("blurAt") is drawn once per sample
cuts=($(python3 - "$dir/script.json" "$frames" "$fps" "$n" <<'PY'
import json, sys
s, F, fps, n = json.load(open(sys.argv[1])), int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); w = [1.0] * F
for m in s.get("blurAt") or []:
    if all(isinstance(v, (int, float)) for v in m["t"]):
        for i in range(max(0, int(m["t"][0] * fps)), min(F, int(m["t"][1] * fps) + 2)):
            if m["t"][0] <= i / fps <= m["t"][1]:
                w[i] = max(w[i], m.get("samples", 8))
c, k, out = 0.0, 1, [0]
for i, v in enumerate(w):
    c += v
    while k < n and c >= sum(w) * k / n:
        out.append(i + 1); k += 1
print(*out[:n], F)
PY
))
list="$dir/build/parts.txt"; : > "$list"; pids=()
for ((k = 0; k < n; k++)); do
  a=${cuts[k]}; b=${cuts[k + 1]}; [ "$a" -lt "$b" ] || continue
  node scripts/render.mjs "$dir" --from "$a" --to "$b" > "$dir/build/part$k.log" 2>&1 & pids+=($!)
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
