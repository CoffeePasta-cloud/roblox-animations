#!/usr/bin/env python3
"""Play a green-screen video over a rendered short, after rendering.

script.json: "overlayVideo": {"file": "explosion.mp4", "from": 0, "to": 7.5, "start": 20.6, "freeze": true,
                              "key": "#55C507", "fit": "cover", "similarity": 0.08, "blend": 0.04}
  file      the clip, relative to the short's folder
  from/to   the part of the clip to play (s)
  start     when it starts in the short (s); with "freeze" the short's frame at that moment holds still under it
            (render the short only up to "start") and the video grows by the clip's length
  key       the green-screen colour, keyed out (plus green spill removed)
  fit       "cover" fills the whole 1080x1920 frame (cropping the sides), "contain" fits inside it
The short's own audio is kept (padded with silence); the clip's audio, if any, is mixed in at "start".
Usage: python3 scripts/overlay_video.py shorts/<name>   (render-parallel.sh runs it when the key is present)
"""
import json, os, subprocess, sys

d = sys.argv[1].rstrip("/")
name = os.path.basename(d)
S = json.load(open(os.path.join(d, "script.json")))
O = S.get("overlayVideo")
if not O:
    sys.exit(0)
vid = os.path.join(d, name + ".mp4")
clip = os.path.join(d, O["file"])
fps = S.get("fps", 30)
start, a, b = float(O["start"]), float(O.get("from", 0)), float(O["to"])
L = b - a
W, H = 1080, 1920
key = O.get("key", "#00FF00").lstrip("#")
sim, blend = O.get("similarity", 0.08), O.get("blend", 0.04)   # higher eats bright yellow fire
fit = ("scale=-2:%d,crop=%d:%d" % (H, W, H)) if O.get("fit", "cover") == "cover" else \
      ("scale=%d:-2,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=0x%s" % (W, W, H, key))
base = "[0:v]tpad=stop_mode=clone:stop_duration=%.3f[base]" % (L + 0.5) if O.get("freeze") else "[0:v]null[base]"
fg = ("[1:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,fps=%d,%s,format=yuv444p,chromakey=0x%s:%.3f:%.3f,despill=type=green,"
      "format=yuva420p,setpts=PTS+%.3f/TB[fg]" % (a, b, fps, fit, key, sim, blend, start))
total = start + L if O.get("freeze") else float(S.get("duration", start + L))
has_audio = bool(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", clip],
                                capture_output=True, text=True).stdout.strip())
af = ("[1:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS,adelay=%d:all=1[ca];[0:a]apad[sa];[sa][ca]amix=inputs=2:duration=longest:normalize=0[a]"
      % (a, b, int(start * 1000))) if has_audio else "[0:a]apad[a]"
out = vid + ".tmp.mp4"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", clip, "-filter_complex",
                f"{base};{fg};[base][fg]overlay=0:0:eof_action=pass:format=auto[v];{af}",
                "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-r", str(fps), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
os.replace(out, vid)
print(f"[overlay] {O['file']} {a:g}-{b:g}s at {start:g}s -> {vid} ({total:.2f}s)")
