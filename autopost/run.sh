#!/usr/bin/env bash
# Start AutoPost on your Mac: ./run.sh   (then open http://localhost:8000)
set -euo pipefail
cd "$(dirname "$0")"

command -v python3 >/dev/null || { echo "Install Python 3.11+ first (https://www.python.org or: brew install python)"; exit 1; }
command -v ffmpeg >/dev/null || { echo "Install ffmpeg first: brew install ffmpeg"; exit 1; }
[ -f .env ] || { cp .env.example .env; echo "Created .env from .env.example. Fill in your keys (docs/CREDENTIALS.md)."; }

if [ ! -d .venv ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
pip install -q -r backend/requirements.txt

if [ ! -d frontend/dist ]; then
  if command -v npm >/dev/null; then
    (cd frontend && npm install --silent && npm run build --silent)
  else
    echo "npm not found: install Node.js (brew install node) to build the dashboard."; exit 1
  fi
fi

cd backend
exec python -m uvicorn app.main:app --host 127.0.0.1 --port "${PORT:-8000}"
