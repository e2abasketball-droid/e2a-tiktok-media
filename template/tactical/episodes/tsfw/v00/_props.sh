#!/bin/bash
# V00 (corrected V3 master): props + QC episode. Usage: _props.sh
cd "$(dirname "$0")/../../../.."
B=tactical/episodes/tsfw/v00/build; mkdir -p $B/qc public/tsfw00
MU=""; [ -f public/tsfw00/music-A.wav ] && MU="--music tsfw00/music-A.wav"
VO=""; [ -f public/tsfw00/mix-A.wav ] && VO="--voice tsfw00/mix-A.wav"
python3 tactical/episodes/_gen-tsfw-v00.py --out $B/props-A.json --mode A --words tactical/episodes/tsfw/v3/tsfw3-A.words.json $MU $VO > $B/meta-A.json || exit 1
python3 - <<'PY'
import json
B="tactical/episodes/tsfw/v00/build"
ep=dict(json.load(open(f"{B}/props-A.json"))["episode"]); ep["plays"]={k:v["id"] for k,v in ep["plays"].items()}
w=ep.pop("words"); json.dump(ep,open(f"{B}/qc/ep-A.json","w")); json.dump(w,open(f"{B}/qc/ep-A.words.json","w"))
PY
echo props ok
