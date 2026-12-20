#!/bin/bash
# E2AL-060 V4 props (from template/): edit generator on the final mix, then SYS-7 caption reading time
# (learn/tools/sys7_captions.py: words/3.3 + 0.6 s, a caption keeps its start and only grows into free room).
set -e
mkdir -p /tmp/e2al60
python3 learn/episodes/E2AL-060/_gen-e2al060.py --voice e2al060/mix.final.wav --out /tmp/e2al60/props.json --meta learn/episodes/E2AL-060/e2al060.meta.json
python3 learn/tools/sys7_captions.py /tmp/e2al60/props.json --out learn/episodes/E2AL-060/e2al060.props.json --report learn/episodes/E2AL-060/qc/sys7_report.json
