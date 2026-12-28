#!/bin/bash
# regenerate the play, dump what the engine draws (120 fps) and run the tactical validator
cd "$(dirname "$0")/../../.."
python3 tactical/specs/_gen-bsdive23.py > /dev/null
node --experimental-strip-types scripts/dump-play-frames.mts tactical/plays/bsdive23.json tactical/episodes/bsdive23/bsdive23.frames.json 120 2>/dev/null
node --experimental-strip-types scripts/test-play.mts tactical/plays/bsdive23.json --report tactical/episodes/bsdive23/validation/test-play.json 2>/dev/null | tail -1
python3 ../tools/bsdive23_validate.py --canonical tactical/bsdive23/e2a_bsdive23.json --play tactical/plays/bsdive23.json \
  --frames tactical/episodes/bsdive23/bsdive23.frames.json --out tactical/episodes/bsdive23/validation/bsdive23-validation.json \
  --md tactical/episodes/bsdive23/validation/bsdive23-validation.md
