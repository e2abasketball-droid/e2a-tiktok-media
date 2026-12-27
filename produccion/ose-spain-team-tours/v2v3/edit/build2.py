"""Render every V002 shot as a graded 1080x1920 30 fps intermediate (with founder face lift) and join them."""
import os, subprocess, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl2, srcs
G = '/tmp/ose2/grade'
OUT = os.environ.get('PICOUT', '/tmp/ose2/pic'); os.makedirs(OUT, exist_ok=True)
INTRO = os.environ.get('INTRO', 'A')
ONLY = set(os.environ.get('ONLY', '').split(',')) - {''}
params = json.load(open(f'{G}/params.json'))

def shot_cmd(sid, a, b, src, si, sp, z, c, out):
    n = b - a
    if src in tl2.VOICE:
        si = (a - tl2.VOICE[src]) / tl2.FPS                  # lip sync: picture follows the voice placement exactly
        assert si >= -1e-6, (sid, si)
    span = n / tl2.FPS * sp
    pre = (f'setpts=PTS/{sp},' if sp != 1.0 else '') + f'fps={tl2.FPS},scale=1080:1920:flags=lanczos'
    face = (params.get(src) or {}).get('face')
    if z != 1.0:
        cx, cy = c if c else ((face['cx'], face['cy'] - face['h'] * 0.25) if face else (540, 960))
        W, H = round(1080 * z / 2) * 2, round(1920 * z / 2) * 2
        x = int(min(max(cx * z - 540, 0), W - 1080)); y = int(min(max(cy * z - 960, 0), H - 1920))
        post = f',scale={W}:{H}:flags=lanczos,crop=1080:1920:{x}:{y}'
    else:
        post = ''
    lift = f'{G}/{src}_lift.cube'
    ins = ['-ss', f'{max(si - 0.001, 0):.4f}', '-t', f'{span + 0.3:.3f}', '-i', srcs.path(src)]
    if os.path.exists(lift):
        ins += ['-loop', '1', '-framerate', str(tl2.FPS), '-i', f'{G}/{src}_face.png']
        fc = (f'[0:v]{pre},split=2[p][q];[p]lut3d={G}/{src}.cube,format=gbrp[x];[q]lut3d={lift},format=gbrp[y];'
              f'[1:v]format=gray,format=gbrp[m];[x][y][m]maskedmerge{post},format=yuv420p[v]')
    else:
        fc = f'[0:v]{pre},lut3d={G}/{src}.cube{post},format=yuv420p[v]'
    return ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n), '-an',
            '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-r', str(tl2.FPS), out]

if __name__ == '__main__':
    parts = []
    for sid, a, b, src, si, sp, z, c in tl2.shots(INTRO):
        out = f'{OUT}/{INTRO}_{sid}.mp4' if sid.startswith('s0') else f'{OUT}/{sid}.mp4'
        parts.append(out)
        if ONLY and sid not in ONLY and os.path.exists(out): continue
        subprocess.run(shot_cmd(sid, a, b, src, si, sp, z, c, out), check=True)
        got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                                  '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip())
        print(sid, src, a, b, 'frames', b - a, 'got', got, 'OK' if got == b - a else 'MISMATCH', flush=True)
    with open(f'{OUT}/list_{INTRO}.txt', 'w') as f:
        for p in parts: f.write(f"file '{p}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list_{INTRO}.txt', '-c', 'copy',
                    '-bsf:v', 'h264_metadata=video_full_range_flag=0:colour_primaries=6:transfer_characteristics=6:matrix_coefficients=6',
                    f'{OUT}/pic_{INTRO}.mp4'], check=True)
    print('done', f'{OUT}/pic_{INTRO}.mp4')
