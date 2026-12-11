#!/bin/bash
# E2A Learn corrections batch 01 (11 Dec 2026): finish one corrected master from its muted render chunks.
# Concat the chunks, mux the COMMITTED final mix (public/e2alNNN/mix.final.m4a, AAC 320k, stream copy: the audio is
# bit-identical to the one QC'd in the corrections thread), then QC (probe, loudness, black, freeze, silence, contact sheet).
#   bash learn/tools/final_v3.sh NNN OUT.mp4 [W=/tmp/e2alN/chunks] [Q=qc dir]
set -e
E=$1; OUT=$2; N=$((10#$E))
W=${W:-/tmp/e2al$N/chunks}; Q=${Q:-$(dirname $OUT)/qc_$E}
A=public/e2al$E/mix.final.m4a
[ -s $A ] || { echo "missing $A"; exit 1; }
mkdir -p $Q
ls $W/c*.mp4 | sort | sed "s#^#file '#; s#\$#'#" > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -c copy $W/video.mp4
ffmpeg -v error -y -i $W/video.mp4 -i $A -map 0:v -map 1:a -c copy -shortest -movflags +faststart $OUT
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of json $OUT > $Q/probe.json
ffmpeg -hide_banner -i $OUT -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary > $Q/loudness.txt
ffmpeg -hide_banner -i $OUT -vf blackdetect=d=0.2:pix_th=0.08 -an -f null - 2>&1 | grep blackdetect > $Q/blackdetect.txt || true
ffmpeg -hide_banner -i $OUT -vf freezedetect=n=0.001:d=6 -an -f null - 2>&1 | grep freeze > $Q/freezedetect.txt || true
ffmpeg -hide_banner -i $OUT -af silencedetect=n=-45dB:d=1.5 -vn -f null - 2>&1 | grep silence_ > $Q/silencedetect.txt || true
ffmpeg -v error -y -i $OUT -vf "fps=1/6,scale=480:-1,tile=6x12:padding=4" -frames:v 1 $Q/contact_sheet.jpg
# audio identity: decoded audio of the master == decoded committed mix
a=$(ffmpeg -v error -i $OUT -map 0:a -f s16le - | md5sum | cut -c1-12); b=$(ffmpeg -v error -i $A -f s16le - | md5sum | cut -c1-12)
echo "audio md5 master $a mix $b" | tee $Q/audio_identity.txt
sha256sum $OUT | tee $Q/sha256.txt
grep -E "I:|Peak:" $Q/loudness.txt
echo FINAL $OUT
