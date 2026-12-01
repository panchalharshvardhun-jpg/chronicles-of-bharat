#!/usr/bin/env bash
# One-time setup in a fresh session. Run from the repo root:  bash setup.sh
set -e
cd "$(dirname "$0")"
pip install --break-system-packages -q kokoro-onnx soundfile scipy shapely pycairo numpy pillow 2>&1 | tail -2 || true
mkdir -p models ~/.fonts
[ -f models/kokoro-v1.0.onnx ] || curl -sL -o models/kokoro-v1.0.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
[ -f models/voices-v1.0.bin ]  || curl -sL -o models/voices-v1.0.bin  https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
cp assets/fonts/*.ttf ~/.fonts/ && fc-cache -f >/dev/null 2>&1 || true
which ffmpeg >/dev/null || (apt-get install -y -q ffmpeg >/dev/null 2>&1 || true)
python3 -c "import kokoro_onnx, cairo, shapely, scipy; print('setup ok')"
ls -la models
