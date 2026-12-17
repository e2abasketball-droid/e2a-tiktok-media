#!/usr/bin/env bash
# SPAIN PnR HYBRID V002 final assembly (INTERNAL REVIEW ONLY). Needs: /tmp/sp2/pl/list.txt (3D plates, _render-spainhybrid.sh),
# /tmp/sp2/mix_master.wav (voice-first mix C + SFX), the owner clip /tmp/sp/src/real.mp4 (NEVER in git), bundle /tmp/sp/bundle.
#   bash tactical/episodes/spainhybrid/v2/final2.sh
set -euo pipefail
R=/home/user/e2a-tiktok-media/template; X=${X:-/tmp/sp2}; cd $R
EP=tactical/episodes/spainhybrid; B=/tmp/sp/bundle/public/spainhybrid/v2
[[ -s $X/plates.mp4 ]] || ffmpeg -v error -y -f concat -safe 0 -i $X/pl/list.txt -c copy $X/plates.mp4
mkdir -p $B/real $X/out
cp $X/plates.mp4 $B/plates.mp4
python3 $EP/v2/_gen-spainhybrid-v2-real.py --clip /tmp/sp/src/real.mp4 --plates $X/plates.mp4 --meta $X/plates-meta.json \
  --bc /tmp/sp/fit/broadcast-fit.json --out $X/real-spec.json --dir $X/real
python3 ../tools/film_breakdown/fbk_real.py $X/real-spec.json ${REAL_ONLY:+--only $REAL_ONLY}
cp $X/real/*.mp4 $B/real/
for V in A alt; do
  F=""; [[ $V == alt ]] && F=--alt
  python3 $EP/v2/_gen-spainhybrid-v2-cinematic.py $F --out $X/props-$V.json --meta $X/plates-meta.json
  N=$(python3 -c "import json;print(round(json.load(open('$X/props-$V.json'))['duration']*30)-1)")
  rm -rf $X/cin-$V
  BUNDLE=/tmp/sp/bundle COMP=E2ACinematic bash $EP/_render-spainhybrid.sh $X/props-$V.json $X/cin-$V 0 $N 4
  ffmpeg -v error -y -f concat -safe 0 -i $X/cin-$V/list.txt -c copy $X/vid-$V.mp4
done
# MAIN
ffmpeg -v error -y -i $X/vid-A.mp4 -i $X/mix_master.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -r 30 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $X/out/main.mp4
# ALT HOOK preview: alt line of the SAME take (raw 36.12-38.16) at 0, then the take from raw 2.52 at 2.49, music stem C under it
V=$R/public/spainhybrid/v2/nathaniel-v2-raw.mp3
ffmpeg -v error -y -i $V -i $V -i $X/audio/02_USER_MUSIC_C.wav -filter_complex \
 "[0]atrim=36.12:38.16,asetpts=PTS-STARTPTS[a];[1]atrim=2.52:7.38,asetpts=PTS-STARTPTS,adelay=2490|2490[b];[a][b]amix=inputs=2:normalize=0[v];\
  [2]atrim=0:7.35,asetpts=PTS-STARTPTS,volume=1.0[m];[v]volume=2.4[v2];[v2][m]amix=inputs=2:normalize=0,atrim=0:7.35,volume=0.5,alimiter=limit=0.8:level=false[o]" \
 -map "[o]" -ar 48000 $X/alt_mix_raw.wav
G=$(ffmpeg -nostats -i $X/alt_mix_raw.wav -af ebur128 -f null - 2>&1 | awk '/^ +I:/{print -14-$2}')
ffmpeg -v error -y -i $X/alt_mix_raw.wav -af "volume=${G}dB,alimiter=limit=0.85:level=false" $X/alt_mix.wav
ffmpeg -v error -y -i $X/vid-alt.mp4 -i $X/alt_mix.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p \
  -r 30 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart $X/out/alt.mp4
# LOOP TEST: the master twice, back to back (no gap)
ffmpeg -v error -y -i $X/out/main.mp4 -i $X/out/main.mp4 -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
  -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -c:a aac -b:a 256k -ar 48000 -movflags +faststart $X/out/loop.mp4
for f in main alt loop; do ffmpeg -nostats -i $X/out/$f.mp4 -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):" > $X/out/loud_$f.txt || true; done
echo FINAL2_DONE
