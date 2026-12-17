#!/usr/bin/env bash
# Mux audio versions onto the muted renders, build trial variant, stories/teaser music beds, deliver to the project folder.
set -euo pipefail
C=/home/user/e2a-tiktok-media/campaigns/E2A_STUDIO_CAMPAIGN; M=$C/13_AUDIO_MIX; W=/tmp/studio/render
D=/mnt/project-files/E2A_STUDIO_CAMPAIGN; mkdir -p $D/01_REELS $D/02_STORIES $D/03_COVERS_HIGHLIGHTS $D/04_TEASER $D/05_AUDIO_STEMS $D/06_DOCS
ENC="-c:v libx264 -preset slow -crf 20 -pix_fmt yuv420p -r 30 -c:a aac -b:a 256k -ar 48000 -movflags +faststart"
declare -A NAME=([A]=E2A_Studio_A_Make_Them_Stop_V1 [B]=E2A_Studio_B_70000_Reasons_V1 [C]=E2A_Studio_C_Built_Different_V1)
for x in A B C; do n=${NAME[$x]}
  ffmpeg -v error -y -i $W/$x.mp4 -i $M/$x/${x}_Full_Mix_Clean.wav $ENC -shortest $D/01_REELS/${n}_Clean_Master.mp4
  ffmpeg -v error -y -i $W/$x.mp4 -i $M/$x/${x}_Full_Mix_Reference_UNLICENSED.wav $ENC -shortest $D/01_REELS/${n}_INTERNAL_REFERENCE_MUSIC_NOT_CLEARED.mp4
  ffmpeg -v error -y -i $W/$x.mp4 -i $M/$x/${x}_Music_Free_Mix.wav $ENC -shortest $D/01_REELS/${n}_No_Reference_Music_Voice_Only.mp4
  for s in Narration Music_Original Music_Reference_UNLICENSED Full_Mix_Clean Full_Mix_Reference_UNLICENSED Music_Free_Mix; do
    mkdir -p $D/05_AUDIO_STEMS/$x; ffmpeg -v error -y -i $M/$x/${x}_$s.wav -c:a flac $D/05_AUDIO_STEMS/$x/${n}_$s.flac; done
  cp $C/12_REMOTION_COMPOSITIONS/$x.srt $D/01_REELS/${n}.srt
done
bash /home/user/e2a-tiktok-media/template/scripts/trial-variant.sh $D/01_REELS/${NAME[A]}_Clean_Master.mp4 $D/01_REELS/${NAME[A]}_Clean_TRIAL_VARIANT.mp4
# music beds (original instrumental, stretched to the 105.6 BPM grid, groove from the first frame), -14 LUFS
ORIG=$C/11_MUSIC/E2A_Studio_Original_Instrumental_ElevenMusic.mp3
bed() { ffmpeg -v error -y -i $ORIG -af "atempo=0.9809,atrim=$2:$(python3 -c "print($2+$3)"),asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st=$(python3 -c "print($3-0.6)"):d=0.6" -ar 48000 -ac 2 /tmp/studio/$1_raw.wav
  I=$(ffmpeg -hide_banner -i /tmp/studio/$1_raw.wav -af ebur128 -f null - 2>&1 | grep -E "^ +I:" | tail -1 | awk '{print $2}')
  ffmpeg -v error -y -i /tmp/studio/$1_raw.wav -af "volume=$(python3 -c "print(-14-($I))")dB,alimiter=limit=0.8:level=disabled" -ar 48000 /tmp/studio/$1_bed.wav; }
st=0; for s in 01_Attention 02_Social_Proof 03_Problem 04_Capabilities 05_Range 06_Custom 07_Qualification 08_Contact; do
  bed story$s $(python3 -c "print(8.687+($st%7)*7)") 7; st=$((st+1))
  ffmpeg -v error -y -i $W/E2A_Story_$s.mp4 -i /tmp/studio/story${s}_bed.wav $ENC -shortest $D/02_STORIES/E2A_Story_$s.mp4
done
bed teaser 8.687 16
ffmpeg -v error -y -i $W/E2A_Studio_Portfolio_Teaser.mp4 -i /tmp/studio/teaser_bed.wav $ENC -shortest $D/04_TEASER/E2A_Studio_Portfolio_Teaser.mp4
for x in Cover_A Cover_B Cover_C Highlight_Work_With_Us; do cp $W/E2A_Studio_$x.png $D/03_COVERS_HIGHLIGHTS/; done
# highlight cover: square crop centred on the logo (logo sits 160 px above centre)
ffmpeg -v error -y -i $W/E2A_Studio_Highlight_Cover.png -vf "crop=1080:1080:0:$((960-160-540))" $D/03_COVERS_HIGHLIGHTS/E2A_Studio_Highlight_Cover.png
ffmpeg -v error -y -i $W/E2A_Studio_Highlight_Work_With_Us.png -vf "crop=1080:1080:0:420" $D/03_COVERS_HIGHLIGHTS/E2A_Studio_Highlight_Work_With_Us.png
echo MUX DONE
