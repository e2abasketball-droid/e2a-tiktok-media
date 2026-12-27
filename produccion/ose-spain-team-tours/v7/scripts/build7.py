"""V007 (same as V006): render every shot as a graded 1080x1920 30 fps intermediate (founder face lift, lip sync from the
narration EDL, real 0.5x slow motion from 59.94p sources) and join them into pic_common.mp4."""
import os, subprocess, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '/tmp/ose2/edit')
import tl7 as tl4, srcs
G = '/tmp/ose2/grade'; FPS = tl4.FPS
OUT = os.environ.get('PICOUT', '/tmp/ose7/pic'); os.makedirs(OUT, exist_ok=True)
ONLY = set(os.environ.get('ONLY', '').split(',')) - {''}
params = json.load(open(f'{G}/params.json'))

def shot_cmd(sid, a, b, src, si, sp, z, c, out):
    n = b - a; span = n / FPS * sp
    pre = (f'setpts=(PTS-STARTPTS)/{sp},' if sp != 1.0 else '') + f'fps={FPS},scale=1080:1920:flags=lanczos'  # V007: STARTPTS avoids a duplicated first frame on 0.5x shots
    face = (params.get(src) or {}).get('face')
    post = ''
    if z != 1.0:
        cx, cy = c if c else ((face['cx'], face['cy'] - face['h'] * 0.25) if face else (540, 960))
        W, H = round(1080 * z / 2) * 2, round(1920 * z / 2) * 2
        x = int(min(max(cx * z - 540, 0), W - 1080)); y = int(min(max(cy * z - 960, 0), H - 1920))
        post = f',scale={W}:{H}:flags=lanczos,crop=1080:1920:{x}:{y}'
    lift = f'{G}/{src}_lift.cube'
    ins = ['-ss', f'{max(si - 0.001, 0):.4f}', '-t', f'{span + 0.3:.3f}', '-i', srcs.path(src)]
    if os.path.exists(lift):
        ins += ['-loop', '1', '-framerate', str(FPS), '-i', f'{G}/{src}_face.png']
        fc = (f'[0:v]{pre},split=2[p][q];[p]lut3d={G}/{src}.cube,format=gbrp[x];[q]lut3d={lift},format=gbrp[y];'
              f'[1:v]format=gray,format=gbrp[m];[x][y][m]maskedmerge{post},format=yuv420p[v]')
    else:
        fc = f'[0:v]{pre},lut3d={G}/{src}.cube{post},format=yuv420p[v]'
    return ['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n), '-an',
            '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-r', str(FPS), out]

def nframes(p):
    return int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                               '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip())

if __name__ == '__main__':
    errs = tl4.check(); assert not errs, errs
    parts = []
    for sid, a, b, src, si, sp, z, c, note in tl4.shots():
        out = f'{OUT}/{sid}.mp4'; fx = f'{OUT}/fx_{sid}.mp4'
        parts.append(fx if os.path.exists(fx) else out)
        if ONLY and sid not in ONLY and os.path.exists(out): continue
        if not ONLY and os.path.exists(out) and os.environ.get('FORCE') != '1': continue
        subprocess.run(shot_cmd(sid, a, b, src, si, sp, z, c, out), check=True)
        got = nframes(out)
        print(sid, src, a, b, 'frames', b - a, 'got', got, 'OK' if got == b - a else 'MISMATCH', flush=True)
    with open(f'{OUT}/list.txt', 'w') as f:
        for p in parts: f.write(f"file '{p}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy',
                    '-bsf:v', 'h264_metadata=video_full_range_flag=0:colour_primaries=6:transfer_characteristics=6:matrix_coefficients=6',
                    f'{OUT}/pic_common.mp4'], check=True)
    print('done', nframes(f'{OUT}/pic_common.mp4'), 'frames; fx used:', [os.path.basename(p) for p in parts if 'fx_' in p])
