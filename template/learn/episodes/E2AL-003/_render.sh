#!/bin/bash
# E2AL-003 render (from template/), resumable: muted 1080p chunks of $CH frames into $W, then concat + the final mix.
#   bash learn/episodes/E2AL-003/_render.sh [CH=450] [W=/tmp/e2al3/chunks]
set -e
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
P=learn/episodes/E2AL-003/e2al003.props.json
W=${W:-/tmp/e2al3/chunks}; CH=${CH:-450}
mkdir -p $W
N=$(python3 -c "import json,math;m=json.load(open('learn/episodes/E2AL-003/e2al003.meta.json'));print(math.ceil(m['duration']*30))")
# ORDER (optional): chunk indices to render first (V2: the fragments of the owner review), then the rest
LIST=$(python3 -c "import sys;n=-(-$N//$CH);o=[int(x) for x in '${ORDER:-}'.split()];print(' '.join(str(i*$CH) for i in o+[i for i in range(n) if i not in o]))")
for a in $LIST; do
  b=$((a+CH-1)); [ $b -ge $N ] && b=$((N-1))
  f=$W/c$(printf %05d $a).mp4
  [ -s $f ] && continue
  npx remotion render E2ALearn $f.part.mp4 --props=$P --frames=$a-$b --gl=swangle --browser-executable=$HS \
    --concurrency=${CONC:-3} --timeout=240000 --log=error --muted --codec=h264 --crf=16 --pixel-format=yuv420p
  mv $f.part.mp4 $f
  echo "chunk $a-$b done $(date +%T)"
done
echo DONE $N
