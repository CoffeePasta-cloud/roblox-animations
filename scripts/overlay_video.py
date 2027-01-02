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
Or "overlayVideo": {"file": "clip.mp4", "insert": true, "start": 23.6, "sound": "build/voice.wav"}: no green screen, the clip (1080x1920) is
  cut in at "start" and the short goes on after it; "sound" is the whole soundtrack, already as long as both together;
  optional "append": "end.mp4" = another clip (1080x1920) after the end of the short.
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
W, H = 1080, 1920
start = float(O["start"])
if O.get("insert"):                                                # a cutaway: the short up to "start", the whole clip, the rest of the short
    nf = round(start * fps); snd = os.path.join(d, O["sound"]); out = vid + ".tmp.mp4"; end = O.get("append")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", clip, "-i", snd, *(["-i", os.path.join(d, end)] if end else []), "-filter_complex",
                    f"[0:v]split[p][q];[p]trim=end_frame={nf},setpts=PTS-STARTPTS[x];[q]trim=start_frame={nf},setpts=PTS-STARTPTS[z];"
                    f"[1:v]fps={fps},scale={W}:{H},setsar=1,setpts=PTS-STARTPTS[y];[x]setsar=1[x1];[z]setsar=1[z1];"
                    + (f"[3:v]fps={fps},scale={W}:{H},setsar=1,setpts=PTS-STARTPTS[e];[x1][y][z1][e]concat=n=4:v=1[v]" if end else "[x1][y][z1]concat=n=3:v=1[v]"),
                    "-map", "[v]", "-map", "2:a", "-r", str(fps), "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out], check=True)
    os.replace(vid, os.path.join(d, "build", name + "_without_clip.mp4")); os.replace(out, vid)
    print(f"[overlay] {O['file']} inserted at {start:g}s -> {vid}"); sys.exit(0)
a, b = float(O.get("from", 0)), float(O["to"])
L = b - a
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
