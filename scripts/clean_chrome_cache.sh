#!/usr/bin/env bash
set -eu
PORT=${PORT:-9340}
PROFILE_DIR=${PROFILE_DIR:-$HOME/.ozon-seller/profiles/smoke}
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PID=$(lsof -ti tcp:$PORT || true)
[ -n "$PID" ] && kill $PID && sleep 4

cd "$PROFILE_DIR"
rm -rf Default/Cache Default/"Code Cache" Default/GPUCache GraphiteDawnCache \
       component_crx_cache optimization_guide_model_store WasmTtsEngine \
       "Safe Browsing" CertificateRevocation segmentation_platform Default/"Service Worker"

du -sh "$PROFILE_DIR"

nohup "$CHROME" --remote-debugging-port=$PORT --user-data-dir="$PROFILE_DIR" \
  --no-first-run --no-default-browser-check --restore-last-session=false \
  --disk-cache-size=52428800 --media-cache-size=1048576 \
  --disable-features=OptimizationGuideModelDownloading,Translate \
  --remote-allow-origins='*' >/tmp/chrome$PORT.log 2>&1 &
sleep 5
curl -s -m 2 http://127.0.0.1:$PORT/json/version | grep -o '"Chrome[^,]*'
