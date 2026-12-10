#!/bin/bash
# regenerate the three reads, dump what the engine draws (120 fps) and run the tactical validator on each
cd "$(dirname "$0")/../../.."
python3 tactical/specs/_gen-dpin.py > /dev/null || exit 1
rc=0
for R in shooter over seal; do
  node --experimental-strip-types scripts/dump-play-frames.mts tactical/plays/dpin-$R.json tactical/episodes/dpin/dpin-$R.frames.json 120 2>/dev/null
  node --experimental-strip-types scripts/test-play.mts tactical/plays/dpin-$R.json --report tactical/episodes/dpin/validation/test-play-$R.json 2>/dev/null | tail -1
  python3 ../tools/dpin_validate.py --read $R --canonical tactical/dpin/e2a_dpin-$R.json --play tactical/plays/dpin-$R.json \
    --frames tactical/episodes/dpin/dpin-$R.frames.json --out tactical/episodes/dpin/validation/dpin-$R-validation.json \
    --md tactical/episodes/dpin/validation/dpin-$R-validation.md | grep -E "^(FAIL|WARN)|VERDICT" || rc=1
done
exit $rc
