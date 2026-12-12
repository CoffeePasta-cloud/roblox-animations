"""Music for skit shorts: beat times + the final audio mix.

Usage: .venv/bin/python scripts/music.py shorts/<name>/script.json

script.json: "music": "song.mp3" (relative to the short's folder), optional "musicStart" (seconds into the song),
"bpm" (a hint when the tracker picks half or double time), "musicVolume" (default 1.0 alone, 0.35 under voice lines),
"duration" (else the song's length from musicStart, at most 60 s).
Reads build/timeline.json + build/voice.wav from tts.py when the short has voiced lines; otherwise starts an empty
timeline. Adds "beats" (seconds) to timeline.json, which the renderer cuts on, and writes the mix to build/voice.wav.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
import librosa

SR = 48000


def main():
    path = sys.argv[1]
    script = json.load(open(path))
    base = os.path.dirname(os.path.abspath(path))
    build = os.path.join(base, "build")
    os.makedirs(build, exist_ok=True)
    tl_path, voice_path = os.path.join(build, "timeline.json"), os.path.join(build, "voice.wav")
    voiced = any(d.get("text") and not d.get("silent") for d in script.get("dialogue", []))
    start = float(script.get("musicStart", 0))
    y, _ = librosa.load(os.path.join(base, script["music"]), sr=SR, mono=True, offset=start)
    if voiced and os.path.exists(tl_path):
        tl = json.load(open(tl_path))
        voice, _ = sf.read(voice_path, dtype="float32")
        if voice.ndim > 1:
            voice = voice.mean(axis=1)
    else:
        tl, voice = {"duration": 0, "lines": []}, np.zeros(0, np.float32)
    duration = float(script.get("duration") or (tl["duration"] if voiced else min(60.0, len(y) / SR)))
    y = y[: int(duration * SR)]
    # beats: librosa's tracker on a 22 kHz copy; a "bpm" hint keeps it from locking to half or double time
    y22 = librosa.resample(y, orig_sr=SR, target_sr=22050)
    kw = {"start_bpm": float(script["bpm"])} if script.get("bpm") else {}
    tempo, frames = librosa.beat.beat_track(y=y22, sr=22050, **kw)
    beats = [round(float(b), 3) for b in librosa.frames_to_time(frames, sr=22050)]
    tempo = float(np.atleast_1d(tempo)[0])
    print(f"[music] {tempo:.1f} BPM, {len(beats)} beats over {duration:.1f}s", flush=True)
    vol = float(script.get("musicVolume", 0.35 if voiced else 1.0))
    n = int(duration * SR) + 1
    mix = np.zeros(n, np.float32)
    mix[: len(y)] += vol * y[:n]
    mix[: len(voice)] += voice[:n]
    peak = float(np.max(np.abs(mix))) or 1.0
    if peak > 0.98:
        mix *= 0.98 / peak
    fade = int(0.25 * SR)  # short fade-out so the loop restarts cleanly
    mix[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    sf.write(voice_path, mix, SR)
    tl.update({"duration": round(duration, 3), "beats": beats, "bpm": round(tempo, 1)})
    json.dump(tl, open(tl_path, "w"), indent=1)
    print(f"[music] mix -> {voice_path}", flush=True)


if __name__ == "__main__":
    main()
