#!/bin/bash
# regenerate both reads, dump what the engine draws (120 fps) and run the tactical validator
cd "$(dirname "$0")/../../.."
python3 tactical/specs/_gen-hornsdr.py > /dev/null || exit 1
for b in roll corner; do
  node --experimental-strip-types scripts/dump-play-frames.mts tactical/plays/hornsdr-$b.json tactical/episodes/hornsdr/hornsdr-$b.frames.json 120 2>/dev/null
  node --experimental-strip-types scripts/test-play.mts tactical/plays/hornsdr-$b.json --report tactical/episodes/hornsdr/validation/test-play-$b.json 2>/dev/null | tail -1
done
python3 ../tools/hornsdr_validate.py --canonical tactical/hornsdr/e2a_hornsdr.json --dir tactical/episodes/hornsdr \
  --out tactical/episodes/hornsdr/validation/hornsdr-validation.json --md tactical/episodes/hornsdr/validation/hornsdr-validation.md
