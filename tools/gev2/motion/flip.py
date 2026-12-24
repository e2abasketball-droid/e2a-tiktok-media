#!/usr/bin/env python3
"""THE SAME PLAY TO THE OTHER SIDE: a play and its drawn bodies seen in a mirror that stands along the middle of the court (x becomes -x). Every distance, angle, time, contact and step stays what it was;
right hands and feet become left ones, so a lay-up from the right is a left-hand lay-up from the left. Names, numbers, faces, shirts and the hall are drawn afterwards and are not mirrored.
One set of bodies gives two films that no frame has in common (a trial version of a reel, the "other side" chapter of a lesson) without baking or judging the basketball again.

    python3 tools/gev2/motion/flip.py gev2-z212-cut gev2-z212-three --anim $GEV2_ANIM --plays template/tactical/plays/v3 --out /tmp/anim_flip
    -> <out>/<id>-flip.anim.json (bodies, ball, cloth), <out>/plays/<id>-flip.json and .intel.json (the play and its events)

Exact because the skeletons are symmetrical (tools/tests/test_gev2_flip.py checks it): the mirror of a world rotation (x, y, z, w) is (x, -y, -z, w) on the bone of the other side. The cloth is computed again.
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.abspath(os.path.join(HERE, '..'))]
from anim import ROOT, Anim  # noqa: E402

PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
Q = np.array([1.0, -1.0, -1.0, 1.0])
X = np.array([-1.0, 1.0, 1.0])
OTHER = {'L': 'R', 'R': 'L', 'left': 'right', 'right': 'left'}
#: keys of a play whose value is a place on the floor (or a list of places)
PLACES = {'spot', 'at', 'to', 'from', 'p', 'v', 'near', 'want', 'toward', 'exit', 'exit_to', 'path', 'via', 'face', 'target'}


def side(name):
    """'knee.L' -> 'knee.R', 'slide:R' -> 'slide:L', 'top left' -> 'top right', 'LR' stays"""
    if name in ('LR', 'RL'):
        return name
    for cut in ('.', ':', ' '):
        head, sep, tail = name.rpartition(cut)
        if tail in OTHER:
            return head + sep + OTHER[tail]
    return name


def place(v):
    """[x, y, ...] -> [-x, y, ...], also inside a list of places"""
    if isinstance(v, list) and v and isinstance(v[0], list):
        return [place(p) for p in v]
    if isinstance(v, list) and len(v) >= 2 and all(isinstance(c, (int, float)) for c in v[:2]):
        return [-v[0] if v[0] else 0.0, *v[1:]]
    return v


def deep(o, key=''):
    """the fields of a play that have a side"""
    if key == 'hand' and isinstance(o, (int, float)) and not isinstance(o, bool):
        return -o
    if isinstance(o, dict):
        return {k: deep(v, k) for k, v in o.items()}
    if key in PLACES and isinstance(o, list):
        return place(o)
    if isinstance(o, list):
        return [deep(v, key) for v in o]
    return side(o) if isinstance(o, str) and (key in ('hand', 'foot', 'side') or o in OTHER) else o


def flip_play(play):
    p = {k: (v if k in ('tracks', 'zone', 'coords', 'players', 'marks') else deep(v, k)) for k, v in play.items()}
    p['id'] = f"{play['id']}-flip"
    p['tracks'] = {i: [[t, -x if x else 0.0, *r] for t, x, *r in T] for i, T in play['tracks'].items()}
    if 'zone' in play:
        p['zone'] = {**play['zone'], 'areas': {i: side(a) if a != 'middle' else a for i, a in play['zone'].get('areas', {}).items()}}
    p['notes'] = [*play.get('notes', []), f"Mirror of {play['id']} (tools/gev2/motion/flip.py): x becomes -x, right hands become left hands."]
    return p


def flip(A):
    """the same Anim in the mirror (without cloth: run cloth.py on the file that is written)"""
    B = A.bones
    swap = [B.index(side(b)) for b in B]
    for p in A.players.values():
        p.q = p.q[:, swap] * Q
        p.hips = p.hips * X
        p.feet = p.feet[:, ::-1] * np.array([-1.0, 1.0, 1.0, 1.0])
        p.cloth = np.zeros_like(p.cloth)
        if p.morph_names:
            p.morph = p.morph[[p.morph_names.index(side(m)) for m in p.morph_names]]
        if p.hands:
            p.hands = {h: p.hands[side(h)] for h in p.hands}
        if p.tags:
            p.tags = [[f, side(t)] for f, t in p.tags]
    b = A.ball
    b.pos = b.pos * X
    if b.spin is not None:
        b.spin = b.spin * Q
    e = A.extra.get('ball') or {}
    if 'touch' in e:
        e['touch'] = [[f, OTHER.get(h, h)] for f, h in e['touch']]             # which hand is on the ball: 'L', 'R', 'LR' or ''
    for q in ('events', 'net'):
        if q in e:
            e[q] = deep(e[q])
    A.play = f'{A.play}-flip'
    return A


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('plays', nargs='+', help='ids')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--plays', dest='folder', help='folder whose plays win over the ones of the repository')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(f'{a.out}/plays', exist_ok=True)
    for pid in a.plays:
        src = next(f for f in ([f'{a.folder}/{pid}.json'] if a.folder else []) + [f'{PLAYS}/{pid}.json'] if os.path.exists(f))
        with open(src) as f:
            play = flip_play(json.load(f))
        o, q = f"{a.out}/{play['id']}.anim.json", f"{a.out}/plays/{play['id']}.json"
        with open(q, 'w') as f:
            json.dump(play, f, separators=(',', ':'))
        flip(Anim.load(f'{a.anim}/{pid}.anim.json')).save(o)
        for cmd in (['tools/gev2/motion/cloth.py', o, o], ['tools/gev2/tactics/intel.py', q, '--out', f'{a.out}/plays', '-q']):
            subprocess.run([sys.executable, *cmd], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
        print(o)


if __name__ == '__main__':
    main()
