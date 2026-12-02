#!/bin/bash
# regenerate edit props (+ QC episode files) for modes A and C. Usage: _props.sh [--music-dir]
cd "$(dirname "$0")/../../.."
B=tactical/episodes/dpin/build; mkdir -p $B/qc
for m in A C T; do
  MU=""; [ -f public/dpin/music-$m.mp3 ] && MU="--music dpin/music-$m.mp3"
  VO=""; [ -f public/dpin/mix-$m.wav ] && VO="--voice dpin/mix-$m.wav"
  python3 tactical/episodes/_gen-dpin.py --out $B/props-$m.json --mode $m $MU $VO > $B/meta-$m.json || exit 1
done
python3 - <<'PY'
import json
B="tactical/episodes/dpin/build"
for m in "ACT":
    ep=dict(json.load(open(f"{B}/props-{m}.json"))["episode"]); ep["plays"]={k:v["id"] for k,v in ep["plays"].items()}
    w=ep.pop("words"); json.dump(ep,open(f"{B}/qc/ep-{m}.json","w")); json.dump(w,open(f"{B}/qc/{ep['id']}.words.json","w"))
PY
echo props ok
