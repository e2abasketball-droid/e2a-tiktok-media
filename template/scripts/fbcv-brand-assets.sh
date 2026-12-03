#!/usr/bin/env bash
# FBCV pilot (2026-12-03): copy the official FBCV logo rasters (private demo material, NOT in git) into
# public/brand/fbcv/. Sources: fbcv.es public files, saved in the private project folder.
#   fbcv_symbol_white.png  = logo-login.png (white symbol on flat #0085BB) with the flat blue made transparent
#                            (alpha = position on the blue->white axis; shape and colour untouched), cropped to its box
#   fbcv_lockup_white.png  = logo-fbcv.png (198 x 70, white FBCV lockup), unchanged
set -euo pipefail
SRC=${FBCV_BRAND_DIR:-/mnt/project-files/fbcv-pilot/internal}
DST=$(dirname "$0")/../public/brand/fbcv
mkdir -p "$DST"
cp "$SRC/brand-derived/fbcv_symbol_white.png" "$DST/fbcv_symbol_white.png"
cp "$SRC/brand-sources/fbcv_logo_lockup_white_198.png" "$DST/fbcv_lockup_white.png"
ls -la "$DST"
