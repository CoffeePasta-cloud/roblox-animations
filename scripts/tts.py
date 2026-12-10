"""Generate voice lines with Chatterbox TTS and word-level timings.

Usage: .venv/bin/python scripts/tts.py shorts/<name>/script.json

Writes shorts/<name>/build/line_XX.wav, voice.wav (all lines mixed on the
timeline) and timeline.json (line + word timings) used by the renderer.
Lines whose text/voice settings did not change are reused from cache.
"""
import difflib
import hashlib
import json
import os
import re
import subprocess
import sys
import warnings

warnings.filterwarnings("ignore")
import numpy as np
import soundfile as sf

SR_OUT = 48000


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def trim_silence(wav, sr, thresh_db=-42, pad=0.04):
    win = int(sr * 0.01)
    if len(wav) < win:
        return wav
    frames = len(wav) // win
    rms = np.sqrt(np.mean(wav[: frames * win].reshape(frames, win) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-12)
    loud = np.where(db > thresh_db)[0]
    if len(loud) == 0:
        return wav
    s = max(0, loud[0] * win - int(pad * sr))
    e = min(len(wav), (loud[-1] + 1) * win + int(pad * sr))
    return wav[s:e]


def resample(wav, sr_in, sr_out):
    if sr_in == sr_out:
        return wav
    n = int(round(len(wav) * sr_out / sr_in))
    return np.interp(np.linspace(0, len(wav) - 1, n), np.arange(len(wav)), wav).astype(np.float32)


def voiced_f0(path, max_n=400):
    """Voiced pitch samples (Hz) for pooling per character."""
    import librosa
    y, sr = librosa.load(path, sr=16000, mono=True)
    f, v, _ = librosa.pyin(y, fmin=60, fmax=500, sr=sr, frame_length=1024)
    f = f[v]
    if len(f) > max_n:
        f = f[np.linspace(0, len(f) - 1, max_n).astype(int)]
    return [round(float(x), 1) for x in f]


def align_words(text, wav_path, duration, whisper):
    """Map the script's words to times. Whisper word timestamps where they match,
    character-length interpolation for the rest."""
    words = text.split()
    times = [None] * len(words)
    if whisper is not None:
        segs, _ = whisper.transcribe(wav_path, word_timestamps=True, language="en", beam_size=1)
        hyp = [w for s in segs for w in (s.words or [])]
        a = [norm(w) for w in words]
        b = [norm(w.word) for w in hyp]
        for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
            for k in range(blk.size):
                h = hyp[blk.b + k]
                times[blk.a + k] = (float(h.start), float(h.end))
    # fill gaps proportionally to word length
    weights = [max(2, len(norm(w))) + 1 for w in words]
    i = 0
    while i < len(words):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(words) and times[j] is None:
            j += 1
        t0 = times[i - 1][1] if i > 0 else 0.0
        t1 = times[j][0] if j < len(words) else duration
        tot = sum(weights[i:j])
        t = t0
        for k in range(i, j):
            d = (t1 - t0) * weights[k] / tot
            times[k] = (t, t + d)
            t += d
        i = j
    return [{"w": w, "start": round(s, 3), "end": round(e, 3)} for w, (s, e) in zip(words, times)]


def main():
    script_path = sys.argv[1]
    base = os.path.dirname(os.path.abspath(script_path))
    build = os.path.join(base, "build")
    os.makedirs(build, exist_ok=True)
    script = json.load(open(script_path))
    chars = script.get("characters", {})
    lines = script.get("dialogue", [])

    cache_path = os.path.join(build, "tts_cache.json")
    cache = json.load(open(cache_path)) if os.path.exists(cache_path) else {}

    model = whisper = None
    out_lines, t = [], float(script.get("startDelay", 0.3))
    for i, ln in enumerate(lines):
        voice = {**{"exaggeration": 0.5, "cfg_weight": 0.5, "temperature": 0.8, "seed": 7},
                 **chars.get(ln["char"], {}).get("voice", {}), **ln.get("voice", {})}
        ref = voice.get("ref")
        if ref and not os.path.isabs(ref):
            ref = os.path.join(base, ref)
        pace = {**{"wps": 4.1, "maxTempo": 1.15, "minTempo": 1.0}, **script.get("pace", {}), **ln.get("pace", {})}
        key = hashlib.sha1(json.dumps([ln["text"], voice, pace], sort_keys=True).encode()).hexdigest()
        wav_path = os.path.join(build, f"line_{i:02d}.wav")
        if cache.get(str(i), {}).get("key") == key and os.path.exists(wav_path):
            entry = cache[str(i)]
            if "f0" not in entry:
                entry["f0"] = voiced_f0(wav_path)
                json.dump(cache, open(cache_path, "w"), indent=1)
        else:
            if model is None:
                import torch
                from chatterbox.tts import ChatterboxTTS
                from faster_whisper import WhisperModel
                torch.set_num_threads(os.cpu_count() or 4)
                dev = "cuda" if torch.cuda.is_available() else "cpu"
                print(f"[tts] loading Chatterbox on {dev}", flush=True)
                model = ChatterboxTTS.from_pretrained(device=dev)
                whisper = WhisperModel("base.en", device="cpu", compute_type="int8")
            import torch
            torch.manual_seed(int(voice["seed"]))
            print(f"[tts] line {i}: {ln['text']!r}", flush=True)
            wav = model.generate(ln["text"], audio_prompt_path=ref,
                                 exaggeration=voice["exaggeration"], cfg_weight=voice["cfg_weight"],
                                 temperature=voice["temperature"])
            wav = wav.squeeze(0).cpu().numpy().astype(np.float32)
            wav = trim_silence(resample(wav, model.sr, SR_OUT), SR_OUT)
            wav = wav / max(1e-6, np.abs(wav).max()) * 0.89
            sf.write(wav_path, wav, SR_OUT)
            # speed up to the target narration pace (pitch-preserving), e.g. 4.1 words/sec
            raw_wps = len(ln["text"].split()) / (len(wav) / SR_OUT)
            tempo = min(pace["maxTempo"], max(pace["minTempo"], pace["wps"] / raw_wps)) if pace.get("wps") else 1.0
            if abs(tempo - 1) > 0.01:
                tmp = wav_path + ".tmp.wav"
                subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav_path, "-filter:a", f"atempo={tempo:.4f}", tmp], check=True)
                os.replace(tmp, wav_path)
                wav, _ = sf.read(wav_path, dtype="float32")
            print(f"[tts]   {raw_wps:.2f} -> {raw_wps * tempo:.2f} words/sec (x{tempo:.2f})", flush=True)
            dur = len(wav) / SR_OUT
            entry = {"key": key, "duration": dur, "words": align_words(ln["text"], wav_path, dur, whisper),
                     "f0": voiced_f0(wav_path)}
            cache[str(i)] = entry
            json.dump(cache, open(cache_path, "w"), indent=1)
        start = float(ln["start"]) if "start" in ln else t + (float(ln.get("pause", script.get("pause", 0.2))) if i else 0)
        out_lines.append({"char": ln["char"], "text": ln["text"], "start": round(start, 3),
                          "end": round(start + entry["duration"], 3), "wav": os.path.basename(wav_path),
                          "words": [{**w, "start": round(start + w["start"], 3), "end": round(start + w["end"], 3)}
                                    for w in entry["words"]]})
        t = start + entry["duration"]

    # Pitch: shift each character's lines so their pooled median F0 hits the target
    # (Gneef narrator measured at ~183 Hz). Off unless script.json sets "pitch"; large shifts sound robotic.
    pitch_cfg = {**{"targetHz": 183, "formant": "preserved"}, **(script.get("pitch") or {})}
    by_char = {}
    for i, ln in enumerate(out_lines):
        by_char.setdefault(ln["char"], []).append(i)
    for c, idxs in by_char.items():
        target = chars.get(c, {}).get("voice", {}).get("pitchHz", pitch_cfg["targetHz"])
        pooled = [f for i in idxs for f in (cache[str(i)].get("f0") or [])]
        if not script.get("pitch"):  # opt-in: shifting can sound robotic
            continue
        if pitch_cfg.get("ratio"):   # fixed ratio, e.g. 1.3 (user's pick for a younger, brighter narrator)
            ratio = float(pitch_cfg["ratio"])
        elif not target or len(pooled) < 20:
            continue
        else:
            ratio = float(target) / float(np.median(pooled))
        print(f"[tts] pitch {c}: {np.median(pooled):.0f} Hz -> {target} Hz (x{ratio:.3f})", flush=True)
        for i in idxs:
            src = os.path.join(build, out_lines[i]["wav"])
            dst = src.replace(".wav", ".pitched.wav")
            sr = sf.info(src).samplerate
            # "resample": play faster (pitch and voice shape both up), then WSOLA back to the same length. Clean on speech
            # (measured HNR 12.4 dB vs 7.5 for rubberband at x1.3) and word timings stay valid. "rubberband": formants kept.
            af = (f"asetrate={sr}*{ratio:.4f},aresample={sr},atempo={1 / ratio:.5f}" if pitch_cfg.get("method") == "resample"
                  else f"rubberband=pitch={ratio:.4f}:formant={pitch_cfg['formant']}:pitchq=quality")
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-filter:a", af, dst], check=True)
            out_lines[i]["wav"] = os.path.basename(dst)

    duration = script.get("duration") or round(t + float(script.get("tail", 0.8)), 3)
    mix = np.zeros(int(duration * SR_OUT) + 1, np.float32)
    for ln in out_lines:
        w, _ = sf.read(os.path.join(build, ln["wav"]), dtype="float32")
        s = int(ln["start"] * SR_OUT)
        w = w[: max(0, len(mix) - s)]
        mix[s: s + len(w)] += w
    sf.write(os.path.join(build, "voice.wav"), np.clip(mix, -1, 1), SR_OUT)
    json.dump({"duration": duration, "lines": out_lines}, open(os.path.join(build, "timeline.json"), "w"), indent=1)
    print(f"[tts] timeline: {len(out_lines)} lines, {duration:.2f}s", flush=True)
    # captions file to upload with the short (YouTube: set the video language, then add this .srt): helps YouTube know what it's about
    ts = lambda x: "%02d:%02d:%02d,%03d" % (x // 3600, x % 3600 // 60, x % 60, round(x * 1000) % 1000)
    srt = os.path.join(os.path.dirname(build), os.path.basename(os.path.dirname(build)) + ".srt")
    with open(srt, "w") as f:
        for k, ln in enumerate(out_lines, 1):
            f.write(f"{k}\n{ts(ln['start'])} --> {ts(ln['end'])}\n{ln['text']}\n\n")
    print(f"[tts] captions: {srt}", flush=True)
    if duration > 60:
        print(f"[tts] WARNING: {duration:.0f}s is longer than the 35-60 s that viral shorts use. Cut lines that don't move the story.", flush=True)


if __name__ == "__main__":
    main()
