"""Pre-roll frames of an incoming shot (same LUT, same speed) for true overlapping transitions in V003B.
usage: preroll3.py sid:k ...  -> /tmp/ose8/pic/A/{sid}_pre.npy (k x 1920 x 1080 x 3, uint8 full range RGB)"""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tl3
SH = {s[0]: s for s in tl3.frames('A')}
for arg in sys.argv[1:]:
    sid, k = arg.split(':'); k = int(k); _, f0, f1, src, sin, sp, mode = SH[sid]
    st = sin - k / 30 * sp; lut = f'/tmp/ose8/lut/A_{sid}.cube'
    vf = (f'trim=start={st:.4f}:duration={k / 30 * sp + 0.3:.4f},setpts=(PTS-STARTPTS)/{sp},fps=30,trim=end_frame={k},'
          f'scale=1080:1920:in_range=full:out_range=full,format=rgb24,lut3d={lut}')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', tl3.SRC[src], '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    np.save(f'/tmp/ose8/pic/A/{sid}_pre.npy', a); print(sid, a.shape)
