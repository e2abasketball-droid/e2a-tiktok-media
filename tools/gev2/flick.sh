#!/bin/bash
# Flicker test of a look: one second of gev2-spain, still camera, players moving, tier PRODUCTION, then blink.py. Takes the render lock itself.
#   tools/gev2/flick.sh <style> [tactical|hero|top] [bundle dir] [out dir]        exit code 1 = the clip blinks
R=$(cd "$(dirname "$0")/../.." && pwd); S=${1:?style name}; C=${2:-tactical}; B=${3:-/tmp/gev2/bundle/look}; O=${4:-/tmp/gev2/out/look}; F="$O/flick_${S}_$C"
mkdir -p "$O"
python3 - "$R" "$S" "$C" "$F.json" <<'PY' || exit 2
import json, sys
R, S, C, out = sys.argv[1:5]
sys.path.insert(0, R + '/tools/gev2')
from legibility import CAMS
cam = dict(CAMS[C])
if isinstance(cam['target'], dict): cam['target'] = [0.3, 7.6, 1.2]   # a follow camera is not still: hold it where the ball handler is
spec = {'anim': 'gev2/anim/gev2-spain.anim.json', 'play': json.load(open(R + '/template/tactical/plays/gev2-spain.json')), 'style': S, 'tier': 'PRODUCTION', 'fps': 30, 'duration': 1,
        'time': [[0, 2.0], [1, 3.0]], 'camera': [{'at': 0, 'rig': {'type': 'orbit', **cam}}]}
json.dump(spec, open(out, 'w'))
PY
[ -n "$DRY" ] && { echo "spec written: $F.json"; exit 0; }
rm -f "$F.mp4"
(cd "$R/template" && ../tools/gev2/lock.sh node scripts/gev2-clip.mjs "$F.json" "$F.mp4" --serve "$B" 2>&1 | grep -E "frames in|rror")
[ -s "$F.mp4" ] || { echo "no clip: $F.mp4"; exit 2; }
OMP_NUM_THREADS=1 python3 "$R/tools/gev2/blink.py" "$F.mp4" --map "$F.png"
