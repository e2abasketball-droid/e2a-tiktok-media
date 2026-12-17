#!/usr/bin/env python3
"""Audio stems + mixes for reels A/B/C. Voice first: music ducked under the narrator by sidechain (~8-11 dB), -14 LUFS / TP<=-1.
   Reference mix = owner's reference song (NOT CLEARED, internal only). Clean mix = original ElevenLabs Music instrumental,
   time-stretched 0.9809 so its grid matches the reference grid (105.6 BPM), drop aligned to the same edit point."""
import subprocess, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAR, OUT = f'{ROOT}/10_NARRATION', f'{ROOT}/13_AUDIO_MIX'
REF = '/tmp/studio/music/ref.wav'
ORIG = f'{ROOT}/11_MUSIC/E2A_Studio_Original_Instrumental_ElevenMusic.mp3'
R = {'A': (36.04, 36.4, 2.84), 'B': (36.68, 36.9, 3.56), 'C': (35.80, 36.0, 2.92)}  # cut, duration, drop time
STRETCH, ORIG_DROP, REF_GROOVE = 0.9809, 8.52, 2.0
def run(c): subprocess.run(c, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(r.split('I:')[-1].split('LUFS')[0]); P = float(r.split('Peak:')[-1].split('dBFS')[0]); return I, P
def norm(src, dst, target=-14.0, tp=-1.8):
    I, P = lufs(src); g = target - I
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'volume={g:.2f}dB,alimiter=limit={10**(tp/20):.4f}:attack=3:release=60:level=disabled', '-ar', '48000', dst])
    return lufs(dst)
rep = {}
for x, (cut, dur, drop) in R.items():
    o = f'{OUT}/{x}'; os.makedirs(o, exist_ok=True)
    # narration: trimmed at the loop cut (25 ms fade), padded to the reel length
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{NAR}/{x}_take.mp3', '-af', f'atrim=0:{cut},afade=t=out:st={cut-0.025}:d=0.025,apad=whole_dur={dur},highpass=f=70', '-ar', '48000', '-ac', '2', f'{o}/{x}_Narration.wav'])
    # reference song: delayed so its groove (2.0 s) lands on the drop
    d = drop - REF_GROOVE
    run(['ffmpeg', '-v', 'error', '-y', '-i', REF, '-af', f'adelay={int(d*1000)}|{int(d*1000)},atrim=0:{dur},afade=t=out:st={dur-0.12}:d=0.12', '-ar', '48000', '-ac', '2', f'{o}/{x}_Music_Reference_UNLICENSED.wav'])
    # clean instrumental: stretched, trimmed so the drop lands on the same time
    st = ORIG_DROP / STRETCH - drop
    run(['ffmpeg', '-v', 'error', '-y', '-i', ORIG, '-af', f'atempo={STRETCH},atrim={st}:{st+dur},asetpts=PTS-STARTPTS,afade=t=out:st={dur-0.12}:d=0.12', '-ar', '48000', '-ac', '2', f'{o}/{x}_Music_Original.wav'])
    for tag, mus in (('Reference_UNLICENSED', f'{o}/{x}_Music_Reference_UNLICENSED.wav'), ('Clean', f'{o}/{x}_Music_Original.wav')):
        raw = f'/tmp/studio/{x}_{tag}_raw.wav'
        gv = -15.0 - lufs(f'{o}/{x}_Narration.wav')[0]; gm = -17.5 - lufs(mus)[0]
        duck = f'{o}/{x}_Music_{tag}_Ducked.wav'
        run(['ffmpeg', '-v', 'error', '-y', '-i', f'{o}/{x}_Narration.wav', '-i', mus, '-filter_complex',
             f'[1:a]volume={gm:.2f}dB[m];[0:a]volume={gv:.2f}dB,asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.012:ratio=20:attack=80:release=500:knee=4:makeup=1[md];'
             '[md]asplit=2[md1][md2];[v][md1]amix=inputs=2:normalize=0:duration=first[out]', '-map', '[out]', '-ar', '48000', raw, '-map', '[md2]', '-ar', '48000', duck])
        rep[f'{x}_{tag}'] = norm(raw, f'{o}/{x}_Full_Mix_{tag}.wav')
    rep[f'{x}_MusicFree'] = norm(f'{o}/{x}_Narration.wav', f'{o}/{x}_Music_Free_Mix.wav')
json.dump({k: {'integrated_lufs': v[0], 'true_peak_dbfs_approx': v[1]} for k, v in rep.items()}, open(f'{OUT}/loudness.json', 'w'), indent=1)
print(json.dumps(rep))
