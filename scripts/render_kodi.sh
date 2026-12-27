#!/usr/bin/env bash
# Start the Flathub Kodi build under Xvfb with skin.bingie and capture screenshots and kodi.log.
# Used by .github/workflows/render.yml; needs flatpak + tv.kodi.Kodi, Xvfb, ImageMagick and python3.
#
#   OUT=<artifact dir> KODI_DATA=<special://home> scripts/render_kodi.sh <skin zip>
#
# Register packages in Estuary, complete Bingie's first-run screens, then restart Kodi to
# check persistence. This script is only for disposable profiles on isolated Xvfb displays.
set -euo pipefail

ZIP=${1:?skin zip}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${OUT:?artifact directory}
KODI_DATA=${KODI_DATA:-$HOME/.var/app/tv.kodi.Kodi/data}   # XDG_DATA_HOME inside the Flathub sandbox
APP=${KODI_FLATPAK:-tv.kodi.Kodi}
export DISPLAY=${DISPLAY:-:99}
HELPER=(python3 "$ROOT/scripts/kodi_render.py")
KODI_PID=
XVFB_PID=
RENDER_RUNTIME=

cleanup() {
  if [ -n "$KODI_PID" ] && kill -0 "$KODI_PID" 2>/dev/null; then
    kill "$KODI_PID" 2>/dev/null || true
  fi
  if [ -n "$XVFB_PID" ]; then
    kill "$XVFB_PID" 2>/dev/null || true
    wait "$XVFB_PID" 2>/dev/null || true
  fi
  if [[ -n "$RENDER_RUNTIME" ]]; then
    pulseaudio --kill || true
  fi
}

log() { echo "[render $(date +%H:%M:%S)] $*"; }

start_xvfb() {
  if xdpyinfo -display "$DISPLAY" >/dev/null 2>&1; then log "Display already in use"; exit 1; fi
  Xvfb "$DISPLAY" -screen 0 1920x1080x24 -nolisten tcp +extension GLX >"$OUT/xvfb.log" 2>&1 &
  XVFB_PID=$!
  for _ in $(seq 30); do xdpyinfo -display "$DISPLAY" >/dev/null 2>&1 && return; sleep 1; done
  log "Xvfb did not start"; exit 1
}

start_kodi() {  # $1 = phase name; Kodi's own stdout/stderr go to the artifact
  local runner=()
  command -v dbus-run-session >/dev/null && runner=(dbus-run-session --)
  "${runner[@]}" flatpak run --user --branch="${KODI_BRANCH:-beta}" --env=LIBGL_ALWAYS_SOFTWARE=1 --env=DISPLAY="$DISPLAY" \
    "$APP" --windowing=x11 >"$OUT/$1-stdout.log" 2>&1 &
  KODI_PID=$!
  log "$1: Kodi started (pid $KODI_PID)"
}

stop_kodi() {  # $1 = phase name; polite quit, then kill, then keep its log
  "${HELPER[@]}" rpc quit || true
  for _ in $(seq 60); do kill -0 "$KODI_PID" 2>/dev/null || break; sleep 1; done
  if kill -0 "$KODI_PID" 2>/dev/null; then
    log "$1: Kodi did not quit; killing it"
    kill "$KODI_PID" 2>/dev/null || true
    sleep 3
    kill -KILL "$KODI_PID" 2>/dev/null || true
  fi
  wait "$KODI_PID" 2>/dev/null || true
  KODI_PID=
  cp "$KODI_DATA/temp/kodi.log" "$OUT/$1-kodi.log" 2>/dev/null || log "$1: no kodi.log in $KODI_DATA/temp"
}

if [[ -e "$KODI_DATA/userdata" || -e "$KODI_DATA/addons" ]]; then
  log "The render test edits widgets. Use an empty, disposable Kodi data directory."
  exit 1
fi
mkdir -p "$OUT" "$KODI_DATA"
touch "$KODI_DATA/.bingie-render"
if [[ -n "${2:-}" ]]; then
  mv "$2" "$KODI_DATA/addons"
else
  "${HELPER[@]}" deps --locked --dest "$KODI_DATA/addons" --manifest "$OUT/dependencies.json"
fi
VERIFY=(python3 -u "$ROOT/scripts/verify_kodi.py")
trap cleanup EXIT
if [[ -n "${2:-}" ]]; then
  # Keep the test sink and PulseAudio daemon separate from any user session.
  RENDER_RUNTIME=$(mktemp -d)
  export XDG_RUNTIME_DIR="$RENDER_RUNTIME"
  pulseaudio --start --exit-idle-time=-1 --load="module-null-sink sink_name=render"
fi
start_xvfb
python3 -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$ZIP" "$KODI_DATA/addons"
"${HELPER[@]}" profile --first-run --data "$KODI_DATA"
mapfile -t ADDONS < <(python3 -c 'import json, sys; print("\n".join(json.load(open(sys.argv[1]))))' "$OUT/dependencies.json")

start_kodi phase1
"${HELPER[@]}" rpc wait --timeout 180 || { stop_kodi phase1; exit 1; }
"${HELPER[@]}" rpc enable "${ADDONS[@]}" skin.bingie || { stop_kodi phase1; exit 1; }
stop_kodi phase1
"${VERIFY[@]}" prepare "$KODI_DATA" "$OUT"
"${HELPER[@]}" set-skin --data "$KODI_DATA" --skin skin.bingie

test_session() {
  local phase="$1" scenario="$2" rc=0
  start_kodi "$phase"
  if "${HELPER[@]}" rpc wait --timeout 180 && "${HELPER[@]}" rpc skin skin.bingie; then
    "${VERIFY[@]}" "$scenario" "$KODI_DATA" "$OUT" || rc=1
  else
    rc=1
  fi
  stop_kodi "$phase"
  return "$rc"
}
test_session phase2 exercise
test_session phase3 restart
