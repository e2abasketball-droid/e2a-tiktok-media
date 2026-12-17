#!/usr/bin/env python3
"""V2 audio: the one take per reel is placed in sentence chunks (positions from gen_v2.py), music edited to the 105.6 BPM grid
(groove/drop lands at 2.0 s = the immersion into the screen). Voice first: sidechain ducking, -14 LUFS, TP <= -1.
Reference mix = owner's reference song (NOT CLEARED, internal only). Clean mix = original ElevenLabs Music instrumental
(V1 asset, 0 new credits), time-stretched 0.9809 to the same grid. Music-free = narration only."""
import subprocess, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_v2 import A_CH, B_CH, C_CH
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAR, OUT = f'{ROOT}/10_NARRATION', f'{ROOT}/13_AUDIO_MIX'
REF = '/tmp/studio/music/ref.wav'
ORIG = f'{ROOT}/11_MUSIC/E2A_Studio_Original_Instrumental_ElevenMusic.mp3'
R = {'A': (A_CH, 39.0), 'B': (B_CH, 34.5), 'C': (C_CH, 32.4)}
STRETCH, ORIG_DROP, REF_GROOVE, DROP = 0.9809, 8.52, 2.0, 2.0
def run(c): subprocess.run(c, check=True)
def lufs(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r.split('I:')[-1].split('LUFS')[0]), float(r.split('Peak:')[-1].split('dBFS')[0])
def norm(src, dst, target=-14.0, tp=-1.8):
    I, P = lufs(src); g = target - I
    run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'volume={g:.2f}dB,alimiter=limit={10**(tp/20):.4f}:attack=3:release=60:level=disabled', '-ar', '48000', dst])
    return lufs(dst)
rep = {}
for x, (ch, dur) in R.items():
    if len(sys.argv) > 1 and x not in sys.argv[1:]: continue
    o = f'{OUT}/{x}'; os.makedirs(o, exist_ok=True)
    # narration chunks: each chunk trimmed between words (8 ms fades), delayed to its edit position, summed (no overlap)
    fc, ins = [], []
    for i, (a, b, v) in enumerate(ch):
        d = int(round(v * 1000))
        fc.append(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-0.008}:d=0.008,adelay={d}|{d}[c{i}]')
        ins.append(f'[c{i}]')
    fc.append(''.join(ins) + f'amix=inputs={len(ch)}:normalize=0,apad=pad_dur=3,atrim=0:{dur},highpass=f=70[v]')
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{NAR}/{x}_take.mp3', '-filter_complex', ';'.join(fc), '-map', '[v]', '-ar', '48000', '-ac', '2', f'{o}/{x}_Narration.wav'])
    run(['ffmpeg', '-v', 'error', '-y', '-i', f'{o}/{x}_Narration.wav', '-af', f'apad=whole_dur={dur}', '-ar', '48000', f'/tmp/v2s/{x}_nar_pad.wav'])
    os.replace(f'/tmp/v2s/{x}_nar_pad.wav', f'{o}/{x}_Narration.wav')  # pad to the exact reel length (in-graph apad after amix did not pad)
    d = DROP - REF_GROOVE
    run(['ffmpeg', '-v', 'error', '-y', '-i', REF, '-af', f'atrim=0:{dur},afade=t=out:st={dur-0.12}:d=0.12', '-ar', '48000', '-ac', '2', f'{o}/{x}_Music_Reference_UNLICENSED.wav'])
    st = ORIG_DROP / STRETCH - DROP
    run(['ffmpeg', '-v', 'error', '-y', '-i', ORIG, '-af', f'atempo={STRETCH},atrim={st}:{st+dur},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={dur-0.12}:d=0.12', '-ar', '48000', '-ac', '2', f'{o}/{x}_Music_Original.wav'])
    for tag, mus in (('Reference_UNLICENSED', f'{o}/{x}_Music_Reference_UNLICENSED.wav'), ('Clean', f'{o}/{x}_Music_Original.wav')):
        raw = f'/tmp/v2s/{x}_{tag}_raw.wav'
        gv = -15.0 - lufs(f'{o}/{x}_Narration.wav')[0]; gm = -17.5 - lufs(mus)[0]
        run(['ffmpeg', '-v', 'error', '-y', '-i', f'{o}/{x}_Narration.wav', '-i', mus, '-filter_complex',
             f'[1:a]volume={gm:.2f}dB[m];[0:a]volume={gv:.2f}dB,asplit=2[v][sc];[m][sc]sidechaincompress=threshold=0.012:ratio=20:attack=80:release=600:knee=4:makeup=1[md];'
             '[md]asplit=2[md1][md2];[v][md1]amix=inputs=2:normalize=0:duration=first[out]', '-map', '[out]', '-ar', '48000', raw, '-map', '[md2]', '-ar', '48000', f'{o}/{x}_Music_{tag}_Ducked.wav'])
        rep[f'{x}_{tag}'] = norm(raw, f'{o}/{x}_Full_Mix_{tag}.wav')
    rep[f'{x}_MusicFree'] = norm(f'{o}/{x}_Narration.wav', f'{o}/{x}_Music_Free_Mix.wav')
json.dump({k: {'integrated_lufs': v[0], 'true_peak_dbfs_approx': v[1]} for k, v in rep.items()}, open(f'{OUT}/loudness.json', 'w'), indent=1)
print(json.dumps(rep))
