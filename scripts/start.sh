#!/bin/sh
set -e
cd "$(dirname "$0")/.."
if [ -f .env ]; then set -a; . ./.env; set +a; fi
case "${1:-}" in
  --synthetic-prototype)
    export VISION_SYNTHETIC_MODELS=true VISION_PROVIDER=inprocess
    .venv/bin/python -c 'from apps.vision.pipeline import ready, MODEL_DIR; from apps.vision.synthetic import artifact; assert ready() and artifact(MODEL_DIR), "Prepare OCR and run scripts/ml/build_synthetic_prototype.py first; see README"'
    ;;
  "") ;;
  *) echo "Usage: ./scripts/start.sh [--synthetic-prototype]" >&2; exit 2 ;;
esac
.venv/bin/uvicorn apps.api.app.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!
trap 'kill "$API_PID" 2>/dev/null || true' EXIT INT TERM
sleep 1
if ! kill -0 "$API_PID" 2>/dev/null; then
  echo "Backend could not start. Check that port 8000 is available." >&2
  exit 1
fi
node node_modules/vite/bin/vite.js --host "${WEB_HOST:-127.0.0.1}" --port "${WEB_PORT:-5173}"
