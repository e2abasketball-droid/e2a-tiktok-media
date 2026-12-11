#!/bin/bash
# V2 HOOK PREVIEWS A/B/C (run from template/, AFTER _audio-bsts-v2.sh): _hooks-bsts-v2.sh [A B C]   (RENDER=0 = audio only)
# Voice = the separate V2 hooks take (TAKES-V2.md; A/B/C word ranges in _gen-bsts-v2-reel.py HOOKS), same polish chain as the
# master, + the first seconds of the master's music bed + the master's hook SFX (sub impact + O5 click, stem 0-1.0 s),
# one fixed gain to -14 LUFS, limiter. Previews of the opening only, not versions.
set -e
HS=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
V=tactical/episodes/bsts/v2; O=public/bsts/v2/hooks; Q=/tmp/bsts2/hooks; mkdir -p $O $Q
for h in ${@:-A B C}; do
  python3 $V/_gen-bsts-v2-reel.py --hook $h --out $Q/props-$h.json --voice bsts/v2/hooks/$h.wav > $Q/meta-$h.json
  read DUR SH VT <<< $(python3 -c "
import json,sys; import importlib.util as u
s=u.spec_from_file_location('g','$V/_gen-bsts-v2-reel.py'); g=u.module_from_spec(s); s.loader.exec_module(g)
W,sh=g.hook_words('$h'); d=json.load(open('$Q/meta-$h.json'))['duration']
A=[w for w in json.load(open('$V/bsts-v2-hooks.scribe-words.json'))['words'] if w.get('type','word')=='word']; b=g.HOOKS['$h'][1][1]
vt=min(d, W[-1]['end']+0.30, (A[b]['start']-sh-0.06) if b<len(A) else d); print(d, sh, round(vt,3))")
  SRC=public/bsts/v2/nathaniel-bsts-v2-hooks-raw.mp3
  # voice segment from the hook's first word (shifted to 0.10 s), cut (0.12 s fade) before the next hook's first word
  ffmpeg -v error -y -ss $SH -i $SRC -t $VT -af "afade=t=out:st=$(python3 -c "print($VT-0.12)"):d=0.12,highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.3:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=2:attack=6:release=180:knee=6:makeup=1,apad" -t $DUR -ac 2 -ar 48000 -c:a pcm_f32le $Q/v-$h.wav
  ffmpeg -v error -y -i $Q/v-$h.wav -i public/bsts/v2/main/music.mp3 -i public/bsts/v2/main/sfx/sfx_sum.wav -filter_complex \
    "[1:a]atrim=0:$DUR,afade=t=out:st=$(python3 -c "print($DUR-0.4)"):d=0.4,aformat=channel_layouts=stereo[m];[2:a]atrim=0:1.0,afade=t=out:st=0.8:d=0.2,aformat=channel_layouts=stereo[s];[0:a][m][s]amix=inputs=3:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le $Q/sum-$h.wav
  I=$(ffmpeg -nostats -i $Q/sum-$h.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
  G=$(python3 -c "print(round(-14.0 - ($I), 2))")
  ffmpeg -v error -y -i $Q/sum-$h.wav -af "volume=${G}dB,alimiter=limit=-2.2dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $O/$h.wav
  echo "HOOK $h dur $DUR voice $VT shift $SH sum $I gain $G"
  [ "${RENDER:-1}" = 0 ] && continue
  N=$(python3 -c "import math;print(math.ceil($DUR*30))")
  npx remotion render Tactical3D $Q/v-$h.mp4 --props=$Q/props-$h.json --frames=0-$((N-1)) --gl=swangle --browser-executable=$HS --concurrency=4 --timeout=240000 --log=error
  ffmpeg -v error -y -i $Q/v-$h.mp4 -i $O/$h.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $Q/E2A_Box_Screen_The_Screener_V2_hook_$h.mp4
  ffmpeg -nostats -i $Q/E2A_Box_Screen_The_Screener_V2_hook_$h.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
done
