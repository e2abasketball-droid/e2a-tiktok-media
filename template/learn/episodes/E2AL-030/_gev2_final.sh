#!/bin/bash
# E2AL-030 GEV2 remake: mux the silent gev2 film (bridge run.sh -> video.mp4) with the V2 mix, same audio chain as _final.sh
# (+0.8 dB, 4x-oversampled limiter 0.70, AAC 320k: about -14.4 LUFS, TP -2.5), then the same checks.
#   bash learn/episodes/E2AL-030/_gev2_final.sh /tmp/e030/video.mp4 OUT.mp4      (from template/)
set -e
V=$1; OUT=$2
ffmpeg -v error -y -i "$V" -i public/e2al030/mix.final.wav -map 0:v -map 1:a -c:v copy \
  -af 'volume=0.8dB,aresample=192000,alimiter=limit=0.70:attack=0.5:release=40:level=disabled,aresample=48000' -c:a aac -b:a 320k \
  -shortest -movflags +faststart "$OUT"
echo "== format"; ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames -of compact "$OUT"
echo "== loudness"; ffmpeg -nostats -i "$OUT" -map 0:a -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E 'I:|LRA:|Peak'
echo "== black (>0.5 s)"; ffmpeg -nostats -i "$OUT" -vf blackdetect=d=0.5:pix_th=0.08 -an -f null - 2>&1 | grep -c black_start || true
echo "== freeze (>4 s)"; ffmpeg -nostats -i "$OUT" -vf freezedetect=n=0.001:d=4 -an -f null - 2>&1 | grep freeze_start || true
sha256sum "$OUT"
