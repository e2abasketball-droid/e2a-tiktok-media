#!/bin/bash
# mux V3 videos with their mixes -> /tmp/v3/deliv/01_MASTERS (H.264 CRF 18 slow, yuv420p, faststart, AAC 48 kHz 256 kbps)
set -e
V=/home/user/e2a-tiktok-media/campaigns/E2A_STUDIO_CAMPAIGN_V3; D=${D:-/tmp/v3/deliv}; mkdir -p $D/01_MASTERS
declare -A N=([A]=A_Make_Them_Stop [B]=B_70000_Reasons [C]=C_Built_Different)
for x in ${ONLY:-A B C}; do
  n=E2A_Studio_${N[$x]}_V3
  enc() { ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v libx264 -preset slow -crf $4 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -shortest -movflags +faststart "$3"; }
  enc /tmp/v3/out/${x}_V3_COMMERCIAL_video.mp4 $V/13_AUDIO_MIX/$x/${x}_Full_Mix.wav $D/01_MASTERS/${n}_MASTER.mp4 18
  enc /tmp/v3/out/${x}_V3_COMMERCIAL_video.mp4 $V/13_AUDIO_MIX/$x/${x}_Music_Free.wav $D/01_MASTERS/${n}_MUSIC_FREE.mp4 20
  enc /tmp/v3/out/${x}_V3_INTERNAL_video.mp4 $V/13_AUDIO_MIX/$x/${x}_Full_Mix.wav $D/01_MASTERS/${n}_INTERNAL_REFERENCE_NBA_FOOTAGE.mp4 22
  echo muxed $x
done
