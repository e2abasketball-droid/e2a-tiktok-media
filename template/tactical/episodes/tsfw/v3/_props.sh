#!/bin/bash
# V3: regenerate edit props (+ QC episode files) for hook modes A, B. Usage: _props.sh [words-dir]
cd "$(dirname "$0")/../../../.."
B=tactical/episodes/tsfw/v3/build; mkdir -p $B/qc
WD=${1:-tactical/episodes/tsfw/v3}
for m in A B; do
  MU=""; [ -f public/tsfw3/music-$m.mp3 ] && MU="--music tsfw3/music-$m.mp3"
  VO=""; [ -f public/tsfw3/mix-$m.wav ] && VO="--voice tsfw3/mix-$m.wav"
  python3 tactical/episodes/_gen-tsfw-v3.py --out $B/props-$m.json --mode $m --words $WD/tsfw3-$m.words.json $MU $VO > $B/meta-$m.json || exit 1
done
python3 - <<'PY'
import json
B="tactical/episodes/tsfw/v3/build"
for m in "AB":
    ep=dict(json.load(open(f"{B}/props-{m}.json"))["episode"]); ep["plays"]={k:v["id"] for k,v in ep["plays"].items()}
    w=ep.pop("words"); json.dump(ep,open(f"{B}/qc/ep-{m}.json","w")); json.dump(w,open(f"{B}/qc/{ep['id']}.words.json","w"))
PY
echo props ok
