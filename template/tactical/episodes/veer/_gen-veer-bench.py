#!/usr/bin/env python3
"""THE VEER ACTION - CONTROLLED GRAPHICS BENCHMARK (owner brief part II section 5). One 5.4 s scene of the HELP branch
(dribble, ball screen, X1's reaction to the screen, O5's change of direction, the pin-down, O2's cut and the catch), same
play, same camera, same characters; only the rendering stack changes:
  A = CURRENT E2A ENGINE: env 'game' (Hammer / Triangle EP03-04 arena look), v33 athletes, default material profile.
  B = E2A GRAPHICS ENGINE 2.0 candidate: episode.look2 (src/t3d/look2.tsx): neutral overhead sports key + rim separation,
      maple with clearcoat reflection, academy cloth/skin profile on the athletes, contact ambient occlusion, supersampling.
  python3 tactical/episodes/veer/_gen-veer-bench.py --which A|B --out /tmp/veer/benchA.json
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from veer_lib import fixed, key, episode, ALL, M  # noqa: E402

LOOK2 = {'lights': 'sport2', 'floor': 'maple2', 'athletes': 'premium', 'ao': True, 'ss': 2}


def build(which):
    rm = [[0, 0.3], [5.4, M['A']['pass_c'] + 0.1]]
    sf = (0.07, 0.07, 0.1, 0.1)
    c0 = fixed('A', ['O1', 'O5', 'X1', 'X5'], [0.3, 1.0, 1.6], yaw=48, pitch=64, fov=36, dmin=5, safe=sf)
    c1 = fixed('A', ['O1', 'O5', 'X1', 'X5', 'X2'], [2.0, 2.6, 3.0], yaw=52, pitch=60, fov=36, dmin=5, safe=sf)
    c2 = fixed('A', ['O1', 'O5', 'O2', 'X2'], [4.2, 5.0, 5.7], yaw=56, pitch=58, fov=36, dmin=5, safe=sf)
    cam = [key(0, c0), key(1.3, c0, 'inOut'), key(2.6, c1, 'inOut'), key(4.0, c2, 'inOut'), key(5.4, c2)]
    shots = [{'id': 'bench', 'name': 'benchmark', 'at': 0.0, 'play': 'A', 'remap': rm, 'camera': cam, 'ov3': [], 'screen': [], 'sfx': []}]
    return {'episode': episode(shots, 5.4, f'veer-bench-{which}', f'Veer benchmark {which}', env='game', look=LOOK2 if which == 'B' else None)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--which', choices=['A', 'B'], required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    json.dump(build(a.which), open(a.out, 'w'))
    print(a.out)
