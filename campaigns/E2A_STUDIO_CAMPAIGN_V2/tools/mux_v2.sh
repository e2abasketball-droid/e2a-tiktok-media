#!/bin/bash
# Mux rendered videos with the mixes into the deliverables.
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd); IN=/tmp/v2s/out; D=${D:-/tmp/v2s/deliv}; mkdir -p $D/01_REELS
declare -A NAME=([A]=E2A_Studio_A_Make_Them_Stop_V2 [B]=E2A_Studio_B_70000_Reasons_V2 [C]=E2A_Studio_C_Built_Different_V2)
mux(){ ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$3"; }
for x in ${ONLY:-A B C}; do
  M=$ROOT/13_AUDIO_MIX/$x; N=${NAME[$x]}
  [ -f $IN/${x}_V2_COMMERCIAL_video.mp4 ] && { mux $IN/${x}_V2_COMMERCIAL_video.mp4 $M/${x}_Full_Mix_Clean.wav $D/01_REELS/$N.mp4
    mux $IN/${x}_V2_COMMERCIAL_video.mp4 $M/${x}_Music_Free_Mix.wav $D/01_REELS/${N}_Music_Free_Clean_Master.mp4; }
  [ -f $IN/${x}_V2_INTERNAL_video.mp4 ] && mux $IN/${x}_V2_INTERNAL_video.mp4 $M/${x}_Full_Mix_Reference_UNLICENSED.wav $D/01_REELS/${N}_INTERNAL_REFERENCE_NBA_FOOTAGE_MUSIC_NOT_CLEARED.mp4
done
ls -la $D/01_REELS
