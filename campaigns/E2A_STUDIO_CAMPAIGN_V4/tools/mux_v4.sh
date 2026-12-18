#!/bin/bash
# mux V4 video with its mixes -> $D/01_MASTERS (H.264 CRF 16 slow, yuv420p, BT.709, faststart, AAC 48 kHz 256 kbps stereo)
set -e
V=/home/user/e2a-tiktok-media/campaigns/E2A_STUDIO_CAMPAIGN_V4; D=${D:-/tmp/v4/deliv}; mkdir -p $D/01_MASTERS
IN=${IN:-/tmp/v4/out/A_V4_video.mp4}; n=E2A_Studio_A_Make_Them_Stop_V4
enc() { ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v libx264 -preset slow -crf $4 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -ac 2 -shortest -movflags +faststart "$3"; }
enc $IN $V/13_AUDIO_MIX/A_V4_Full_Mix.wav $D/01_MASTERS/${n}_MASTER.mp4 16
enc $IN $V/13_AUDIO_MIX/A_V4_Music_Free.wav $D/01_MASTERS/${n}_MUSIC_FREE.mp4 16
echo muxed
