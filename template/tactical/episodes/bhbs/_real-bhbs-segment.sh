#!/bin/bash
# REAL-footage window of the BHBS reel (run from template/): _real-bhbs-segment.sh REAL_CLIP OUTDIR
# Private broadcast screen recording (owner upload, La Laguna Tenerife vs Galatasaray). NEVER commit the clip or its frames.
# The recording shows a video-player PLAY icon over two players at clip 1.55-2.45 s: instead of smearing players, that second is
# skipped with a 0.2 s cross-dissolve (A = box start 0.40-1.50, B = catch -> dunk 2.45-7.95). Output 6.4 s, 1080x1920 30 fps, silent:
# (DUR / SWITCH env: narrated version 7.26 s, caption switch at 3.75 s = the voice)
# blurred/darkened full-bleed background + 1640x1234 crop (pans with the ball) at y 554, header + white captions (_real-bhbs-overlays.py).
set -e
SRC=$1; O=$2; DUR=${DUR:-6.4}; SW=${SWITCH:-3.0}; BL=$(python3 -c "print(round($DUR-0.9,3))")
python3 tactical/episodes/bhbs/_real-bhbs-overlays.py $O ${ANTON:-/tmp/bhbs/anton.ttf}
ffmpeg -v error -y -ss 0.40 -t 1.10 -i $SRC -ss 2.45 -t $BL -i $SRC -loop 1 -i $O/real-a.png -loop 1 -i $O/real-b.png -filter_complex "
[0:v]fps=30,format=yuv420p,setpts=PTS-STARTPTS[a0];[1:v]fps=30,format=yuv420p,setpts=PTS-STARTPTS[b0];
[a0]split=2[aa][ab];[aa]crop=1640:1234:150:0,scale=1080:-2[afg];
[b0]split=2[ba][bb];[ba]crop=1640:1234:'150+500*min(1\,t/1.2)':0,scale=1080:-2[bfg];
[afg][bfg]xfade=transition=fade:duration=0.2:offset=0.9[fg];
[ab][bb]xfade=transition=fade:duration=0.2:offset=0.9,scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.22:saturation=0.7[bg];
[bg][fg]overlay=0:554[v0];
[v0][2:v]overlay=0:0:enable='lt(t,$SW)'[v1];
[v1][3:v]overlay=0:0:enable='gte(t,$SW)',format=yuv420p[v]" -map "[v]" -t $DUR -r 30 -c:v libx264 -preset slow -crf 17 $O/real-seg.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 $O/real-seg.mp4
