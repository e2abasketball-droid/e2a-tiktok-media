#!/usr/bin/env python3
"""New plates of EP10 -> plates_new.mp4 and props for the ORIGINAL composition (titles, subtitles, photos, times unchanged).
  python assemble_ep10.py --plates plates.json --props props.json --frames frames_ep10 --out comp_ep10
frames_ep10/<shot>/element-*.jpeg = scripts/gev2-clip.mjs of every shot. Fails if a frame is missing."""
import argparse, glob, json, os, shutil, subprocess
ap = argparse.ArgumentParser()
for a in ('plates', 'props', 'frames', 'out'): ap.add_argument('--' + a, required=True)
A = ap.parse_args(); S = json.load(open(A.plates))['episode']['shots']; seq = A.out + '/seq'
shutil.rmtree(seq, ignore_errors=True); os.makedirs(seq)
N = 1374; st = [round(s['at'] * 30) for s in S] + [N]
for s, a, b in zip(S, st, st[1:]):
    fs = sorted(glob.glob(f"{A.frames}/{s['id']}/element-*.jpeg")); assert len(fs) >= b - a - 1, (s['id'], len(fs), b - a)
    for i in range(a, b): shutil.copy(fs[min(i - a, len(fs) - 1)], f'{seq}/{i:05d}.jpg')
    print(s['id'], a, b - a, 'frames,', len(fs), 'drawn')
vf = 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', seq + '/%05d.jpg', '-vf', vf, '-c:v', 'libx264', '-crf', '10', '-g', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709',
                '-color_trc', 'bt709', '-color_range', 'tv', A.out + '/plates_new.mp4'], check=True)
D = json.load(open(A.props)); n = 0
for s in D['segs']:
    if s['type'] == 'plate': s['src'] = 'mindset10/plates_new.mp4'; n += 1
json.dump(D, open(A.out + '/props_new.json', 'w')); print(n, 'plate segments repointed; the rest is untouched')
