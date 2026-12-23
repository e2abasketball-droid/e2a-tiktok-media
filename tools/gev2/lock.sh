#!/bin/bash
# Serialise CPU-heavy work (browser renders, Cycles, cloth simulation) between parallel workers on the same machine, and use the
# fast software rasteriser for WebGL (Mesa lavapipe: 2-3x faster than SwiftShader here, same picture within 0.1 %).
#   tools/gev2/lock.sh <command ...>          GEV2_LOCK=<file> = a second queue of its own (small stills beside a long film; needs about 4 GB more memory)
mkdir -p /tmp/gev2
export CHROMIUM_WEBGL_RENDERER="${CHROMIUM_WEBGL_RENDERER_OVERRIDE:-lavapipe-patched}" CHROMIUM_LAVAPIPE_THREADS="${CHROMIUM_LAVAPIPE_THREADS:-4}"
exec flock -o "${GEV2_LOCK:-/tmp/gev2/render.lock}" "$@"      # -o: a render that outlives its timeout must not keep the lock
