#!/bin/bash
# Assemble the V007 picture. Per shot, first match wins: V007 effect (/tmp/ose7/pic7/fx_*), V007 graded shot (/tmp/ose7/pic/*),
# V006 effect (/tmp/ose6/pic6/fx_*), V006 graded shot (/tmp/ose6/pic/*). Shots that only moved keep their V006 file (same frames).
# Privacy: s6b ALWAYS comes from the blurred whiteboard (fx_s6b / board_s6b), never from the raw shot.
set -e
mkdir -p /tmp/ose7/pic7 && cd /tmp/ose7/pic7
/tmp/ose/venv/bin/python - <<'PY'
import sys, os, subprocess; sys.path.insert(0, '/tmp/ose7/v7'); import tl7
L = []
for s in tl7.SHOTS:
    sid, a, b = s[0], s[1], s[2]
    cands = [f'/tmp/ose7/pic7/fx_{sid}.mp4', f'/tmp/ose7/pic/{sid}.mp4', f'/tmp/ose6/pic6/fx_{sid}.mp4',
             '/tmp/ose6/pic/board_s6b.mp4' if sid == 's6b' else f'/tmp/ose6/pic/{sid}.mp4']
    p = next(c for c in cands if os.path.exists(c))
    if sid == 's6b': assert 'fx_s6b' in p or 'board_s6b' in p, p
    n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames',
                            '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())
    assert n == b - a, (sid, p, n, b - a)
    L.append(f"file '{p}'"); print(sid, p, n)
open('list.txt', 'w').write('\n'.join(L) + '\n')
PY
ffmpeg -v error -y -f concat -safe 0 -i list.txt -vf "setparams=range=tv:color_primaries=smpte170m:color_trc=smpte170m:colorspace=smpte170m" \
  -c:v libx264 -crf 12 -preset medium -pix_fmt yuv420p -color_range tv -colorspace smpte170m -color_primaries smpte170m -color_trc smpte170m pic_V7.mp4
mkdir -p /tmp/ose2/rm/public/v7 && ln -f pic_V7.mp4 /tmp/ose2/rm/public/v7/pic_V7.mp4
ffprobe -v error -count_frames -select_streams v -show_entries stream=nb_read_frames -of csv=p=0 pic_V7.mp4
