"""V005 audio = V004 premix + ONE subtle SFX on 'Dream' (title entrance). Same fixed gain + limiter as V004."""
import numpy as np, subprocess, json, sys
SR = 48000; V4 = '/tmp/bdl/v4/audio'; OUT = '/tmp/bdl/v5/audio'
SFX = '/home/user/e2a-tiktok-media/template/public/sfx/e2a/07_reveals/reveal_air.flac'
T_SFX, DB = 9.12, float(sys.argv[1]) if len(sys.argv) > 1 else -24.0
def load(p, ch=2):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(b, np.float32).reshape(-1, ch).copy()
def lufs(p):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(r.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
pre = load(f'{V4}/stem_premix.wav')
gain = -14.0 - lufs(f'{V4}/stem_premix.wav')          # identical to V004's gain (same premix)
s = load(SFX) * 10 ** (DB / 20); i = int(T_SFX * SR)
pre[i:i + len(s)] += s[:len(pre) - i]
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s24le', f'{OUT}/stem_premix.wav'], input=pre.tobytes())
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/stem_premix.wav', '-af',
                f'volume={gain + 0.3:.2f}dB,alimiter=limit=0.85:attack=3:release=60:level=disabled,aresample=48000',
                '-c:a', 'pcm_s24le', f'{OUT}/mix_master.wav'])
print(json.dumps({'gain_db': round(gain, 2), 'sfx': [T_SFX, DB], 'sfx_len_s': round(len(s) / SR, 2)}))
