#!/usr/bin/env bash
# research9: render the Remotion-package test from a THROWAWAY dir (packages never enter template/package.json).
# usage: bash tools/lab/research9/run_remotion_pkgs.sh [scratch=/tmp/lab/research9] [out=/tmp/lab/research9/rmt_out]
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../../.." && pwd)"; S="${1:-/tmp/lab/research9}"; OUT="${2:-$S/rmt_out}"
JS="$S/js"; T="$REPO/template/node_modules"
if [ ! -d "$JS/node_modules/@remotion/transitions" ]; then
  mkdir -p "$JS" && cd "$JS" && echo '{"name":"r9","private":true}' > package.json
  npm i --ignore-scripts --no-audit --no-fund @remotion/transitions@4.0.539 @remotion/noise@4.0.539 @remotion/shapes@4.0.539 \
    @remotion/layout-utils@4.0.539 @remotion/motion-blur@4.0.539 @dimforge/rapier3d-compat@0.21.0 cannon-es@0.20.0
fi
# one React / remotion / three instance: link the template's copies
cd "$JS/node_modules"; for p in remotion react react-dom three @remotion/three @react-three; do rm -rf "$p"; ln -s "$(readlink -f "$T/$p")" "$p"; done
mkdir -p "$JS/src" "$OUT"; cp "$REPO/tools/lab/research9/remotion_pkgs/R9Pkgs.tsx" "$JS/src/entry.tsx"
BR=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
cd "$REPO/template"
R() { flock /tmp/lab/render.lock npx remotion "$@" --gl=swangle --concurrency=2 --timeout=240000 --browser-executable=$BR --log=error; }
B="$S/rmt_bundle"; rm -rf "$B"; npx remotion bundle "$JS/src/entry.tsx" --out-dir "$B" --log=error >/dev/null
for fr in 20 46 60 95 120; do R still "$B" R9Pkgs "$OUT/pkgs_f$fr.png" --frame=$fr; done
TM() { local l="$1"; shift; local t0=$(date +%s.%N); "$@"; echo "$l $(echo "$(date +%s.%N) - $t0" | bc) s" | tee -a "$OUT/timings.txt"; }
: > "$OUT/timings.txt"
TM "2D clip R9Pkgs 132 frames 1080x1920" R render "$B" R9Pkgs "$OUT/R9Pkgs.mp4" --crf=24
for s in 1 6; do TM "3D R9Blur3D samples=$s 20 frames 540x960" R render "$B" R9Blur3D "$OUT/blur3d_s$s.mp4" --props="{\"samples\":$s}"
  R still "$B" R9Blur3D "$OUT/blur3d_s${s}_f10.png" --frame=10 --props="{\"samples\":$s}"; done
rm -rf "$B"
