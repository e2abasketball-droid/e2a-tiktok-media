#!/usr/bin/env bash
# The three Lab S2 prototype episodes (one command each). OUT=dir (default /tmp/lab/formatsA/ep)
# formatskin 2026-12-21: WRONG vs RIGHT uses the clean Last Man pair lab-lm-wrong-v4 / lab-lm-right-v4 (build_format.LM_PAIR)
set -e
cd "$(dirname "$0")/../../.."
OUT=${OUT:-/tmp/lab/formatsA/ep}; mkdir -p "$OUT"
python3 -I tools/lab/formats/build_format.py --format iq --id iq-horns-stay --play horns-rp-b-stay-v3 --t 7.4 --expect pass:O5 \
  --options pass:O5,pass:O4,shoot --labels "pass:O5=HIT THE ROLLER;pass:O4=KICK TO THE POP;shoot=PULL UP" \
  --hook "X4 STAYS WITH THE POP." --setup "Horns. 1 comes off the screen. 5 rolls, 4 pops." \
  --question "WOULD YOU HAVE SEEN IT?" --lesson "When the big stays home, the roller is open." --validate --out "$OUT/iq.json"
python3 -I tools/lab/formats/build_format.py --format wrongright --id wr-split-two --wrong lab-lm-wrong-v4 --right lab-lm-right-v4 \
  --hook "ONE DEFENDER. TWO SHOOTERS." --setup "The low man helps. X3 is alone against two." \
  --wrong-label "GUESSES" --right-label "STAYS BETWEEN" --wrong-caption "X3 guesses the corner. The wing is open." \
  --right-caption "X3 stays between, reads the pass, closes out." --why "Read the pass. Don't guess." \
  --question "WHICH ONE ARE YOU?" --lesson "Stay between two. Move when the ball moves." --validate --out "$OUT/wr.json"
python3 -I tools/lab/formats/build_format.py --format three --id three-pnr-coverages \
  --plays lab-s2-pnr-drop,lab-s2-pnr-switch,lab-s2-pnr-blitz --hook "SAME SCREEN. THREE COVERAGES." \
  --setup "1 has the ball at the top. 5 sets the ball screen." --question "WHICH COVERAGE WOULD YOU CALL?" \
  --lesson "Every coverage gives something up." --validate --out "$OUT/three.json"
