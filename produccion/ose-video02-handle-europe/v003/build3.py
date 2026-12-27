#!/usr/bin/env python3
"""V003 picture build: per-shot measured white balance + exposure, shared filmic look via a 3D LUT per shot,
real-frame speed (59.94 source -> 30p, nearest frame, no interpolation), freeze frames. usage: build2.py A|B [ids...]"""
import sys, os, subprocess, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__)); import tl3 as tl2
V = sys.argv[1]; ONLY = set(sys.argv[2:])
OUT = f'/tmp/ose8/pic/{V}'; os.makedirs(OUT, exist_ok=True); os.makedirs('/tmp/ose8/lut', exist_ok=True)

def sample(src, t0, t1):
    ims = []
    for t in np.linspace(t0, max(t0, t1 - 0.05), 5):
        p = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.3f}', '-i', src, '-frames:v', '1', '-vf', 'scale=270:480:in_range=full',
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(p) == 270 * 480 * 3: ims.append(np.frombuffer(p, np.uint8).reshape(480, 270, 3) / 255.)
    return np.stack(ims)

def measure(x):
    mx, mn = x.max(-1), x.min(-1); s = (mx - mn) / (mx + 1e-6)
    neu = (s < 0.12) & (mx > 0.25) & (mx < 0.92)
    g = np.array([1., 1., 1.])
    if neu.sum() > 500:
        m = x[neu].mean(0); g = (m.mean() / m) ** 0.6          # 60 % of the way to neutral greys (brick, pads, whites)
    y = (x * g) @ np.array([0.2126, 0.7152, 0.0722])
    med = np.median(y); e = float(np.clip((0.47 / max(med, 1e-3)) ** 0.6, 0.94, 1.15))
    return g / g.mean(), e

def look(rgb, g, e, extra):
    x = np.clip(rgb * g * e, 0, 1.2)
    y = x @ np.array([0.2126, 0.7152, 0.0722])
    # filmic luminance curve: deeper toe, protected mids, soft clean highlights
    xs = [0, 0.04, 0.12, 0.25, 0.5, 0.75, 0.9, 1.2]; ys = [0, 0.018, 0.10, 0.235, 0.52, 0.785, 0.91, 0.985]
    yc = np.interp(y, xs, ys); x = x * (yc / np.maximum(y, 1e-5))[..., None]
    # saturation: global 0.93, parquet/orange band a touch calmer, keep skin
    mx, mn = x.max(-1), x.min(-1); h = np.zeros_like(mx)
    r, gg, b = x[..., 0], x[..., 1], x[..., 2]; d = mx - mn + 1e-6
    h = np.where(mx == r, ((gg - b) / d) % 6, np.where(mx == gg, (b - r) / d + 2, (r - gg) / d + 4)) * 60
    orange = np.exp(-((h - 34) / 10) ** 2) * np.clip((yc - 0.35) / 0.3, 0, 1)   # bright warm floor
    sat = 0.93 - 0.10 * orange
    l = x @ np.array([0.2126, 0.7152, 0.0722]); x = l[..., None] + (x - l[..., None]) * sat[..., None]
    # split tone: neutral-cool shadows, clean highlights
    sh = np.clip(1 - yc / 0.35, 0, 1)[..., None]; x = x + sh * np.array([-0.006, 0.0, 0.010])
    if extra == 'endbg': x = x * 0.55
    return np.clip(x, 0, 1)

def cube(path, g, e, extra, N=33):
    t = np.linspace(0, 1, N); B_, G_, R_ = np.meshgrid(t, t, t, indexing='ij')
    rgb = np.stack([R_, G_, B_], -1).reshape(-1, 3); o = look(rgb, g, e, extra)
    with open(path, 'w') as f:
        f.write(f'LUT_3D_SIZE {N}\n'); np.savetxt(f, o, fmt='%.6f')

for sid, f0, f1, src, sin, sp, mode in tl2.frames(V):
    if ONLY and sid not in ONLY: continue
    n = f1 - f0; S = tl2.SRC[src]; dur_src = n / 30 * (sp if sp > 0 else 0)
    if mode == 'ramp': dur_src = sum((b - a) * v for a, b, v in tl2.RAMP[sid])
    x = sample(S, sin, sin + max(dur_src, 0.1)); g, e = measure(x)
    lut = f'/tmp/ose8/lut/{V}_{sid}.cube'; cube(lut, g, e, mode)
    post = ',gblur=sigma=5' if mode == 'endbg' else ''
    if mode == 'freeze':
        vf = (f'trim=start={sin:.4f}:duration=0.05,setpts=PTS-STARTPTS,scale=1080:1920:in_range=full:out_range=full,format=rgb24,'
              f'lut3d={lut},tpad=stop_mode=clone:stop_duration={n/30+0.2:.3f},fps=30,trim=end_frame={n}')
    else:
        vf = (f'trim=start={sin:.4f}:duration={dur_src + 0.3:.4f},setpts=(PTS-STARTPTS)/{sp},fps=30,trim=end_frame={n},'
              f'scale=1080:1920:in_range=full:out_range=full,format=rgb24,lut3d={lut}{post}')
    vf += ',scale=out_range=tv:in_range=full,format=yuv420p'
    fopt = ['-vf', vf]
    if mode == 'ramp':   # speed ramp from real frames only (59.94 source, nearest frame, no interpolation)
        parts, t, k0 = [], sin, 0
        for i, (a, b, v) in enumerate(tl2.RAMP[sid]):
            k1 = round(b * 30); k = k1 - k0
            parts.append(f'[0:v]trim=start={t:.4f}:duration={(b - a) * v + 0.2:.4f},setpts=(PTS-STARTPTS)/{v},fps=30,trim=end_frame={k},setpts=PTS-STARTPTS[p{i}]')
            t += (b - a) * v; k0 = k1
        fc = ';'.join(parts) + ';' + ''.join(f'[p{i}]' for i in range(len(parts))) + f'concat=n={len(parts)}:v=1:a=0,' + \
             f'scale=1080:1920:in_range=full:out_range=full,format=rgb24,lut3d={lut},scale=out_range=tv:in_range=full,format=yuv420p[o]'
        fopt = ['-filter_complex', fc, '-map', '[o]']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S, '-an'] + fopt + [ '-r', '30', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium',
                    '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{OUT}/{sid}.mp4'], check=True)
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=nb_read_frames',
                              '-of', 'csv=p=0', f'{OUT}/{sid}.mp4'], capture_output=True, text=True).stdout.strip())
    print(sid, src, f'wb={np.round(g,3)} exp={e:.2f}', 'frames', got, '/', n, 'OK' if got == n else 'MISMATCH', flush=True)

if not ONLY:
    with open(f'{OUT}/list.txt', 'w') as f:
        for s in tl2.frames(V): f.write(f"file '{OUT}/{s[0]}.mp4'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'/tmp/ose8/pic/pic_{V}.mp4'], check=True)
    print('wrote', f'/tmp/ose8/pic/pic_{V}.mp4')
