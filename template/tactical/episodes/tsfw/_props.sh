#!/bin/bash
# regenerate edit props (+ QC episode files) for modes A and B. Usage: _props.sh [--music-dir]
cd "$(dirname "$0")/../../.."
B=tactical/episodes/tsfw/build; mkdir -p $B/qc
for m in A B; do
  MU=""; [ -f public/tsfw/music-$m.mp3 ] && MU="--music tsfw/music-$m.mp3"
  VO=""; [ -f public/tsfw/mix-$m.wav ] && VO="--voice tsfw/mix-$m.wav"
  python3 tactical/episodes/_gen-tsfw.py --out $B/props-$m.json --mode $m $MU $VO > $B/meta-$m.json || exit 1
done
python3 - <<'PY'
import json
B="tactical/episodes/tsfw/build"
for m in "AB":
    ep=dict(json.load(open(f"{B}/props-{m}.json"))["episode"]); ep["plays"]={k:v["id"] for k,v in ep["plays"].items()}
    w=ep.pop("words"); json.dump(ep,open(f"{B}/qc/ep-{m}.json","w")); json.dump(w,open(f"{B}/qc/{ep['id']}.words.json","w"))
PY
echo props ok
