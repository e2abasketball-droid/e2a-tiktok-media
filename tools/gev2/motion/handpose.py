#!/usr/bin/env python3
"""Hands channel (CONTRACTS.md 1b): weights grip / open / flick / fist per hand, 0..1, from the possession states, the play and the movement.

    python3 tools/gev2/motion/handpose.py --play P.json --anim x.anim.json [--out y.anim.json]      (default: writes into the same file)

grip   fingers round the ball: hold, gather and catch 1.0; dribbling hand 0.75 on the ball, 0.5 while it waits for it
open   flat hand: contest 1, defence 0.8, hands ready for a pass, guard arm and guide hand 0.6, both hands after a pass
flick  shooting hand after the release, half a second
fist   screener 0.8, sprint up to 0.7, hands on the ring after a two-hand dunk 0.75
Weights of one hand add up to 1 at most and change over about 0.1 s. A hand without a job is never still: open 0.55 to 0.8, grip 0 to 0.2, slowly.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import Anim  # noqa: E402
from life import drift  # noqa: E402
from mx import gauss, smooth01  # noqa: E402
from plan import FPS, bump, contacts, plan_paths  # noqa: E402
from track import sample_track  # noqa: E402

KINDS = ('grip', 'open', 'flick', 'fist')
SMOOTH = 2.6          # frames (sigma): 10 to 90 % of a change in 0.11 s


def expand(r, n):
    out = np.empty(n, object)
    for k, (i, v) in enumerate(r):
        out[i:r[k + 1][0] if k + 1 < len(r) else n] = v
    return out


def hand_weights(A, play):
    """{player: {'grip.L': (n,), ...}}"""
    n = A.n
    owner = expand(A.ball.holder_rle, n)
    state = expand(A.ball.state_rle, n) if A.ball.state_rle else np.array(['controlled'] * n, object)
    touch = expand(((A.extra or {}).get('ball') or {}).get('touch') or [[0, 'LR']], n)
    T = np.minimum(np.arange(n) / FPS, play['duration'])
    tr = {p['id']: sample_track(play['tracks'][p['id']], T) for p in play['players']}
    _, react, _, sets = plan_paths(play, tr, n)
    acts = play.get('actions') or {}
    out = {}
    for pid, p in A.players.items():
        v = np.linalg.norm(np.gradient(gauss(p.hips[:, :2], 6), axis=0), axis=1) * FPS
        J = A.joints(pid)
        W = {s: {k: np.zeros(n) for k in KINDS} for s in 'LR'}

        def put(s, w, **kv):
            """a new intention replaces the older ones by its weight"""
            for k in KINDS:
                W[s][k] = W[s][k] * (1 - w) + kv.get(k, 0.0) * w
        run = smooth01((v - 3.6) / 1.6)
        for s in 'LR':
            put(s, np.ones(n), **({'open': 0.8} if p.team == 'X' else {}))
            put(s, run, fist=0.7)
            for a in acts.get(pid, []):
                if a['type'] == 'catchReady':
                    put(s, bump(n, a['from'] * FPS, a['to'] * FPS, 12, 6), open=0.65, grip=0.2)
            for a, b in sets.get(pid, []):
                put(s, bump(n, a, b - 6, 10, 10), fist=0.8)
        for e in play['ball']:
            k = e['type']
            if k == 'pass' and e['to'] == pid:                      # hands ready before the ball arrives
                f1 = e['t1'] * FPS
                for s in 'LR':
                    put(s, bump(n, f1 - 22, f1 - 3, 10, 6), open=0.7, grip=0.25)
        # ---- on the ball
        mine = owner == pid
        drib = np.array([str(x).startswith('dribble') for x in state]) & mine
        for s, o in (('L', 'R'), ('R', 'L')):
            on = mine & np.array([s in (t or '') for t in touch])
            hand = np.zeros(n)                                      # which hand dribbles: the last one that touched the ball
            last = 0
            for f in range(n):
                if drib[f] and on[f]:
                    last = 1 if not (o in (touch[f] or '')) else last
                elif drib[f] and mine[f] and (touch[f] or '') == o:
                    last = 0
                elif not drib[f]:
                    last = 0
                hand[f] = last
            w = gauss(hand[:, None], 1.5)[:, 0]
            put(s, np.clip(w, 0, 1), grip=0.5, open=0.25)
            put(s, np.clip(gauss((drib & ~(hand > 0)).astype(float)[:, None], 3)[:, 0], 0, 1), open=0.6)
            put(s, (on & drib).astype(float), grip=0.75, open=0.1)
            put(s, (on & ~drib).astype(float), grip=1.0)
        # ---- after the ball has gone, and against a shot
        for e in play['ball']:
            f0 = int(round(e.get('t0', 0) * FPS))
            if e['type'] == 'pass' and e['from'] == pid:
                for s in 'LR':
                    put(s, bump(n, f0 + 1, f0 + 22, 2, 14), open=1.0)
            elif e.get('dunk') and e.get('hands') == 2 and e['player'] == pid:      # two-hand dunk: off the ball onto the ring, then open for the landing
                h = next((x for x in (((A.extra or {}).get('ball') or {}).get('events') or []) if x['k'] == 'hang'), None)
                if h:
                    for s in 'LR':
                        put(s, bump(n, h['t'] * FPS, h['t1'] * FPS - 2, 3, 7), fist=0.75)
                        put(s, bump(n, h['t1'] * FPS + 8, h['t1'] * FPS + 40, 6, 20), open=0.5)
            elif e['type'] in ('shot', 'layup') and e['player'] == pid and f0 < n - 4:
                i = min(n - 1, f0 + 12)
                right = J['wrR'][i, 2] >= J['wrL'][i, 2]
                for s in 'LR':
                    if (s == 'R') == bool(right):
                        put(s, bump(n, f0 + 1, f0 + 32, 2, 16), **({'flick': 1.0} if e['type'] == 'shot' else {'flick': 0.45, 'open': 0.45}))
                    else:
                        put(s, bump(n, f0 + 1, f0 + 26, 2, 16), open=0.6)
        for r in react.get(pid, []):
            k = 1.0 if r['kind'] != 'active' else 0.95
            for s in 'LR':
                put(s, bump(n, r['f0'] - 16, r['f0'] + 24, 12, 20), open=k)
        W = {f'{k}.{s}': np.clip(gauss(W[s][k][:, None], SMOOTH)[:, 0], 0, 1) for s in 'LR' for k in KINDS}
        for s in 'LR':
            t = np.maximum(sum(W[f'{k}.{s}'] for k in KINDS), 1.0)
            for k in KINDS:
                W[f'{k}.{s}'] = W[f'{k}.{s}'] / t
        # no hand keeps one shape: a waiting one closes and opens a little, slowly, each in its own time (a contest and the ball are left alone)
        r = np.random.default_rng(5200 + sorted(A.players).index(pid))
        for s in 'LR':
            u, z = (0.5 + 0.5 * np.clip(drift(r, n, f), -1, 1) for f in (0.40, 0.33))
            o = W[f'open.{s}']
            job = smooth01((o - 0.80) / 0.10)
            job = np.max([job] + [np.concatenate([np.full(d, job[0]), job[:-d]]) for d in range(1, 13)] + [np.concatenate([job[d:], np.full(d, job[-1])]) for d in range(1, 13)], 0)
            W[f'open.{s}'] = o * (1 - 0.32 * u * (1 - np.clip(gauss(job[:, None], 6)[:, 0], 0, 1)))
            W[f'grip.{s}'] = W[f'grip.{s}'] + 0.20 * z * np.clip(1 - sum(W[f'{k}.{s}'] for k in KINDS), 0, 1)
        out[pid] = W
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--play', required=True)
    ap.add_argument('--anim', required=True)
    ap.add_argument('--out')
    a = ap.parse_args()
    A = Anim.load(a.anim)
    with open(a.play) as f:
        play = json.load(f)
    for pid, w in hand_weights(A, play).items():
        A.players[pid].hands = w
    A.save(a.out or a.anim)
    print('hands', A.play, '%d players' % len(A.players), '->', a.out or a.anim)


if __name__ == '__main__':
    main()
