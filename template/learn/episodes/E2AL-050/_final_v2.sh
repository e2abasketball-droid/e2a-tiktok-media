#!/bin/bash
# E2AL-050 V2 finish (from template/): concat the muted chunks (stream copy) + the V1 master's AAC track (stream copy,
# bit-identical audio: the V2 edit keeps every cut and the duration), faststart, then QC.
#   bash learn/episodes/E2AL-050/_final_v2.sh V1_MASTER.mp4 OUT.mp4 [W=/tmp/e2al50v2/chunks]
set -e
W=${W:-/tmp/e2al50v2/chunks}; V1=$1; OUT=$2
ls $W/c*.mp4 | grep -v part | sort | sed "s/^/file '/; s/$/'/" > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -i "$V1" -map 0:v -map 1:a -c copy -movflags +faststart "$OUT"
echo "== format"; ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames -of compact "$OUT"
echo "== audio identity (md5 of the AAC packets, V1 vs V2)"
for f in "$V1" "$OUT"; do ffmpeg -v error -i "$f" -map 0:a -c copy -f md5 -; done
echo "== loudness (muxed MP4)"; ffmpeg -nostats -i "$OUT" -map 0:a -af ebur128=peak=true -f null - 2>&1 | tail -12 | grep -E 'I:|LRA:|Peak'
echo "== black (>0.5 s)"; ffmpeg -nostats -i "$OUT" -vf blackdetect=d=0.5:pix_th=0.08 -an -f null - 2>&1 | grep -c black_start || true
echo "== freeze (>4 s)"; ffmpeg -nostats -i "$OUT" -vf freezedetect=n=0.001:d=4 -an -f null - 2>&1 | grep freeze_start || true
sha256sum "$OUT"
