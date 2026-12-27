"""Re-composite only frames n0..n1 of an existing render (base picture for those frames, rest copied). usage: patch3.py V n0 n1 [nosubs]"""
import sys, subprocess, numpy as np
sys.argv = [sys.argv[0], sys.argv[1]] + (['nosubs'] if 'nosubs' in sys.argv else []) + ['_', sys.argv[2], sys.argv[3]]
V = sys.argv[1]; n0, n1 = int(sys.argv[-2]), int(sys.argv[-1]); tag = '_nosubs' if 'nosubs' in sys.argv else ''
sys.path.insert(0, '/tmp/ose8/edit'); import gfx3 as g
W, H = 1080, 1920; src = f'/tmp/ose8/out/{V}_pic{tag}.mp4'; out = f'/tmp/ose8/out/{V}_pic{tag}_p.mp4'
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', 'scale=in_range=tv:out_range=full', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
base = g.frames_in(n0)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-vf', 'scale=out_range=tv:in_range=full',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out], stdin=subprocess.PIPE)
n = 0
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if n0 <= n <= n1:
        k, f = next(base); assert k == n; b = g.compose(n, f).tobytes()
    enc.stdin.write(b); n += 1
enc.stdin.close(); enc.wait(); print('patched', V, tag, n, 'frames')
