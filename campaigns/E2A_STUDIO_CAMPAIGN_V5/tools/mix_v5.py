#!/usr/bin/env python3
"""E2A Studio V5 mix (from mix_v4; take A4a, V4 voice blocks with the last block +0.3 s): separate stems (voice / music / SFX) + full mix + music-free master.
Voice: take A4a placed in the gen_v4 blocks (cuts inside measured silences, 15 ms edge fades), HPF 80 Hz, gentle 2:1, soft
de-ess, about -15 LUFS. Music: E2A_Hammer_Action_Music.wav (owner file, licence UNVERIFIED) RECUT from scratch:
  A  source 1.150 s -> timeline 0.000 (event-map in-point; the source's strong onset 4.46 lands on the 3.27 s camera move)
  B  source 36.76 s -> timeline 22.98 s; 0.12 s equal-power crossfade, so the phrase downbeat at source 36.94 s hits at 23.16 s
     exactly on "Your colours" (75 ms from A's beat grid, masked by the hit); +1.5 dB = musical lift for Northgate
  C  closing (V5): the source hit at 64.10 s lands at 32.55 s, 0.19 s after "content" (32.36 s); the breakdown that follows is
     the natural tail (light room echo), decaying to the last frame (33.2 s): no hard cut, no repeat
Ducking: sidechain keyed by the voice (attack 80 ms, release 350 ms); music is louder in the visual-only moments by itself.
SFX: E2A Sound Design Library (synthetic, E2A-owned) via tools/audio/e2a_sound_events.py, own stem. No ball bounces.
Master: fixed gain + 4x oversampled limiter, -14.5 LUFS, true peak <= -1 dBTP."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(os.path.dirname(ROOT))
MUSIC = os.environ.get('MUSIC', '/tmp/v3/music/hammer_src.wav')
TMP = '/tmp/v5/mix'; os.makedirs(TMP, exist_ok=True)
O = f'{ROOT}/13_AUDIO_MIX'; os.makedirs(O, exist_ok=True)
def run(c): subprocess.run(c, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0]), float(r.split('True peak:')[1].split('Peak:')[1].split('dBFS')[0])
def gain_to(src, dst, target, extra=''):
    I, _ = lufs(src)
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'volume={target - I:.2f}dB{extra}', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', dst])

plan = json.load(open(f'{ROOT}/12_REMOTION_COMPOSITIONS/A_V5_audio_plan.json')); dur = plan['duration']
take = f"{ROOT}/../E2A_STUDIO_CAMPAIGN_V4/10_NARRATION/{plan['take']}_take.mp3"
# 1) voice
fc, ins = [], []
for i, (a, b, v) in enumerate(plan['blocks']):
    fc.append(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b - a - 0.015:.3f}:d=0.015,adelay={int(round(v * 1000))}|{int(round(v * 1000))}[v{i}]'); ins.append(f'[v{i}]')
fc.append(''.join(ins) + f'amix=inputs={len(ins)}:normalize=0[vm]')
run(['ffmpeg', '-v', 'error', '-y', '-i', take, '-filter_complex', ';'.join(fc), '-map', '[vm]', '-ar', '48000', '-ac', '1', f'{TMP}/v_raw.wav'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/v_raw.wav', '-af', f'apad=whole_dur={dur},atrim=0:{dur},highpass=f=80,acompressor=threshold=0.1:ratio=2:attack=8:release=140:makeup=1,deesser=i=0.25', '-ar', '48000', f'{TMP}/v_proc.wav'])
gain_to(f'{TMP}/v_proc.wav', f'{O}/A_V5_Stem_Voice.wav', -15.0)
# words file (phrase level) for the SFX engine
phr = json.load(open(f'{ROOT}/../E2A_STUDIO_CAMPAIGN_V4/10_NARRATION/A4a_take_phr.json'))
def m(t):
    for a, b, v in plan['blocks']:
        if a - 1e-6 <= t <= b + 1e-6: return t - a + v
    return t
json.dump({'words': [{'text': p[2], 'start': round(m(p[0]), 3), 'end': round(m(p[1]), 3)} for p in phr]}, open(f'{TMP}/words.json', 'w'))
# 2) music recut A | B | C
A_IN, B_AT, B_IN, C_AT, C_IN, X = 1.15, 22.98, 36.76, 32.43, 63.98, 0.12
fcm = (f'[0:a]atrim={A_IN}:{A_IN + B_AT + X},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={B_AT}:d={X}:curve=qsin[a];'
       f'[0:a]atrim={B_IN}:{B_IN + (C_AT - B_AT) + 0.10},asetpts=PTS-STARTPTS,afade=t=in:d={X}:curve=qsin,afade=t=out:st={C_AT - B_AT}:d=0.10,volume=1.19,adelay={int(B_AT * 1000)}|{int(B_AT * 1000)}[b];'
       f'[0:a]atrim={C_IN}:{C_IN + dur - C_AT},asetpts=PTS-STARTPTS,afade=t=in:d=0.10:curve=qsin,aecho=0.8:0.6:110|190:0.22|0.14,afade=t=out:st=0.14:d={dur - C_AT - 0.16:.2f}:curve=qsin,adelay={int(C_AT * 1000)}|{int(C_AT * 1000)}[c];'
       f'[a][b][c]amix=inputs=3:normalize=0,apad=whole_dur={dur},atrim=0:{dur},equalizer=f=2500:t=o:w=1.2:g=-2.5[mo]')
run(['ffmpeg', '-v', 'error', '-y', '-i', MUSIC, '-filter_complex', fcm, '-map', '[mo]', '-ar', '48000', '-ac', '2', f'{TMP}/m_raw.wav'])
gain_to(f'{TMP}/m_raw.wav', f'{TMP}/m_lvl.wav', -16.3)
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/m_lvl.wav', '-i', f'{O}/A_V5_Stem_Voice.wav', '-filter_complex',
     '[0:a][1:a]sidechaincompress=threshold=0.018:ratio=6:attack=80:release=350:knee=4:makeup=1[md]', '-map', '[md]', '-c:a', 'pcm_s24le', f'{O}/A_V5_Stem_Music_Ducked.wav'])
run(['cp', f'{TMP}/m_lvl.wav', f'{O}/A_V5_Stem_Music_Undicked.wav'])
# 3) SFX stem
ev = json.load(open(f'{ROOT}/tools/sfx_events_v5.json'))
ev.update(voice=f'{O}/A_V5_Stem_Voice.wav', words=f'{TMP}/words.json', duration=dur)
json.dump(ev, open(f'{TMP}/events.json', 'w'), indent=1)
run(['python3', f'{REPO}/tools/audio/e2a_sound_events.py', 'render', f'{TMP}/events.json', '--out', f'{TMP}/sfx'])
run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/sfx/sfx_sum.wav', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', f'{O}/A_V5_Stem_SFX.wav'])
# 4) full mix + music-free (voice + SFX)
def master(inputs, name, tgt):
    n = len(inputs); args = sum((['-i', f] for f in inputs), [])
    run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', ''.join(f'[{i}:a]' for i in range(n)) + f'amix=inputs={n}:normalize=0[m]', '-map', '[m]', '-c:a', 'pcm_s24le', f'{TMP}/{name}_sum.wav'])
    I, _ = lufs(f'{TMP}/{name}_sum.wav')
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{TMP}/{name}_sum.wav', '-af', f'volume={tgt - I:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=3:release=60:level=disabled,aresample=48000',
         '-c:a', 'pcm_s24le', f'{O}/A_V5_{name}.wav'])
master([f'{O}/A_V5_Stem_Voice.wav', f'{O}/A_V5_Stem_Music_Ducked.wav', f'{O}/A_V5_Stem_SFX.wav'], 'Full_Mix', -14.5)
master([f'{O}/A_V5_Stem_Voice.wav', f'{O}/A_V5_Stem_SFX.wav'], 'Music_Free', -14.6)
rep = {n: dict(zip(('lufs', 'tp'), lufs(f'{O}/A_V5_{n}.wav'))) for n in ('Full_Mix', 'Music_Free', 'Stem_Voice', 'Stem_Music_Ducked', 'Stem_SFX')}
json.dump(rep, open(f'{O}/A_V5_loudness.json', 'w'), indent=1); print(rep)
