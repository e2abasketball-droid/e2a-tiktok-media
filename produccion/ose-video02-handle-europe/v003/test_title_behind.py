"""Test: title-behind-player variant on o3 (real leap), vs the ball-reveal title. Writes stills + a short clip."""
import sys, subprocess, numpy as np
sys.path.insert(0, '/tmp/ose8/edit'); import e2afx as fx
from e2afx import F, text_img, shadowed, paste_c, ease, WHITE, ORANGE, TITLE
from PIL import Image
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', '/tmp/ose8/pic/A/o3.mp4', '-vf', 'scale=in_range=tv:out_range=full', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3); M = np.load('/tmp/ose8/pic/A/o3_matte.npz')['m']
out = []
for i, f in enumerate(fr):
    img = f.astype(np.float32); lay = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); k = ease(i / 8)
    paste_c(lay, shadowed(text_img('THE EUROPEAN', F(TITLE, 118), WHITE, track=5), 8, 0.3), 540, 760, 1, reveal=k)
    paste_c(lay, shadowed(text_img('CHALLENGE', F(TITLE, 214), ORANGE, track=6), 10, 0.3), 540, 920, 1, reveal=k)
    a = np.array(lay).astype(np.float32); al = fx.occlude(a[..., 3:] / 255, M[min(i, len(M) - 1)])
    out.append(np.clip(img * (1 - al) + a[..., :3] * al, 0, 255).astype(np.uint8))
for j in [6, 12, 18]: Image.fromarray(out[min(j, len(out) - 1)]).save(f'/tmp/ose8/test/title_behind_player_{j}.jpg', quality=90)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', '30', '-i', '-', '-vf', 'scale=out_range=tv:in_range=full',
                      '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', '/tmp/ose8/test/title_behind_player.mp4'], stdin=subprocess.PIPE)
for o in out: p.stdin.write(o.tobytes())
p.stdin.close(); p.wait(); print('ok', len(out))
