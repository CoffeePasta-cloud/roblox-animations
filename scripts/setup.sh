#!/usr/bin/env bash
# One-time setup: node deps + Python 3.11 venv with Chatterbox TTS and faster-whisper (word timings).
set -euo pipefail
cd "$(dirname "$0")/.."
npm install
PY=$(command -v python3.11 || command -v python3.12 || command -v python3)
if command -v uv >/dev/null; then
  [ -d .venv ] || uv venv -q -p "$PY" .venv
  VIRTUAL_ENV=$PWD/.venv uv pip install -q chatterbox-tts faster-whisper librosa scikit-image "setuptools<81"
else
  [ -d .venv ] || "$PY" -m venv .venv
  .venv/bin/pip install -q chatterbox-tts faster-whisper librosa scikit-image "setuptools<81"
fi
.venv/bin/python -c "import chatterbox, faster_whisper, librosa; print('TTS ready')"
