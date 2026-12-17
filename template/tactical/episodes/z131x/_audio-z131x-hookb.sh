#!/bin/bash
# Hook B preview audio (run from template/ after _audio-z131x.sh): the take's hook B line (one natural segment, recorded in the SAME
# take) through the SAME voice chain, over the first 4 s of the SAME bed, with the SAME fixed master gain as the main mix.
set -e
V=tactical/episodes/z131x
python3 $V/_voice-z131x.py --part hookb --duration 4.0
ffmpeg -v error -y -i public/z131x/voice-hookb.wav -af "highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.5,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-26dB:ratio=2.6:attack=4:release=150:knee=4:makeup=1" -ar 48000 -c:a pcm_s24le /tmp/z131x/voice-hookb.proc.wav
I=$(ffmpeg -nostats -i /tmp/z131x/sum.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i /tmp/z131x/voice-hookb.proc.wav -t 4.0 -i public/z131x/music.mp3 -filter_complex "[0:a]aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo,atrim=0:4.0[m];[v][m]amix=inputs=2:duration=first:normalize=0,volume=${G}dB,alimiter=limit=-1.5dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le public/z131x/mix-hookb.wav
echo "hook B mix gain $G dB"
