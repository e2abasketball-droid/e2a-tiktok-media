#!/usr/bin/env python3
"""E2A FILM BREAKDOWN - SPAIN PICK & ROLL: spec of the REAL-FOOTAGE plates of Version A (hybrid, INTERNAL REVIEW ONLY: the
footage is an NBA broadcast recorded by the owner, rights not cleared). Rendered by tools/film_breakdown/fbk_real.py.
Only what was read on the frames is drawn: the back-screener (#10), the screen on #21, #11 staying home, #42's real roll path,
the REAL pass line (#13 at the release ~2.95 s -> #42 at the catch ~3.25 s), the space where #42 catches. No invented pass lines.
  python3 tactical/episodes/spainhybrid/_gen-spainhybrid-real.py --clip /tmp/sp/src/real.mp4 --plates /tmp/sp/plates.mp4 \
      --meta /tmp/sp/plates-meta.json --out /tmp/sp/real-spec.json --dir /tmp/sp/real
  python3 ../tools/film_breakdown/fbk_real.py /tmp/sp/real-spec.json
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import spainhybrid_edit as SE  # noqa: E402

KEYS = ['O13', 'O42', 'O10', 'X21']
r3 = lambda x: round(x, 3)


def build(clip, plates, meta, d, bc):
    to3d = [m for m in meta['map'] if m['id'] == 'to3d_a'][0]
    h0, h1 = SE.T['hook']
    f0, f1 = SE.T['freeze']
    v0, v1 = SE.T['reveal']
    p0, p1 = SE.T['real']
    W, X0 = 1200, bc['x0']
    segs = [
        {'id': 'hook', 'dur': r3(h1 - h0), 'src0': 0.0, 'out': f'{d}/hook.mp4', 'ov': []},
        {'id': 'freeze', 'dur': r3(f1 - f0), 'freeze': SE.FREEZE_SRC, 'out': f'{d}/freeze.mp4',
         # punch-in toward the third player (narrower crop, never a warp), back to the match framing in the reveal
         'wkeys': [[0, W], [0.5, W], [1.3, 1000], [9, 1000]], 'cx_to': {'p': 'O10', 'k': [[0.5, 0], [1.3, 1], [9, 1]]},
         'ov': [{'type': 'spot', 'p': 'O10', 'from': 0.25, 'to': 9, 'fade': 0.35},
                {'type': 'ring', 'p': 'O10', 'color': 'gold', 'from': 0.35, 'to': 9, 'r': 0.6},
                {'type': 'tag', 'p': 'O10', 'text': '#10', 'tone': 'gold', 'from': 0.6, 'to': 9, 'size': 34}]},
        {'id': 'reveal', 'dur': r3(v1 - v0 + 0.3), 'freeze': SE.FREEZE_SRC, 'out': f'{d}/reveal.mp4',
         'wkeys': [[0, 1000], [0.55, W]], 'cx_from': {'p': 'O10'}, 'cx_to': {'px': X0 + W / 2, 'k': [[0, 0], [0.55, 1]]},
         'dissolve': {'video': plates, 'from': to3d['plate'], 'at': r3(v1 - v0), 'dur': 0.3},
         'ov': [{'type': 'ring', 'p': 'O10', 'color': 'gold', 'from': 0, 'to': 0.5, 'fade': 0.3, 'r': 0.6},
                {'type': 'spot', 'p': 'O10', 'from': 0, 'to': 0.4, 'fade': 0.35},
                {'type': 'court', 'from': 0.05, 'to': 9, 'draw': 0.8, 'fade': 0.2, 'color': 'gold'}]},
        {'id': 'pay', 'dur': r3(p1 - p0), 'map': [[a, b] for a, b in SE.PAY], 'out': f'{d}/pay.mp4',
         'reframe': {'keys': ['O13', 'O42', 'O10', 'X11', 'X21'], 'smooth': 10},
         'ov': [{'type': 'screen', 'p': 'O10', 'target': 'X21', 'from': 0.0, 'to': 0.95, 'color': 'white'},
                {'type': 'ring', 'p': 'X21', 'color': 'red', 'from': 0.1, 'to': 2.75},
                {'type': 'ring', 'p': 'X11', 'color': 'red', 'from': 0.85, 'to': 2.95},
                {'type': 'tag', 'p': 'X11', 'text': 'STAYS HOME', 'tone': 'red', 'from': 1.0, 'to': 2.75, 'size': 30},
                {'type': 'ring', 'p': 'O10', 'color': 'white', 'from': 0.85, 'to': 2.95},
                {'type': 'path', 'p': 'O42', 't0': 1.85, 't1': 3.2, 'color': 'gold', 'from': 1.25, 'to': 3.5, 'draw': 0.7, 'w': 0.14},
                {'type': 'zone', 'at': [1.2, 3.0], 'color': 'gold', 'r': 1.05, 'from': 1.5, 'to': 3.2},
                {'type': 'pass', 'a': 'O13', 'ta': 2.95, 'b': 'O42', 'tb': 3.25, 'color': 'gold', 'from': 2.95, 'to': 3.7, 'draw': 0.3},
                {'type': 'ring', 'p': 'O42', 'color': 'gold', 'from': 2.9, 'to': 3.75}]},
    ]
    return {'clip': clip, 'fps': 30, 'srcW': 1768, 'tracks': os.path.join(HERE, 'real', 'tracks_court.json'),
            'homography': os.path.join(HERE, 'real', 'homography.json'), 'body_k': 1.55,
            'reframe': {'keys': KEYS, 'W': W, 'ycen': bc['Y0'] + 962 * 1080 / W / 2, 'smooth': 8}, 'segments': segs}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--clip', required=True)
    ap.add_argument('--plates', required=True)
    ap.add_argument('--meta', required=True)
    ap.add_argument('--bc', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--dir', required=True)
    a = ap.parse_args()
    sp = build(a.clip, a.plates, json.load(open(a.meta)), a.dir, json.load(open(a.bc)))
    json.dump(sp, open(a.out, 'w'), indent=1)
    print(a.out, [(s['id'], s['dur']) for s in sp['segments']])
