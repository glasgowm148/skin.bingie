#!/usr/bin/env bash
# Start the Flathub Kodi build under Xvfb with skin.bingie and capture screenshots and kodi.log.
# See .github/workflows/render.yml for installation and package staging.
#
#   OUT=<artifact dir> scripts/render_kodi.sh <skin zip> <verified packages>
#
# Register packages in Estuary, complete Bingie's first-run screens, then restart Kodi to
# check persistence. This script is only for disposable profiles on isolated Xvfb displays.
set -euo pipefail

ZIP=${1:?skin zip}
ROOT=$(cd "$(dirname "$0")/.." && pwd)
OUT=${OUT:?artifact directory}
APP=tv.kodi.Kodi
PROFILE_DIR="$HOME/.var/app/$APP/data"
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
  cp "$PROFILE_DIR/temp/kodi.log" "$OUT/$1-kodi.log" 2>/dev/null || log "$1: no kodi.log in $PROFILE_DIR/temp"
}

# Flatpak chooses the profile itself. An alternate helper path does not isolate a running Kodi.
if [[ "${KODI_DATA:-$PROFILE_DIR}" != "$PROFILE_DIR" || -e "$PROFILE_DIR/userdata" || -e "$PROFILE_DIR/addons" ]]; then
  log "The render test edits widgets. Use an empty, disposable Kodi data directory."
  exit 1
fi
if [[ ! -r /proc/net/dev || $(awk -F: 'NR>2 {gsub(/ /,"",$1); print $1}' /proc/net/dev) != lo ]]; then
  log "Run this test in an isolated Linux network namespace with loopback only."
  exit 1
fi
[[ -d "${2:?verified packages}" && -s "$OUT/dependencies.json" && -f "$ZIP" ]]
mkdir -p "$PROFILE_DIR"
touch "$PROFILE_DIR/.bingie-render"
mv "$2" "$PROFILE_DIR/addons"
VERIFY=(python3 -u "$ROOT/scripts/verify_kodi.py")
trap cleanup EXIT
# Keep the test sink and PulseAudio daemon separate from any user session.
RENDER_RUNTIME=$(mktemp -d)
export XDG_RUNTIME_DIR="$RENDER_RUNTIME"
pulseaudio --start --exit-idle-time=-1 --load="module-null-sink sink_name=render"
start_xvfb
python3 -c 'import sys, zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$ZIP" "$PROFILE_DIR/addons"
"${HELPER[@]}" profile --first-run --data "$PROFILE_DIR"
mapfile -t ADDONS < <(python3 -c 'import json, sys; print("\n".join(json.load(open(sys.argv[1]))))' "$OUT/dependencies.json")

start_kodi phase1
"${HELPER[@]}" rpc wait --timeout 180 || { stop_kodi phase1; exit 1; }
"${HELPER[@]}" rpc enable "${ADDONS[@]}" skin.bingie || { stop_kodi phase1; exit 1; }
stop_kodi phase1
"${VERIFY[@]}" prepare "$PROFILE_DIR" "$OUT"
"${HELPER[@]}" set-skin --data "$PROFILE_DIR" --skin skin.bingie

test_session() {
  local phase="$1" scenario="$2" rc=0
  start_kodi "$phase"
  if "${HELPER[@]}" rpc wait --timeout 180 && "${HELPER[@]}" rpc skin skin.bingie; then
    "${VERIFY[@]}" "$scenario" "$PROFILE_DIR" "$OUT" || rc=1
  else
    rc=1
  fi
  stop_kodi "$phase"
  return "$rc"
}
test_session phase2 exercise
test_session phase3 restart

# Kodi has stopped. Save the test edit and replace it with a damaged file in this
# disposable profile. A normal launch must back it up and restore the default rows.
MENU="$PROFILE_DIR/userdata/addon_data/script.skinshortcuts/skin.bingie.userdata.json"
[[ -s "$MENU" && ! -e "$MENU.bak" && ! -e "$MENU.test-original" ]]
mv "$MENU" "$MENU.test-original"
printf '{broken' > "$MENU"
test_session phase4 recovery
