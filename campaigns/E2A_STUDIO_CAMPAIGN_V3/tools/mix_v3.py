#!/usr/bin/env python3
"""E2A Studio V3 mix: stems (voice / music) + full mix + music-free master per version.
Voice: chosen take, phrase blocks placed per 12_REMOTION_COMPOSITIONS/<X>_V3_audio_plan.json, HPF 80 Hz, gentle level compression
(2:1), soft de-ess, fixed gain to about -15 LUFS. Music: E2A_Hammer_Action_Music.wav (owner file, sha 9f509418...feea8b) from
source 1.15 s, no stretch; its own 0.1 s stops land on cuts; soft presence dip (-2.5 dB @ 2.5 kHz) only under the voice
(sidechain-keyed band) is approximated by a fixed gentle dip + sidechain ducking (attack 80 ms, release 350 ms, no pumping);
in voice gaps the music recovers by itself (+3..6 dB). End: last phrase downbeat, short clean fade. Master: fixed gain +
4x-oversampled limiter, target about -14.5 LUFS, true peak <= -1 dBTP. No SFX, no ball bounces, no notification sounds."""
import json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MUSIC = os.environ.get('MUSIC', '/tmp/v3/music/hammer_src.wav')
def run(c): subprocess.run(c, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(r.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0]); P = float(r.split('True peak:')[1].split('Peak:')[1].split('dBFS')[0])
    return I, P
def gain_to(src, dst, target, extra=''):
    I, _ = lufs(src)
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'volume={target - I:.2f}dB{extra}', '-ar', '48000', '-ac', '2', '-c:a', 'pcm_s24le', dst])

for x in (sys.argv[1:] or ['A', 'B', 'C']):
    plan = json.load(open(f'{ROOT}/12_REMOTION_COMPOSITIONS/{x}_V3_audio_plan.json'))
    dur = json.load(open(f'{ROOT}/12_REMOTION_COMPOSITIONS/{x}_V3_COMMERCIAL_props.json'))['duration']
    take = f"{ROOT}/10_NARRATION/{plan['take']}_take.mp3"
    o = f'{ROOT}/13_AUDIO_MIX/{x}'; os.makedirs(o, exist_ok=True); tmp = f'/tmp/v3/mix_{x}'; os.makedirs(tmp, exist_ok=True)
    # 1) voice placement (blocks cut in silences; 15 ms fades at block edges, inside silence)
    fc, ins = [], []
    for i, (a, b, v) in enumerate(plan['blocks']):
        fc.append(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b - a - 0.015:.3f}:d=0.015,adelay={int(v * 1000)}|{int(v * 1000)}[v{i}]')
        ins.append(f'[v{i}]')
    fc.append(''.join(ins) + f'amix=inputs={len(ins)}:normalize=0[vm]')
    run(['ffmpeg', '-v', 'error', '-y', '-i', take, '-filter_complex', ';'.join(fc), '-map', '[vm]', '-ar', '48000', '-ac', '1', f'{tmp}/v_raw.wav'])
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/v_raw.wav', '-af', f'apad=whole_dur={dur},highpass=f=80,acompressor=threshold=0.1:ratio=2:attack=8:release=140:makeup=1,deesser=i=0.25', '-ar', '48000', f'{tmp}/v_proc.wav'])
    gain_to(f'{tmp}/v_proc.wav', f'{o}/{x}_Stem_Voice.wav', -15.0)
    # 2) music bed (no stretch), clean end: fade into the end of the reel
    f0, f1 = plan['music']['fade']
    run(['ffmpeg', '-v', 'error', '-y', '-ss', str(plan['music']['src_in']), '-t', str(dur), '-i', MUSIC, '-af',
         f'equalizer=f=2500:t=o:w=1.2:g=-2.5,afade=t=in:d=0.03,afade=t=out:st={f0}:d={f1 - f0:.2f},apad=whole_dur={dur}', '-ar', '48000', '-ac', '2', f'{tmp}/m_raw.wav'])
    gain_to(f'{tmp}/m_raw.wav', f'{tmp}/m_lvl.wav', -17.0)
    # 3) sidechain ducking keyed by the voice (moderate: ~8-11 dB under speech, recovers in the gaps)
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/m_lvl.wav', '-i', f'{o}/{x}_Stem_Voice.wav', '-filter_complex',
         '[0:a][1:a]sidechaincompress=threshold=0.018:ratio=6:attack=80:release=350:knee=4:makeup=1[md]', '-map', '[md]', '-c:a', 'pcm_s24le', f'{o}/{x}_Stem_Music_Ducked.wav'])
    # 4) full mix + music-free master (voice only), fixed gain + oversampled TP limiter
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{o}/{x}_Stem_Voice.wav', '-i', f'{o}/{x}_Stem_Music_Ducked.wav', '-filter_complex',
         '[0:a][1:a]amix=inputs=2:normalize=0[m]', '-map', '[m]', '-c:a', 'pcm_s24le', f'{tmp}/full_sum.wav'])
    for src, name, tgt in [(f'{tmp}/full_sum.wav', 'Full_Mix', -14.5), (f'{o}/{x}_Stem_Voice.wav', 'Music_Free', -15.0)]:
        I, _ = lufs(src)
        run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'volume={tgt - I:.2f}dB,aresample=192000,alimiter=limit=0.79:attack=3:release=60:level=disabled,aresample=48000',
             '-c:a', 'pcm_s24le', f'{o}/{x}_{name}.wav'])
    rep = {n: dict(zip(('lufs', 'tp'), lufs(f'{o}/{x}_{n}.wav'))) for n in ('Full_Mix', 'Music_Free', 'Stem_Voice', 'Stem_Music_Ducked')}
    json.dump(rep, open(f'{o}/{x}_loudness.json', 'w'), indent=1); print(x, rep)
