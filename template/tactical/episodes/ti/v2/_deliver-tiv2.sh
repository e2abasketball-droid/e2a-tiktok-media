#!/bin/bash
# Triple Impact V2 deliverables for one version (run from template/): _deliver-tiv2.sh a|b|c OUTROOT
set -e
v=$1; R=$2
case $v in
 a) N=E2A_Zone_Comparison_A_Transformation_V2_NORMAL_9x16; D=A_TRANSFORMATION_V2_NORMAL;;
 b) N=E2A_Zone_Comparison_B_Coaching_Challenge_V2_TRIAL_9x16; D=B_COACHING_CHALLENGE_V2_TRIAL;;
 c) N=E2A_Zone_Comparison_C_Basketball_Experiment_V2_TRIAL_9x16; D=C_BASKETBALL_EXPERIMENT_V2_TRIAL;;
esac
o=$R/$D; mkdir -p $o/audio $o/script
m=/tmp/tiv2/out/tiv2-$v-master.mp4
cp $m $o/${N}_master.mp4
ffmpeg -v error -y -i $m -vf scale=540:960 -c:v libx264 -crf 26 -preset veryfast -c:a aac -b:a 128k $o/${N}_preview-540p.mp4
ffmpeg -v error -y -i $m -t 3.0 -c:v libx264 -crf 18 -c:a aac -b:a 192k $o/${N}_first3s.mp4
ffmpeg -v error -y -i $m -t 5.0 -vf scale=540:960 -c:v libx264 -crf 22 -c:a aac -b:a 128k $o/${N}_first5s-preview.mp4
ffmpeg -v error -y -i /tmp/tiv2/cov/$v/f0015.jpg $o/${N}_cover.png
python3 tactical/episodes/ti/v2/_srt-tiv2.py $v $o/${N}.srt > /dev/null
ffmpeg -v error -y -i $m -vf "fps=1,scale=216:384,tile=10x5" -frames:v 1 $o/${N}_contact-sheet.jpg
ffmpeg -v error -y -i public/ti/v2/$v/voice.proc.wav -c:a pcm_s16le $o/audio/${N}_voice-isolated.wav
cp public/ti/v2/nathaniel-tiv2-$v-take-raw.mp3 $o/audio/${N}_voice-elevenlabs-raw-take.mp3
cp tactical/episodes/ti/v2/script-$v.json $o/script/${N}_script.json
python3 -c "import json;W=json.load(open('tactical/episodes/ti/v2/tiv2$v.words.json'));open('$o/script/${N}_final-script.txt','w').write(' '.join(w['text'] for w in W)+'\n')"
ls $o | wc -l
