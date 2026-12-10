#!/bin/bash
# regenerate the four reads, dump what the engine draws (120 fps), run the tactical validator on each and check that
# all four reads share the SAME decision-point state (every player, the ball)
cd "$(dirname "$0")/../../.."
python3 tactical/specs/_gen-tsfw.py > /dev/null || exit 1
rc=0
for R in cut three inside extra; do
  node --experimental-strip-types scripts/dump-play-frames.mts tactical/plays/tsfw-$R.json tactical/episodes/tsfw/tsfw-$R.frames.json 120 2>/dev/null
  node --experimental-strip-types scripts/test-play.mts tactical/plays/tsfw-$R.json --report tactical/episodes/tsfw/validation/test-play-$R.json 2>/dev/null | tail -1
  python3 ../tools/tsfw_validate.py --read $R --canonical tactical/tsfw/e2a_tsfw-$R.json --play tactical/plays/tsfw-$R.json \
    --frames tactical/episodes/tsfw/tsfw-$R.frames.json --out tactical/episodes/tsfw/validation/tsfw-$R-validation.json \
    --md tactical/episodes/tsfw/validation/tsfw-$R-validation.md | grep -E "^(FAIL|WARN)|VERDICT" || rc=1
done
python3 - <<'PY' || rc=1
import json, math
B = "tactical/episodes/tsfw"
F = {r: json.load(open(f"{B}/tsfw-{r}.frames.json")) for r in ("cut", "three", "inside", "extra")}
can = json.load(open("tactical/tsfw/e2a_tsfw-cut.json"))
off, D = can["coordinates"]["engine_offset_s"], can["decision_point_owner_s"]
rows = {}
for r, d in F.items():
    fr = d["frames"][round((D + off) * d["fps"])]
    rows[r] = (fr["P"], fr["B"])
worst = 0.0
for r in rows:
    for i in rows[r][0]:
        worst = max(worst, math.dist(rows[r][0][i][:2], rows["cut"][0][i][:2]))
    worst = max(worst, math.dist(rows[r][1][:3], rows["cut"][1][:3]))
ok = worst <= 0.06   # same tracks; the footwork solver may plant a foot up to a few cm differently
json.dump({"decision_point_owner_s": D, "max_delta_m": round(worst, 4), "verdict": "PASS" if ok else "FAIL"}, open(f"{B}/validation/decision-point-state.json", "w"), indent=1)
print(f"DECISION POINT shared state (4 reads, 10 players + ball): max delta {worst*1000:.1f} mm -> {'PASS' if ok else 'FAIL'}")
raise SystemExit(0 if ok else 1)
PY
exit $rc
