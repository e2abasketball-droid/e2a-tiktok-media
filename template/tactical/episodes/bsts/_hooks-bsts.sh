#!/bin/bash
# HOOK PREVIEWS A-D audio + render (run from template/, AFTER _audio-bsts.sh): _hooks-bsts.sh [A B C D]
# A = the master take's hook line, B/C/D = the separate hooks take (TAKES.md). Voice used as is (same polish chain as the master),
# + the first seconds of the master's music bed + the master's hook impact (SFX stem 0-1.8 s), one fixed gain to -14 LUFS, limiter.
set -e
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
V=tactical/episodes/bsts; O=public/bsts/hooks; Q=/tmp/bsts/hooks; mkdir -p $O $Q
for h in ${@:-A B C D}; do
  python3 $V/_gen-bsts-reel.py --hook $h --out $Q/props-$h.json --voice bsts/hooks/$h.wav > $Q/meta-$h.json
  read DUR SH <<< $(python3 -c "
import json,sys; sys.path.insert(0,'$V'); import importlib.util as u
s=u.spec_from_file_location('g','$V/_gen-bsts-reel.py'); g=u.module_from_spec(s); s.loader.exec_module(g)
W,sh=g.hook_words('$h'); print(json.load(open('$Q/meta-$h.json'))['duration'], sh)")
  SRC=public/bsts/nathaniel-bsts-hooks-raw.mp3; [ $h = A ] && SRC=public/bsts/nathaniel-bsts-main-raw.mp3
  # voice segment: from the hook's first word (shifted to 0.10 s); A from 0 (its first word is already at 0.12 s)
  ffmpeg -v error -y -ss $SH -i $SRC -t $DUR -af "afade=t=out:st=$(python3 -c "print($DUR-0.25)"):d=0.25,highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1,apad=whole_dur=$DUR" -ac 2 -ar 48000 -c:a pcm_f32le $Q/v-$h.wav
  ffmpeg -v error -y -i $Q/v-$h.wav -i public/bsts/main/music.mp3 -i public/bsts/main/sfx/sfx_sum.wav -filter_complex \
    "[1:a]atrim=0:$DUR,afade=t=out:st=$(python3 -c "print($DUR-0.4)"):d=0.4,aformat=channel_layouts=stereo[m];[2:a]atrim=0:1.8,afade=t=out:st=1.4:d=0.4,aformat=channel_layouts=stereo[s];[0:a][m][s]amix=inputs=3:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le $Q/sum-$h.wav
  I=$(ffmpeg -nostats -i $Q/sum-$h.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
  G=$(python3 -c "print(round(-14.0 - ($I), 2))")
  ffmpeg -v error -y -i $Q/sum-$h.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $O/$h.wav
  N=$(python3 -c "import math;print(math.ceil($DUR*30))")
  npx remotion render Tactical3D $Q/v-$h.mp4 --props=$Q/props-$h.json --frames=0-$((N-1)) --gl=swangle --browser-executable=$HS --concurrency=4 --timeout=240000 --log=error
  ffmpeg -v error -y -i $Q/v-$h.mp4 -i $O/$h.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $Q/E2A_Box_Screen_The_Screener_hook_$h.mp4
  echo "HOOK $h dur $DUR sum $I gain $G"; ffmpeg -nostats -i $Q/E2A_Box_Screen_The_Screener_hook_$h.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
done
