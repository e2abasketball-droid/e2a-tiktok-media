#!/usr/bin/env bash
# Render every campaign deliverable (2D comps, muted) then mux the audio versions. One render at a time.
set -euo pipefail
cd /home/user/e2a-tiktok-media/template
C=../campaigns/E2A_STUDIO_CAMPAIGN; P=$C/12_REMOTION_COMPOSITIONS; M=$C/13_AUDIO_MIX; W=/tmp/studio/render; mkdir -p $W
BR=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
npx remotion bundle --out-dir /tmp/studio/sbundle --log=error
R() { [[ -s $W/$1.mp4 ]] && return 0; echo "[render] $1 $(date +%T)"; npx remotion render /tmp/studio/sbundle StudioReel $W/$1.tmp.mp4 --props=$P/$1_props.json --browser-executable=$BR --concurrency=4 --timeout=240000 --muted --crf=16 --log=error; mv $W/$1.tmp.mp4 $W/$1.mp4; }
for x in ${ONLY:-A B C E2A_Story_01_Attention E2A_Story_02_Social_Proof E2A_Story_03_Problem E2A_Story_04_Capabilities E2A_Story_05_Range E2A_Story_06_Custom E2A_Story_07_Qualification E2A_Story_08_Contact E2A_Studio_Portfolio_Teaser}; do R $x; done
for x in E2A_Studio_Cover_A E2A_Studio_Cover_B E2A_Studio_Cover_C E2A_Studio_Highlight_Cover E2A_Studio_Highlight_Work_With_Us; do
  npx remotion still /tmp/studio/sbundle StudioReel $W/$x.png --props=$P/${x}_props.json --frame=24 --browser-executable=$BR --log=error; done
echo "[render] done $(date +%T)"
