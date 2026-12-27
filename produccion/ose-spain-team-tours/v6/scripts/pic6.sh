#!/bin/bash
# Assemble the V006 picture: graded common shots, replaced by their V006 effect version where one exists.
# Privacy: s6b ALWAYS comes from the blurred whiteboard (board_s6b / fx_s6b), never from the raw shot.
set -e
cd /tmp/ose6/pic6
/tmp/ose/venv/bin/python - <<'PY'
import sys, os, subprocess; sys.path.insert(0, '/tmp/ose6/scripts'); import tl6
L = []
for s in tl6.SHOTS:
    sid, a, b = s[0], s[1], s[2]; p = f'/tmp/ose6/pic6/fx_{sid}.mp4'
    if not os.path.exists(p): p = '/tmp/ose6/pic/board_s6b.mp4' if sid == 's6b' else f'/tmp/ose6/pic/{sid}.mp4'
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames',
                            '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())
    assert n == b - a, (sid, p, n, b - a)
    L.append(f"file '{p}'"); print(sid, os.path.basename(p), n)
open('list.txt', 'w').write('\n'.join(L) + '\n')
PY
ffmpeg -v error -y -f concat -safe 0 -i list.txt -vf "setparams=range=tv:color_primaries=smpte170m:color_trc=smpte170m:colorspace=smpte170m" \
  -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p -color_range tv -colorspace smpte170m -color_primaries smpte170m -color_trc smpte170m pic_V6.mp4
ln -f pic_V6.mp4 /tmp/ose2/rm/public/v6/pic_V6.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 pic_V6.mp4
