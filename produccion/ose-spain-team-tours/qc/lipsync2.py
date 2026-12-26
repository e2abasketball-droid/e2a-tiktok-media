"""Picture/voice sync of every founder shot: find the source-take frame offset that best matches the edited picture
(frame-exact seeks: ss = (frame - 0.5)/fps lands on that frame). 0 = picture frame t shows the take at t - voice_start."""
import subprocess, numpy as np, sys
sys.path.insert(0, '/tmp/ose/edit'); import timeline as T
fr = lambda t: int(t * T.FPS + 0.5)
vstart = {k: fr(t) / T.FPS for k, t in T.VOICE}
def frames(path, ss, n):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(0, ss):.6f}', '-i', path, '-vf', 'fps=30,scale=135:240,format=gray', '-frames:v', str(n), '-f', 'rawvideo', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.uint8).reshape(-1, 240, 135).astype(np.float32)
    return (x - x.mean((1, 2), keepdims=True)) / (x.std((1, 2), keepdims=True) + 1e-3)
for sid, gi, go, src, si, sp in T.SHOTS:
    if not src.startswith('A'): continue
    f0, f1 = fr(gi), fr(go); n = min(f1 - f0, 60) - 2
    ed = frames('/tmp/ose/rm/public/pic.mp4', (f0 + 1 - 0.5) / 30, n)       # skip the first frame of the shot
    s0 = (f0 + 1) / 30 - vstart[src]
    sc = {}
    for off in range(-3, 4):
        so = frames(T.SRC[src], s0 + (off - 0.5) / 30, n); m = min(len(ed), len(so))
        sc[off] = float(np.mean(np.abs(ed[:m] - so[:m])))
    best = min(sc, key=sc.get)
    print(f'{sid} {src} best={best:+d}  ' + ' '.join(f'{k:+d}:{v:.3f}' for k, v in sc.items()))
