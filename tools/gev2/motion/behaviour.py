#!/usr/bin/env python3
"""Basketball judge of the bodies, for ANY e2a.anim/v1 file: contests, landing space, dribble stance, screens, overlaps. Measures, does not approve.

    python3 tools/gev2/motion/behaviour.py x.anim.json [y.anim.json ...] [--json out.json] [--play P.json]     (default: template/tactical/plays)

contest     every shot: defenders with the pelvis within 2 m of the shooter at the release. hand = highest wrist over its shoulder (m), gap = smallest
            distance between the two bodies (capsules, m) from 0.2 s before the release to 0.6 s after it, both = lands on both feet within 0.08 s
finish      every shooter: knee = higher knee against the hip at the release (m, layups), follow = higher wrist over its shoulder 0.45 s after the
            release (m), land = seconds from the release to the last foot down, hip and flex = lowest hips (share of standing) and deepest knee
            (degrees) in the half second after that
stance      the handler while he dribbles slower than 1.2 m/s: hip height as a share of standing, ankle distance, ball to pelvis (horizontal, m)
screen      authored screens: seconds from the authored start to the last foot down (negative = earlier), the same to the contact with the defender,
            ankle distance, hip height (share of standing) and largest foot movement (m) between the two. Contact = distance of the two SKINS (touch.py):
            trunk_gap = smallest one between the trunks (with shoulders) from 0.1 s before to 0.45 s after the contact, touch_s = seconds in which it
            is between -2 and +3 cm, body_gap and body_s = the same for the whole bodies (a man who goes under a screen meets it with hip and thigh)
overlap     frames in which two bodies are more than 3 cm inside each other (trunk, head, thighs, shins)
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import ROOT, Anim, Rig  # noqa: E402
from mx import gauss, segdist  # noqa: E402
from plan import contacts  # noqa: E402
from touch import BODY as SKIN, TRUNK, pair_gap  # noqa: E402
from track import sample_track  # noqa: E402

FPS = 60
TOUCH = (-0.02, 0.03)        # m between the skins that count as a contact: less is one body inside the other, more is air
BODY = (('trunk', 'pelvis', 'neck', 0.135), ('head', 'neck', 'head', 0.10), ('thighL', 'hipL', 'knL', 0.075), ('thighR', 'hipR', 'knR', 0.075),
        ('shinL', 'knL', 'anL', 0.05), ('shinR', 'knR', 'anR', 0.05))
ARMS = (('armL', 'shL', 'elL', 0.045), ('armR', 'shR', 'elR', 0.045), ('foreL', 'elL', 'wrL', 0.038), ('foreR', 'elR', 'wrR', 0.038), ('handL', 'wrL', 'palmL', 0.035), ('handR', 'wrR', 'palmR', 0.035))


def gap(Ja, Jb, sa, sb, parts_a=BODY, parts_b=BODY, w=slice(None)):
    """smallest distance between two bodies per frame (negative = inside each other)"""
    out = None
    for _, a0, a1, ra in parts_a:
        for _, b0, b1, rb in parts_b:
            d = segdist(Ja[a0][w], Ja[a1][w], Jb[b0][w], Jb[b1][w]) - ra * sa - rb * sb
            out = d if out is None else np.minimum(out, d)
    return out


def planted(J, s, thr=0.035):
    z = np.minimum(J['heel' + s][:, 2], J['toe' + s][:, 2])
    v = np.linalg.norm(np.gradient(gauss(J['toe' + s], 1), axis=0), axis=1) * FPS
    return (z < thr) & (v < 0.8)


def contact_at(A, a, b, c, n):
    """the trunk gap of screener a and defender b at the contact c (frame), measured on their skins"""
    f = np.arange(max(0, c - 18), min(n, c + 50), 2)
    m = (f >= c - 6) & (f <= c + 27)
    out = {}
    for name, sec, parts in (('trunk_gap', 'touch_s', TRUNK), ('body_gap', 'body_s', SKIN + ('shin',))):
        g = pair_gap(A, a, b, f, parts, parts)[0]
        out[name] = round(float(g[m].min()), 3)
        out[sec] = round(float(((g >= TOUCH[0]) & (g <= TOUCH[1])).sum()) * 2 / FPS, 2)
    return out


def judge(A, play):
    n = A.n
    J = {k: A.joints(k) for k in A.players}
    team = {k: p.team for k, p in A.players.items()}
    sc = {k: p.sc for k, p in A.players.items()}
    H = {k: float(Rig.get(p.rig).head[0][2] * p.sc) for k, p in A.players.items()}
    out = {'play': A.play, 'contests': [], 'finish': [], 'stance': [], 'screens': [], 'overlap': []}
    for e in play['ball']:
        if e['type'] not in ('shot', 'layup'):
            continue
        s, f0 = e['player'], int(round(e['t0'] * FPS))
        if f0 >= n - 2:
            continue
        foot = np.stack([np.minimum(J[s]['heel' + x][:, 2], J[s]['toe' + x][:, 2]) for x in 'LR'], 1)[f0:min(n, f0 + 90)]
        down = [np.where((foot[:, i] < 0.04) & (np.maximum.accumulate(foot[:, i]) > 0.08))[0] for i in (0, 1)]
        r = dict(who=s, shot=e['type'], t=e['t0'], knee=round(max(float(J[s]['kn' + x][f0, 2] - J[s]['hip' + x][f0, 2]) for x in 'LR'), 2),
                 follow=round(max(float(J[s]['wr' + x][min(n - 1, f0 + 27), 2] - J[s]['sh' + x][min(n - 1, f0 + 27), 2]) for x in 'LR'), 2))
        if len(down[0]) and len(down[1]) and f0 + max(down[0][0], down[1][0]) + 20 < n:
            i = f0 + int(max(down[0][0], down[1][0]))
            w = slice(i, min(n, i + 30))
            leg = [(J[s]['kn' + x][w] - J[s]['hip' + x][w], J[s]['an' + x][w] - J[s]['kn' + x][w]) for x in 'LR']
            bend = [np.degrees(np.arccos(np.clip((u * v).sum(-1) / np.linalg.norm(u, axis=-1) / np.linalg.norm(v, axis=-1), -1, 1))).max() for u, v in leg]
            r.update(land=round((i - f0) / FPS, 2), hip=round(float(J[s]['pelvis'][w, 2].min()) / H[s], 2), flex=int(max(bend)))
        out['finish'].append(r)
        for k in A.players:
            if team[k] == team[s]:
                continue
            d = np.linalg.norm((J[k]['pelvis'] - J[s]['pelvis'])[:, :2], axis=1)
            if d[f0] > 2.0:
                continue
            up = {x: float(J[k]['wr' + x][f0, 2] - J[k]['sh' + x][f0, 2]) for x in 'LR'}
            w = slice(max(0, f0 - 12), min(n, f0 + 36))
            body = gap(J[k], J[s], sc[k], sc[s], w=w)
            arms = np.minimum(gap(J[k], J[s], sc[k], sc[s], ARMS, BODY, w), gap(J[k], J[s], sc[k], sc[s], BODY, ARMS, w))
            land = {}
            for x in 'LR':
                z = np.minimum(J[k]['heel' + x][:, 2], J[k]['toe' + x][:, 2])[f0:min(n, f0 + 60)]
                fl = np.where(z[6:] < 0.05)[0]               # first touch after the highest point of the jump
                land[x] = int(fl[0]) if len(fl) and z[:7].min() > 0.06 else None
            both = None if None in land.values() else abs(land['L'] - land['R']) <= 5
            out['contests'].append(dict(t=e['t0'], shot=e['type'], shooter=s, who=k, dist=round(float(d[f0]), 2), hand=round(max(up.values()), 2), jump=round(float(J[k]['pelvis'][f0:f0 + 14, 2].max() / H[k]), 2),
                                        gap=round(float(body.min()), 3), arm_gap=round(float(arms.min()), 3), both=both))
    for e in play['ball']:
        if e['type'] == 'hold' and e.get('dribble'):
            k = e['player']
            v = np.linalg.norm(np.gradient(gauss(J[k]['pelvis'][:, :2], 6), axis=0), axis=1) * FPS
            m = np.zeros(n, bool)
            m[int(e['from'] * FPS):int(e['to'] * FPS)] = True
            m &= v < 1.2
            if m.sum() < 18:
                continue
            out['stance'].append(dict(who=k, seconds=round(float(m.sum()) / FPS, 2), hip=round(float(np.median(J[k]['pelvis'][m, 2])) / H[k], 3), ankles=round(float(np.median(np.linalg.norm((J[k]['anL'] - J[k]['anR'])[m, :2], axis=1))), 2),
                                      ball=round(float(np.median(np.linalg.norm((A.ball.pos - J[k]['pelvis'])[m, :2], axis=1))), 2)))
    tr = {p['id']: sample_track(play['tracks'][p['id']], np.minimum(np.arange(n) / FPS, play['duration'])) for p in play['players']}
    hit = {(s, k, f0): c for s, k, f0, _, c in contacts(play, tr, n)}
    for k, acts in (play.get('actions') or {}).items():
        for a in acts:
            if a['type'] != 'screen' or k not in J or a.get('face') not in J:
                continue
            foe, f0, f1 = a['face'], int(a['from'] * FPS), min(n - 1, int(a['to'] * FPS))
            c = hit.get((k, foe, f0))
            pl = planted(J[k], 'L') & planted(J[k], 'R')
            i = f0
            while i > 0 and pl[i - 1] and pl[i]:
                i -= 1
            while i < f1 and not pl[i]:
                i += 1
            e = min(f1, c if c is not None else f1 - 6)
            mv = max(float(np.linalg.norm(np.ptp(J[k]['toe' + x][i:e, :2], axis=0))) if e > i + 2 else 0.0 for x in 'LR')
            w = slice(i, max(i + 1, e))
            out['screens'].append(dict(who=k, on=foe, t=a['from'], set=round(i / FPS - a['from'], 2), contact=None if c is None else round(c / FPS - a['from'], 2),
                                       ankles=round(float(np.median(np.linalg.norm((J[k]['anL'] - J[k]['anR'])[w, :2], axis=1))), 2), hip=round(float(np.median(J[k]['pelvis'][w, 2])) / H[k], 3), feet_moved=round(mv, 3), gap=round(float(gap(J[k], J[foe], sc[k], sc[foe], w=slice(f0, f1)).min()), 3)))
            if c is not None:
                out['screens'][-1].update(contact_at(A, k, foe, c, n))
    ids = list(A.players)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            near = np.linalg.norm((J[a]['pelvis'] - J[b]['pelvis'])[:, :2], axis=1) < 1.3
            if not near.any():
                continue
            g = gap(J[a], J[b], sc[a], sc[b])
            bad = np.where(g < -0.03)[0]
            if len(bad):
                out['overlap'].append(dict(a=a, b=b, frames=len(bad), depth=round(float(-g.min()), 3), t=[round(float(bad[0]) / FPS, 2), round(float(bad[-1]) / FPS, 2)], worst=round(float(g.argmin()) / FPS, 2)))
    out['overlap_frames'] = int(sum(o['frames'] for o in out['overlap']))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--play', help='play file, when it is not in template/tactical/plays')
    ap.add_argument('--json')
    a = ap.parse_args()
    R = []
    for f in a.files:
        A = Anim.load(f)
        with open(a.play or os.path.join(ROOT, 'template', 'tactical', 'plays', A.play + '.json')) as fh:
            r = judge(A, json.load(fh))
        R.append(r)
        print('==', r['play'], os.path.dirname(f))
        for k in ('contests', 'finish', 'stance', 'screens', 'overlap'):
            for x in r[k]:
                print('  %-8s' % k, ' '.join(f'{a}={b}' for a, b in x.items()))
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(R, fh, indent=1)


if __name__ == '__main__':
    main()
