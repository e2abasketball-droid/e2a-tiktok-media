#!/usr/bin/env bash
# REAL-CLIP COMPOSE (run only once a LICENSED Warriors elevator possession exists; the clip never enters this public repo).
# Replaces the 3D stand-in slot 38.47-55.00 s (and the split top half 44.08-45.58 s) with the real clip, retimed piecewise so
# that each real event lands on the editTime of E2A_Elevator_Real_to_3D_Event_Map.json (fill realClipTime there first).
#   bash _compose-elevcurry.sh MASTER_3D.mp4 REAL_CLIP.mp4 EVENT_MAP.json CROP_X OUT.mp4
# CROP_X = left edge (px, in the clip scaled to 1920 px high... see below) of the 9:16 window that keeps Curry in frame.
set -euo pipefail
M=$1; R=$2; MAP=$3; CX=$4; OUT=$5
TMP=$(mktemp -d)
python3 - "$MAP" "$TMP/plan.txt" <<'PY'
import json, sys
m = json.load(open(sys.argv[1]))
ev = [e for e in m['events'] if e['realClipTime'] is not None]
assert len(ev) >= 2, 'fill realClipTime for at least two events (e.g. plant and make)'
# anchors: (editTime, realTime); slot start/end extrapolated at 1.0x
A0, A1 = 38.47, 55.0
pts = [(A0, ev[0]['realClipTime'] - (ev[0]['editTime'] - A0))] + [(e['editTime'], e['realClipTime']) for e in ev] + \
      [(A1, ev[-1]['realClipTime'] + (A1 - ev[-1]['editTime']))]
with open(sys.argv[2], 'w') as f:
    for (e0, r0), (e1, r1) in zip(pts, pts[1:]):
        if e1 - e0 > 0.02:
            f.write('%.3f %.3f %.3f %.3f\n' % (e0, e1, r0, r1))
PY
i=0
while read e0 e1 r0 r1; do
  f=$(python3 -c "print(($e1-$e0)/($r1-$r0))")
  ffmpeg -v error -y -ss "$r0" -to "$r1" -i "$R" -an -vf "setpts=PTS*$f,scale=-2:1920,crop=1080:1920:$CX:0,fps=30" -c:v libx264 -crf 16 "$TMP/r_$(printf %03d $i).mp4"
  echo "file '$TMP/r_$(printf %03d $i).mp4'" >> "$TMP/real.txt"; i=$((i+1))
done < "$TMP/plan.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$TMP/real.txt" -c copy "$TMP/real.mp4"
# overlay the real slot on the master (subtitles/titles of the master are re-burned by rendering the master with --nographics=false
# over a transparent stand-in is a later step; here the real footage replaces the picture only, subtitles are added from the SRT)
ffmpeg -v error -y -i "$M" -itsoffset 38.47 -i "$TMP/real.mp4" -filter_complex \
  "[1:v]setpts=PTS-STARTPTS+38.47/TB[r];[0:v][r]overlay=0:0:enable='between(t,38.47,44.08)+between(t,45.58,55.0)'[v1];\
   [1:v]setpts=PTS-STARTPTS+38.47/TB,scale=1080:-2,crop=1080:960[rt];[v1][rt]overlay=0:0:enable='between(t,44.08,45.58)'[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 16 -c:a copy "$OUT"
echo "composed -> $OUT (add the SRT/white subtitles over the real slot before delivery)"
