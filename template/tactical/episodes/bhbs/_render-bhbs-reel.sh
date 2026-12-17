#!/bin/bash
# BHBS 9:16 reel (run from template/): tactical/episodes/bhbs/_render-bhbs-reel.sh REAL_CLIP [maxframes]
# 1) Remotion Tactical3D render (400-frame chunks, ONE render at a time, concat FILTER)  2) the REAL window (placeholder shot
# 'real') is replaced frame-exactly by _real-bhbs-segment.sh output  3) audio from _audio-bhbs.sh (-14 LUFS).
# Output /tmp/bhbs/reel/E2A_Box_Handoff_Into_Back_Screen_9x16_${OUTTAG:-V2_narrated}.mp4. The real clip is private: never commit it.
set -e
SRC=$1; MAXF=${2:-0}; HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
O=/tmp/bhbs/reel; mkdir -p $O/ch
python3 tactical/episodes/bhbs/_gen-bhbs-reel.py --out $O/props.json --meta $O/meta.json > /dev/null
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('$O/meta.json'))['duration']*30))"); [ "$MAXF" != 0 ] && N=$MAXF
i=0; list=""
for ((a=0; a<N; a+=400)); do
  b=$((a+399)); [ $b -ge $N ] && b=$((N-1)); f=$O/ch/c$i.mp4
  [ -s $f ] || npx remotion render Tactical3D $f --props=$O/props.json --frames=$a-$b --gl=swangle --browser-executable=$HS \
      --concurrency=${CONC:-4} --timeout=240000 --log=error --muted
  list="$list -i $f"; i=$((i+1))
done
fc=""; for ((k=0;k<i;k++)); do fc="$fc[$k:v]"; done
ffmpeg -v error -y $list -filter_complex "${fc}concat=n=$i:v=1:a=0[v]" -map "[v]" -c:v libx264 -preset fast -crf 14 -pix_fmt yuv420p -r 30 $O/3d.mp4
[ "$MAXF" != 0 ] && exit 0
RD=$(python3 -c "import json;m=json.load(open('$O/meta.json'));c=m['cuts'];print(round(c['b1']-c['real'],3))")
SWT=$(python3 -c "import json;m=json.load(open('$O/meta.json'));print(3.75 if m['duration']>31 else 3.0)")
DUR=$RD SWITCH=$SWT tactical/episodes/bhbs/_real-bhbs-segment.sh $SRC $O
R0=$(python3 -c "import json;print(round(json.load(open('$O/meta.json'))['cuts']['real']*30))")
R1=$(python3 -c "import json;print(round(json.load(open('$O/meta.json'))['cuts']['b1']*30))")
ffmpeg -v error -y -i $O/3d.mp4 -i $O/real-seg.mp4 -i ${MIX:-public/bhbs/voice/mix.final.wav} -filter_complex "
[0:v]trim=start_frame=0:end_frame=$R0,setpts=PTS-STARTPTS,setsar=1[a];[1:v]trim=end_frame=$((R1-R0)),setpts=PTS-STARTPTS,format=yuv420p,setsar=1[r];
[0:v]trim=start_frame=$R1,setpts=PTS-STARTPTS,setsar=1[b];[a][r][b]concat=n=3:v=1:a=0[v]" -map "[v]" -map 2:a \
  -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest \
  $O/E2A_Box_Handoff_Into_Back_Screen_9x16_${OUTTAG:-V2_narrated}.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 $O/E2A_Box_Handoff_Into_Back_Screen_9x16_${OUTTAG:-V2_narrated}.mp4
