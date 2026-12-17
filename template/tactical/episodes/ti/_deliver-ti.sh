#!/bin/bash
# Triple Impact deliverables for one version (run from template/): _deliver-ti.sh a|b|c OUTDIR
# master (renamed), 540p full preview, first-3-seconds preview (+ 5 s), cover, SRT, contact sheet
set -e
v=$1; o=$2; mkdir -p $o
case $v in
 a) N=E2A_Zone_Comparison_A_Transformation_NORMAL_9x16; CT=24.6; T1="MOVE ONE DEFENDER."; SUB="2-3 VS 3-2";;
 b) N=E2A_Zone_Comparison_B_Coaching_Challenge_TRIAL_9x16; CT=23.2; T1="YOU'RE THE COACH."; SUB="2-3 OR 3-2?";;
 c) N=E2A_Zone_Comparison_C_Basketball_Experiment_TRIAL_9x16; CT=13.6; T1="SAME FIVE. DIFFERENT DEFENCE."; SUB="2-3 VS 3-2";;
esac
m=/tmp/ti/out/ti-$v-master.mp4
cp $m $o/${N}_master.mp4
ffmpeg -v error -y -i $m -vf scale=540:960 -c:v libx264 -crf 26 -preset veryfast -c:a aac -b:a 128k $o/${N}_preview-540p.mp4
ffmpeg -v error -y -i $m -t 3.0 -c:v libx264 -crf 18 -c:a aac -b:a 192k $o/${N}_first3s.mp4
ffmpeg -v error -y -i $m -t 5.0 -vf scale=540:960 -c:v libx264 -crf 22 -c:a aac -b:a 128k $o/${N}_first5s-preview.mp4
python3 tactical/episodes/ti/_cover-ti.py $v /tmp/ti/cover-$v.json > /dev/null
rm -rf /tmp/ti/cov/$v; node scripts/_ti-stills.mjs /tmp/ti/cover-$v.json /tmp/ti/cov/$v 1.0 0.5 > /dev/null 2>&1
ffmpeg -v error -y -i /tmp/ti/cov/$v/f0015.jpg $o/${N}_cover.png
python3 tactical/episodes/ti/_srt-ti.py $v $o/${N}.srt > /dev/null
ffmpeg -v error -y -i $m -vf "fps=1,scale=216:384,tile=10x5" -frames:v 1 $o/${N}_contact-sheet.jpg
ls -la $o | grep -c $N
