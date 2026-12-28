#!/bin/bash
# E2AL-060 finish (from template/): concat the muted chunks (stream copy) + the final mix (AAC 320k), faststart, then QC.
# Audio: AAC overshoot took the -2.3 dBTP wav to +0.2 dBTP, so +0.8 dB then a 4x-oversampled limiter at -3.1 dBFS
# (measured on the AAC: about -14.2 LUFS, TP -2.5). E2AL-060: the AAC encoder still overshot one transient to 0.0 dBTP;
# a 17.5 kHz low-pass before the limiter (inaudible) brings the muxed AAC to -14.4 LUFS, TP -2.6.
# E2AL-060: the 17.5 kHz chain still overshot to -0.6 dBTP on this mix; 15.5 kHz low-pass + 1.2 dB + limit 0.70 -> -14.2 LUFS, TP -2.3.
#   bash learn/episodes/E2AL-060/_final.sh OUT.mp4 [W=/tmp/e2al60/chunks]
set -e
W=${W:-/tmp/e2al60/chunks}; OUT=$1
ls $W/c*.mp4 | grep -v part | sort | sed "s/^/file '/; s/$/'/" > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -i public/e2al060/mix.final.wav -map 0:v -map 1:a -c:v copy \
  -af 'lowpass=f=15500:poles=2,volume=1.2dB,aresample=192000,alimiter=limit=0.70:attack=0.5:release=40:level=disabled,aresample=48000' -c:a aac -b:a 320k \
  -movflags +faststart "$OUT"
echo "== format"; ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate -of compact "$OUT"
echo "== loudness (muxed MP4)"; ffmpeg -nostats -i "$OUT" -map 0:a -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E 'I:|LRA:|Peak'
echo "== black (>0.5 s)"; ffmpeg -nostats -i "$OUT" -vf blackdetect=d=0.5:pix_th=0.08 -an -f null - 2>&1 | grep -c black_start || true
echo "== freeze (>4 s)"; ffmpeg -nostats -i "$OUT" -vf freezedetect=n=0.001:d=4 -an -f null - 2>&1 | grep freeze_start || true
echo "== silence (>3 s)"; ffmpeg -nostats -i "$OUT" -af silencedetect=n=-50dB:d=3 -vn -f null - 2>&1 | grep silence_start || true
sha256sum "$OUT"
