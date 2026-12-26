#!/bin/bash
# fixed gain to -14 LUFS + true-peak limiter (4x oversampled), no loudnorm, no bus compression
set -e
D=$1
I=$(ffmpeg -nostats -i $D/premix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0-($I),2))")
echo "premix I=$I LUFS -> gain $G dB"
ffmpeg -v error -y -i $D/premix.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.84:attack=1:release=60:level=0:latency=1,aresample=48000" -c:a pcm_s24le $D/master.wav
ffmpeg -nostats -i $D/master.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|LRA:|Peak:)" | tr -s ' '
ffmpeg -nostats -i $D/premix.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+LRA:" | tr -s ' ' | sed 's/^/premix /'
