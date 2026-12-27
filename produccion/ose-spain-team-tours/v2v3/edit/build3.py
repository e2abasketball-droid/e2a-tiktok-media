import os, subprocess, sys, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl3, srcs, build2
G = '/tmp/ose2/grade'; OUT = '/tmp/ose2/pic3'; os.makedirs(OUT, exist_ok=True)
ONLY = set(os.environ.get('ONLY', '').split(',')) - {''}

def ramp_shot(sid, a, b, src, si, out):
    n = b - a; knots = tl3.RAMP[sid]
    kt, ks = zip(*knots); tt = (np.arange(n) + 0.5) / tl3.FPS
    sp = np.interp(tt, kt, ks); s_rel = np.concatenate([[0], np.cumsum(sp[:-1] / tl3.FPS)])
    span = s_rel[-1] + 0.2
    fr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', srcs.path(src)],
                        capture_output=True, text=True).stdout.strip().split('\n')[0].strip(',').split('/')
    fps_src = float(fr[0]) / float(fr[1])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{max(si - 0.001, 0):.4f}', '-t', f'{span:.3f}', '-i', srcs.path(src),
                          '-vf', f'scale=1080:1920:flags=lanczos,lut3d={G}/{src}.cube', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    F = np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3)
    idx = np.minimum(np.round(s_rel * fps_src).astype(int), len(F) - 1)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1080x1920', '-r', str(tl3.FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '12', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for i in idx: p.stdin.write(F[i].tobytes())
    p.stdin.close(); p.wait()
    return dict(src_frames=idx.tolist(), src_span_s=round(float(s_rel[-1]), 3), fps_src=fps_src)

if __name__ == '__main__':
    parts, log = [], {}
    for sid, a, b, src, si, sp, z, c in tl3.shots():
        out = f'{OUT}/{sid}.mp4'
        fx = f'{OUT}/fx_{sid}.mp4'
        parts.append(fx if os.path.exists(fx) and os.environ.get('NOFX') != '1' else out)
        if ONLY and sid not in ONLY and os.path.exists(out): continue
        if not ONLY and os.path.exists(out) and os.environ.get('FORCE') != '1': continue
        if sp == 'ramp': log[sid] = ramp_shot(sid, a, b, src, si, out)
        else: subprocess.run(build2.shot_cmd(sid, a, b, src, si, sp, z, c, out), check=True)
        got = int(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames',
                                  '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.strip())
        print(sid, src, a, b, 'frames', b - a, 'got', got, 'OK' if got == b - a else 'MISMATCH', flush=True)
    if log: json.dump(log, open(f'{OUT}/ramps.json', 'w'), indent=0)
    with open(f'{OUT}/list.txt', 'w') as f:
        for p in parts: f.write(f"file '{p}'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy',
                    '-bsf:v', 'h264_metadata=video_full_range_flag=0:colour_primaries=6:transfer_characteristics=6:matrix_coefficients=6',
                    f'{OUT}/pic_V3.mp4'], check=True)
    print('done', [os.path.basename(p) for p in parts if 'fx_' in p])
