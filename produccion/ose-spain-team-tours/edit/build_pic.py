"""Render every shot of the timeline as a graded 1080x1920 30 fps intermediate and join them into pic.mp4."""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T
OUT = os.environ.get('PICOUT', '/tmp/ose/pic'); os.makedirs(OUT, exist_ok=True)
LOOK = os.environ.get('LOOK', 'natural')
fr = lambda t: int(t * T.FPS + 0.5)
vstart = {k: fr(t) / T.FPS for k, t in T.VOICE}
parts = []
for sid, gi, go, src, si, sp in T.SHOTS:
    f0, f1 = fr(gi), fr(go); n = f1 - f0
    out = f'{OUT}/{sid}.mp4'; parts.append(out)
    if src == 'END':
        # end-card plate: last frame of the Marcos take, held (graded); Remotion decides the treatment
        last = T.SRC['A08']
        cmd = ['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', last, '-vf',
               f'lut3d=/tmp/ose/grade/A08_{LOOK}.cube,fps={T.FPS},tpad=stop_mode=clone:stop_duration=5,format=yuv420p',
               '-frames:v', str(n), '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', out]
    else:
        if src.startswith('A'):
            si = f0 / T.FPS - vstart[src]            # lip sync: source time follows the voice placement exactly
            assert si >= -1e-6, (sid, si)
        span = n / T.FPS * sp
        vf = f'setpts=PTS/{sp},' if sp != 1.0 else ''
        vf += f'fps={T.FPS},scale=1080:1920:flags=lanczos,lut3d=/tmp/ose/grade/{src}_{LOOK}.cube,format=yuv420p'
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(si - 0.001, 0):.4f}',   # 1 ms below the wanted frame: a rounded-up -ss skipped one frame (lip sync)
               '-t', f'{span + 0.2:.3f}', '-i', T.SRC[src], '-vf', vf,
               '-frames:v', str(n), '-an', '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-r', str(T.FPS), out]
    subprocess.run(cmd, check=True)
    got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                              '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip())
    print(sid, src, f'{gi:.3f}-{go:.3f}', 'frames', n, 'got', got, 'OK' if got == n else 'MISMATCH', flush=True)
with open(f'{OUT}/list.txt', 'w') as f:
    for p in parts: f.write(f"file '{p}'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy',
                # swscale wrote BT.601 limited-range YUV: tag it so Chrome (Remotion) does not decode it as BT.709
                '-bsf:v', 'h264_metadata=video_full_range_flag=0:colour_primaries=6:transfer_characteristics=6:matrix_coefficients=6',
                f'{OUT}/pic_{LOOK}.mp4'], check=True)
print('total frames', fr(T.DUR))
