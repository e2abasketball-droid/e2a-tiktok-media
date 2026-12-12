#!/bin/bash
# BHBS audio (run from template/): no narration (not requested; ElevenLabs credits need owner OK). Music bed from the E2A library
# (music-only, no basketball one-shots, NO ball bounce) + SFX events from the E2A Sound Design Library -> one fixed gain to -14 LUFS
# + limiter (TP <= -1) -> Audio Quality Gate. Also makes the 10.03 s bed for the three camera renders.
set -e
V=tactical/episodes/bhbs; O=/tmp/bhbs/audio; mkdir -p $O
TR=${TRACK:-trap_a}
python3 $V/_gen-bhbs-reel.py --out $O/props.json --meta $O/meta.json > /dev/null
python3 - <<PY
import json
p=json.load(open('$O/props.json'))['episode']; m=json.load(open('$O/meta.json'))
json.dump(p['words'],open('$O/words.json','w'))
c=m['cuts']; mk=p['plays']['bh']['marks']
make_b5=c['b5']+ (1.0 + (mk['make']-7.6)/((8.75-7.6)/(2.3-1.0)))
ev=[dict(id='hook',type='HOOK_IMPACT',sound='impact_hook_sub_a',t=0.05,priority=1,gain_db=-5,visual='hook title'),
    dict(id='toreal',type='TACTICAL_TRANSITION',sound='whoosh_deep_a',t=c['real'],anchor='peak',priority=3,gain_db=-8,visual='cut to the real play'),
    dict(id='to3d',type='TACTICAL_TRANSITION',sound='whoosh_quick_a',t=c['b1'],anchor='peak',priority=3,gain_db=-9,visual='back to 3D breakdown'),
    dict(id='tag2',type='PLAYER_HIGHLIGHT',sound='click_tag_on',t=c['b2']+0.05,priority=4,gain_db=-10,visual='OFF-BALL SCREENS'),
    dict(id='tag3',type='PLAYER_HIGHLIGHT',sound='click_tag_on',t=c['b3']+0.05,priority=4,gain_db=-10,visual='HANDOFF'),
    dict(id='tag4',type='PLAYER_HIGHLIGHT',sound='click_precise_a',t=c['b4']+0.05,priority=4,gain_db=-10,visual='BACK SCREEN'),
    dict(id='sting',type='PAYOFF',sound='resolve_sting_final',t=round(make_b5,2),priority=2,gain_db=-7,visual='OPEN DUNK make')]
json.dump(dict(version='BHBS',fps=30,density=dict(max_events=10,max_impacts=2),design='Music-led, no voice: hook impact, whooshes in/out of the real play, tag clicks on breakdown labels, riser + sting on the dunk. No bounces, no squeaks.',
  voice='$O/silence.wav',words='$O/words.json',library='$(pwd)/public/sfx/e2a/library.json',duration=m['duration'],events=ev),open('$O/events.json','w'),indent=1)
print(m['duration'], c)
PY
DUR=$(python3 -c "import json;print(json.load(open('$O/meta.json'))['duration'])")
B1=$(python3 -c "import json;print(json.load(open('$O/meta.json'))['cuts']['b1'])")
ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=mono -t $DUR -c:a pcm_s24le $O/silence.wav
E2A_MIX_OVERRIDE='{"silenceBeforePayoff": 0}' python3 ../music/e2a_music.py --words $O/words.json --story tactical --track $TR --out $O/music.mp3 --duration $DUR --drop-at 2.2 --payoff-at $B1 \
  --history "" --no-sfx --soft-edges > /dev/null
python3 ../tools/audio/e2a_sound_events.py render $O/events.json --out $O/sfx > $O/sfx.log
ffmpeg -v error -y -i $O/music.mp3 -i $O/sfx/sfx_sum.wav -filter_complex "[0:a]aformat=channel_layouts=stereo,apad,atrim=0:$DUR[m];[1:a]aformat=channel_layouts=stereo[s];[m][s]amix=inputs=2:duration=first:normalize=0" -ar 48000 -c:a pcm_f32le $O/sum.wav
I=$(ffmpeg -nostats -i $O/sum.wav -af ebur128 -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | awk '{print $2}')
G=$(python3 -c "print(round(-14.0 - ($I), 2))")
ffmpeg -v error -y -i $O/sum.wav -af "volume=${G}dB,alimiter=limit=-2.8dB:level=disabled:attack=1:release=60:asc=1" -ar 48000 -c:a pcm_s24le $O/mix.final.wav
echo "AUDIO bhbs track $TR dur $DUR sum $I LUFS gain $G dB"
ffmpeg -nostats -i $O/mix.final.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
python3 ../tools/audio/e2a_audio_gate.py --events $O/sfx/events.resolved.json --music $O/music.mp3 --mix $O/mix.final.wav --version BHBS --md $O/gate-mix.md | tail -4
