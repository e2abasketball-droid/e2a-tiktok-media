#!/usr/bin/env python3
"""E2A Graphics Engine V2: plain numbers of the old and the new engine for BENCHMARK_RESULTS.md. No render, no lock.

  python3 tools/gev2/bench.py models                     triangles, picture maps, joints and size of the player models in use
  python3 tools/gev2/bench.py code                       lines somebody writes for one video: episode generators against the kit recipe
  python3 tools/gev2/bench.py video a.mp4 [--from s --to s]   shots, longest shot, crushed and clipped pixels, mean light, flicker of still frames
"""
import argparse
import json
import statistics as st
import struct
import subprocess
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[2]


def glb(p):
    b = p.read_bytes()
    J = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]])
    A = J['accessors']
    tri = sum((A[q['indices']] if 'indices' in q else A[q['attributes']['POSITION']])['count'] // 3 for m in J['meshes'] for q in m['primitives'])
    return dict(tri=tri, maps=len(J.get('images', [])), joints=max([len(s['joints']) for s in J.get('skins', [])] or [0]), kb=p.stat().st_size // 1024)


def models():
    old = [R / f'template/public/players3d/e2a_player_{s}_v32_fbcv.glb' for s in ('off', 'def')]
    new = [p for p in sorted((R / 'template/public/gev2/athletes').glob('a4_*.glb')) if 'extras' not in p.name]
    for name, L in (('old engine (V3.3 look, one body per team)', old), ('new engine (five bodies, near and far version)', new)):
        print(name)
        for p in L:
            g = glb(p)
            print(f'  {p.name:28s} {g["tri"]:6d} triangles  {g["maps"]:2d} maps  {g["joints"]} joints  {g["kb"]} KB')


def code():
    n = sorted(len(p.read_text().splitlines()) for p in (R / 'template/tactical/episodes').glob('_gen-*.py'))
    print(f'old episode generators: {len(n)} files, median {st.median(n):.0f} lines, from {n[0]} to {n[-1]}')
    k = len((R / 'docs/graphics-engine-v2/kit/receta.json').read_text().splitlines())
    print(f'new kit recipe (9 s, no voice): {k} lines; new scenario of the play: {len((R / "docs/graphics-engine-v2/kit/escenario.json").read_text().splitlines())} lines')


def video(f, a, b):
    w, h = 108, 192
    cut = (['-ss', str(a)] if a else []) + (['-to', str(b)] if b else [])
    raw = subprocess.run(['ffmpeg', '-v', 'error', *cut, '-i', f, '-vf', f'scale={w}:{h}:flags=area,format=rgb24', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3).astype(np.float32) / 255
    lin = np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
    Y = lin @ np.array([.2126, .7152, .0722], np.float32)
    L = np.where(Y > .008856, 116 * np.cbrt(Y) - 16, 903.3 * Y)
    d = np.abs(np.diff(L, axis=0)).mean(axis=(1, 2))
    # a cut: the picture changes much more than in the frames around it
    c = [i + 1 for i in range(len(d)) if d[i] > 9 and d[i] > 3 * np.median(d[max(0, i - 8):i + 9])]
    e = [0, *c, len(v)]
    s = [(q - p) / 30 for p, q in zip(e, e[1:])]
    print(f'{Path(f).name}: {len(v) / 30:.1f} s, {len(s)} shots, median {st.median(s):.1f} s, longest {max(s):.1f} s | crushed (L<2) {100 * (L < 2).mean():.1f} %, clipped (L>98) {100 * (L > 98).mean():.2f} %, mean L {L.mean():.0f}')


p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('cmd', choices=['models', 'code', 'video'])
p.add_argument('files', nargs='*')
p.add_argument('--from', dest='a', type=float)
p.add_argument('--to', dest='b', type=float)
if __name__ == '__main__':
    o = p.parse_args()
    if o.cmd == 'video':
        for f in o.files:
            video(f, o.a, o.b)
    else:
        {'models': models, 'code': code}[o.cmd]()
