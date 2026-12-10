#!/bin/bash
# E2AL-053 final (from template/): concat the muted chunks, mux the final mix (AAC 320k), QC (loudness, black, freeze,
# silence, contact sheet) into $O/qc. The MP4 stays in /tmp (project folder is full: masters go only to e2a-learn-masters).
set -e
W=${W:-/tmp/e2al53/chunks}; O=${O:-/mnt/project-files/E2A_LEARN/E2AL-053_2-3_MATCHUP_ZONE}
M=${M:-/tmp/e2al53/E2AL-053_The-2-3-Matchup-Zone-Defense_16x9_1080p_master.mp4}
mkdir -p $O/qc
ls $W/c*.mp4 | sort | sed "s#^#file '#; s#\$#'#" > $W/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $W/list.txt -c copy $W/video.mp4
ffmpeg -v error -y -i $W/video.mp4 -i public/e2al053/mix.final.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart $M
ffprobe -v error -show_entries format=duration,size:stream=codec_name,width,height,r_frame_rate,nb_frames -of json $M > $O/qc/probe.json
ffmpeg -hide_banner -i $M -af ebur128=peak=true -f null - 2>&1 | grep -A12 Summary > $O/qc/loudness.txt
ffmpeg -hide_banner -i $M -vf blackdetect=d=0.2:pix_th=0.08 -an -f null - 2>&1 | grep blackdetect > $O/qc/blackdetect.txt || true
ffmpeg -hide_banner -i $M -vf freezedetect=n=0.001:d=6 -an -f null - 2>&1 | grep freeze > $O/qc/freezedetect.txt || true
ffmpeg -hide_banner -i $M -af silencedetect=n=-45dB:d=1.5 -vn -f null - 2>&1 | grep silence_ > $O/qc/silencedetect.txt || true
ffmpeg -v error -y -i $M -vf "fps=1/6,scale=480:-1,tile=6x10:padding=4" -frames:v 1 $O/E2AL-053_contact_sheet.jpg
echo FINAL $M
