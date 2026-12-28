"""E2A Padel Studio: frames + sound -> master, and the checks a master has to pass.

    python3 tools/padel/finish.py film.json <frames dir> sound.wav out.mp4 [--sheet sheet.jpg]
"""
import argparse
import json
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('film')
ap.add_argument('frames')
ap.add_argument('sound')
ap.add_argument('out')
ap.add_argument('--sheet')
ap.add_argument('--check', action='store_true', help='only the checks on an mp4 that exists')
a = ap.parse_args()
F = json.load(open(a.film))
n, fps, W, H = round(F['duration'] * F['fps']), F['fps'], F['width'], F['height']
names = [os.path.join(a.frames, f'f{i:05d}.jpg') for i in range(n)]
missing = [i for i, p in enumerate(names) if not os.path.exists(p)]
if missing:
    sys.exit(f'{len(missing)} frames missing: {missing[:8]}')
if not a.check:
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(a.frames, 'f%05d.jpg'), '-i', a.sound, '-frames:v', str(n), '-vf', 'scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-maxrate', '26M', '-bufsize', '52M', '-profile:v', 'high', '-g', str(fps), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv',
                    '-c:a', 'aac', '-b:a', '320k', '-ar', '48000', '-t', f'{n / fps:.3f}', '-movflags', '+faststart', a.out], check=True)

# the checks look at the file that is delivered, not at the frames
bad = []
info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-show_entries', 'stream=codec_name,width,height,r_frame_rate,nb_read_packets,pix_fmt,duration', '-of', 'json', a.out], capture_output=True, text=True).stdout)['streams']
v = next(s for s in info if 'width' in s)
if (v['width'], v['height'], v['r_frame_rate'], int(v['nb_read_packets'])) != (W, H, f'{fps}/1', n):
    bad.append(f'format {v}')
w, h = 160, round(160 * H / W / 2) * 2
raw = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', a.out, '-vf', f'scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout, np.uint8).reshape(-1, h, w, 3)
mean = raw.mean((1, 2, 3))
d = np.abs(np.diff(raw.astype(np.int16), axis=0)).mean((1, 2, 3))
card = round(F['end']['card'] * fps)
cuts = {int(np.ceil(s['from'] * fps - 1e-6)) for s in F['shots']}      # first frame of the new shot
if len(raw) != n:
    bad.append(f'{len(raw)} decoded frames of {n}')
if (mean < 12).any():
    bad.append(f'black frames {np.where(mean < 12)[0][:8].tolist()}')
if (mean[:card - 12] > 200).any():
    bad.append('white frames before the end card')
if (d[:card - 12] < 0.02).any():
    bad.append(f'frozen frames {np.where(d[:card - 12] < 0.02)[0][:8].tolist()}')
jump = [i + 1 for i in range(1, len(d) - 1) if d[i] > 9 and d[i] > 4 * max(d[i - 1], d[i + 1]) and not any(abs(i + 1 - c) <= 1 for c in cuts) and i + 1 < card - 12]
if jump:
    bad.append(f'jumps outside a cut {jump[:8]}')
seen = [c for c in sorted(cuts) if 0 < c < n and d[c - 1] < 3]
if seen:
    bad.append(f'cuts without a change of picture {seen}')
e = subprocess.run(['ffmpeg', '-nostats', '-i', a.out, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
e = e[e.rfind('Summary:'):]
I, TP = float(re.search(r'I:\s+(-?[\d.]+)', e)[1]), float(re.search(r'Peak:\s+(-?[\d.]+)', e)[1])
if abs(I + 14) > 1 or TP > -1:
    bad.append(f'loudness {I} LUFS, peak {TP} dBTP')
print(json.dumps({'file': a.out, 'MB': round(os.path.getsize(a.out) / 1e6, 1), 'size': [v['width'], v['height']], 'frames': n, 'seconds': round(n / fps, 2), 'LUFS': I, 'dBTP': TP, 'darkest_mean': round(float(mean.min()), 1), 'problems': bad}, ensure_ascii=False))
if a.sheet:
    cols, tw = (12, 160) if H > W else (8, 300)
    th, T = round(tw * H / W), list(range(0, n, round(0.6 * fps)))
    S = Image.new('RGB', (cols * tw, -(-len(T) // cols) * th))
    for k, i in enumerate(T):
        im = Image.open(names[i]).convert('RGB').resize((tw, th), Image.BILINEAR)
        ImageDraw.Draw(im).text((4, th - 14), f'{i / fps:.1f}', fill=(255, 255, 0))
        S.paste(im, (k % cols * tw, k // cols * th))
    S.save(a.sheet, quality=88)
sys.exit(1 if bad else 0)
