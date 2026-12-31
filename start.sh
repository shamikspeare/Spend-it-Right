#!/usr/bin/env bash
# Starts the co-pilot (port 8000) and the chat page (port 3000). Ctrl+C stops both.
set -e
cd "$(dirname "$0")"
[ -f .env ] || { cp .env.example .env; echo "Made .env. Put your Groq key in it to switch the language model on."; }
[ -x .venv/bin/python ] || python3 -m venv .venv
if ! .venv/bin/python -c "import fastapi,uvicorn,lightgbm,pandas,pyarrow,sklearn,requests" 2>/dev/null; then
  echo "Installing the Python parts (first time only)..."
  # torch and sentence-transformers are large and the chat does not need them
  grep -vE '^(torch|sentence-transformers)==' backend/requirements.txt | .venv/bin/pip install -q -r /dev/stdin
fi
page=frontend/web
# install the first time, and again when the list of parts changed
[ $page/node_modules/.package-lock.json -nt $page/package.json ] || (echo "Installing the parts of the page..."; cd $page && npm install --no-fund --no-audit && touch node_modules/.package-lock.json)
export NEXT_TELEMETRY_DISABLED=1
# build the page again only when one of its files changed
built=$page/.next/BUILD_ID
if [ ! -f $built ] || [ -n "$(find $page/app $page/components $page/lib $page/next.config.ts $page/package.json -type f -newer $built)" ]; then
  echo "Building the page..."
  (cd $page && npm run build)
fi
trap 'kill $(jobs -p) 2>/dev/null' EXIT
(cd backend && exec ../.venv/bin/python -m uvicorn app.api.server:app --port 8000) &
api=$!
echo "Loading the models..."
until .venv/bin/python -c "import urllib.request as u;u.build_opener(u.ProxyHandler({})).open('http://127.0.0.1:8000/api/health',timeout=2)" 2>/dev/null; do
  kill -0 $api 2>/dev/null || { echo "The co-pilot did not start. The reason is above."; exit 1; }
  sleep 1
done
(cd $page && exec node node_modules/next/dist/bin/next start --port 3000) &
echo "Ready: open http://localhost:3000"
wait -n
