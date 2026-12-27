#!/bin/bash
# Assemble the V005 picture: common shots, replaced by their V005 effect version where one exists.
set -e
cd /tmp/ose4/pic5
/tmp/ose/venv/bin/python - <<'PY'
import sys; sys.path.insert(0, '/tmp/ose4/scripts'); import tl4, os
L = []
for s in tl4.SHOTS:
    sid = s[0]; p = f'/tmp/ose4/pic5/fx_{sid}.mp4'
    if not os.path.exists(p): p = f'/tmp/ose4/pic/fx_{sid}.mp4'
    if not os.path.exists(p): p = f'/tmp/ose4/pic/{sid}.mp4'
    L.append(f"file '{p}'")
open('list.txt', 'w').write('\n'.join(L) + '\n')
PY
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy pic_V5.mp4
ln -f pic_V5.mp4 /tmp/ose2/rm/public/v4/pic_V5.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 pic_V5.mp4
