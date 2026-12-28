#!/bin/bash
# HORNS defensive reads: props + music plan + owned music + mix (-14 LUFS). No credits. Usage: _build.sh
set -euo pipefail
cd "$(dirname "$0")/../../.."
H=tactical/episodes/hornsdr; B=$H/build; mkdir -p $B
python3 tactical/episodes/_gen-hornsdr.py --out $B/props-A.json > $B/meta-A.json
python3 $H/_music-hornsdr.py $B/props-A.json $H/music-plan.json > /dev/null
python3 ../tools/audio/darkshuffle_states.py --plan $H/music-plan.json --out public/hornsdr/music-A.wav --bpm 136
D=$(python3 -c "import json;print(json.load(open('$H/music-plan.json'))['duration'])")
python3 scripts/voice-dynamics.py --voice public/hornsdr/voice-A.wav --words $H/hornsdr-A.words.json --curve $H/voice-dynamics-A.json \
  --out public/hornsdr/voice-A-dyn.wav --music public/hornsdr/music-A.wav --mix-out public/hornsdr/mix-A.wav --music-gain -3 \
  --duration $D --preserve --mix-lufs -14 --report $H/mix-A-report.json
python3 tactical/episodes/_gen-hornsdr.py --out $B/cover-props.json --cover > /dev/null
echo build ok
