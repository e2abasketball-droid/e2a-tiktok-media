#!/bin/bash
# V2: regenerate edit props (+ QC episode files) for hook modes A, B, C. Usage: _props.sh [words-dir]
cd "$(dirname "$0")/../../../.."
B=tactical/episodes/tsfw/v2/build; mkdir -p $B/qc
WD=${1:-tactical/episodes/tsfw/v2}
for m in A B C; do
  MU=""; [ -f public/tsfw2/music-$m.mp3 ] && MU="--music tsfw2/music-$m.mp3"
  VO=""; [ -f public/tsfw2/mix-$m.wav ] && VO="--voice tsfw2/mix-$m.wav"
  python3 tactical/episodes/_gen-tsfw-v2.py --out $B/props-$m.json --mode $m --words $WD/tsfw2-$m.words.json $MU $VO > $B/meta-$m.json || exit 1
  python3 tactical/episodes/_gen-tsfw-v2.py --out $B/props-$m-hook.json --mode $m --words $WD/tsfw2-$m.words.json $MU $VO --hook-only ${HOOK_S:-0} > /dev/null || exit 1
done
python3 - <<'PY'
import json
B="tactical/episodes/tsfw/v2/build"
for m in "ABC":
    ep=dict(json.load(open(f"{B}/props-{m}.json"))["episode"]); ep["plays"]={k:v["id"] for k,v in ep["plays"].items()}
    w=ep.pop("words"); json.dump(ep,open(f"{B}/qc/ep-{m}.json","w")); json.dump(w,open(f"{B}/qc/{ep['id']}.words.json","w"))
PY
echo props ok
