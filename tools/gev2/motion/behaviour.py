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
helpers     a defender who comes to the ball of somebody else (guard.py): hips (share of standing), trunk (degrees), highest hand over its shoulder (m),
            angles of chest and head to the ball (degrees), all medians while he comes, and the largest speed
closeouts   first = seconds from the release until he runs at the receiver, flight = speed at the catch against the largest one while the ball flew, chest0 and chest1 =
            angle of his chest to the receiver at release and arrival, hand and hip = at the arrival, steps = feet that land in the last 0.5 s
defence     per defender until the last shot: hips, trunk, share of the time with both hands more than 0.40 m under the shoulders (runs do not count), share of
            frames that come from somebody who dribbled, head to ball or man (degrees, the nearer one)
waiting     per attacker without the ball who stands: way of the pelvis (m/s), knee (degrees), highest hand under its shoulder (m), steps per second
air         stretches of every man with no foot on the floor (more than 2 cm up): seconds (without the time he hangs on the ring), height of the lower foot, the longest
            time that gravity allows for this height (1.15 x 2 sqrt(2h/g)), speed. floats = longer than that; hops = in the air below 1.8 m/s without a jump (under
            0.10 m): who stands, dribbles on the spot or walks always has a foot on the floor
alerts      what a coach would stop the video for: upright, low hands, back to the ball, late, slows down, ball clip, statue, floats, hops
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.abspath(os.path.join(HERE, '..'))]
from anim import ROOT, Anim, Rig  # noqa: E402
from mx import gauss, qconj, qmul, segdist, wrap, yaw_of  # noqa: E402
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


AIR, SLACK, JUMP, WALK, HOP = 0.02, 1.15, 0.10, 1.8, 5     # m, share of the time of a free fall, m, m/s, frames


def airs(J, hang=()):
    """[dict] of every stretch in which the lower foot is off the floor. J = joints of one man; hang: [(from s, to s)] on the ring"""
    lo = np.min([J[k + s][:, 2] for s in 'LR' for k in ('toe', 'heel')], axis=0)
    lo = lo - np.percentile(lo, 8)
    v = np.linalg.norm(np.gradient(gauss(J['pelvis'][:, :2], 4), axis=0), axis=1) * FPS
    d = np.diff(np.concatenate([[0], (lo > AIR).astype(int), [0]]))
    out = []
    for a, b in zip(np.where(d == 1)[0], np.where(d == -1)[0]):
        if b - a < 3:
            continue
        s = (b - a) / FPS - sum(max(0.0, min(b / FPS, y) - max(a / FPS, x)) for x, y in hang)
        h = float(lo[a:b].max())
        most = SLACK * 2 * np.sqrt(2 * h / 9.81)
        speed = float(v[a:b].mean())
        bad = 'floats' if s > most + 1 / FPS else 'hops' if speed < WALK and h < JUMP and b - a >= HOP else ''
        out.append(dict(t=[round(a / FPS, 2), round(b / FPS, 2)], seconds=round(s, 2), height=round(h, 2), most=round(float(most), 2), speed=round(speed, 1), bad=bad))
    return out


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


def _tags(p, n):
    out = [''] * n
    r = p.tags or []
    for i, (a, v) in enumerate(r):
        out[a:r[i + 1][0] if i + 1 < len(r) else n] = [v] * ((r[i + 1][0] if i + 1 < len(r) else n) - a)
    return out[:n]


def guards(A, play, J, H):
    """the defence: helpers, close-outs, hands and hips of everybody, attackers who wait"""
    import guard as GD
    n = A.n
    root = {k: J[k]['pelvis'][:, :2] for k in A.players}
    G = GD.read(play, root, A.ball.pos, n)
    man = {p['id']: p.get('guards') for p in play['players']}
    end = min([int(round(e['t0'] * FPS)) for e in play['ball'] if e['type'] in ('shot', 'layup')] + [n])
    out = {'helpers': [], 'closeouts': [], 'defence': [], 'waiting': [], 'alerts': []}
    f = np.arange(n)
    M = {}
    for k, p in A.players.items():
        Rg = Rig.get(p.rig)
        qc = qmul(p.q, np.broadcast_to(qconj(Rg.R), p.q.shape))
        up = J[k]['neck'] - J[k]['pelvis']
        fl = []
        for s in 'LR':
            u, w = J[k]['hip' + s] - J[k]['kn' + s], J[k]['an' + s] - J[k]['kn' + s]
            fl.append(180 - np.degrees(np.arccos(np.clip((u * w).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(w, axis=1), -1, 1))))
        M[k] = dict(hip=J[k]['pelvis'][:, 2] / H[k], lean=np.degrees(np.arccos(np.clip(up[:, 2] / np.linalg.norm(up, axis=1), -1, 1))),
                    hand=np.maximum(J[k]['wrL'][:, 2] - J[k]['shL'][:, 2], J[k]['wrR'][:, 2] - J[k]['shR'][:, 2]), chest=yaw_of(qc[:, Rg.index['chest']]),
                    head=yaw_of(qc[:, Rg.index['head']]), v=GD.track_speed(root[k]), knee=np.minimum(*fl), tag=_tags(p, n),
                    land=np.stack([np.concatenate([[False], ~pl[:-1] & pl[1:]]) for pl in (planted(J[k], s) for s in 'LR')], 1))
    to = lambda k, x: np.arctan2(*(x - root[k]).T[::-1])                                                     # noqa: E731
    off = lambda y, a: np.degrees(np.abs(wrap(y - a)))                                                       # noqa: E731
    r2 = lambda x, d=2: round(float(x), d)                                                                   # noqa: E731
    ball = A.ball.pos[:, :2]
    for k, r, f0, f1, arr in GD.closeouts(play, root, n):
        m = M[k]
        d = np.linalg.norm(root[r] - root[k], axis=1)
        closing = -np.gradient(gauss(d[:, None], 3)[:, 0]) * FPS
        go = np.where(closing[f0:arr + 1] > 0.8)[0]
        to_r = to(k, root[r])
        x = dict(who=k, to=r, t=r2(f0 / FPS), first=r2(go[0] / FPS) if len(go) else None, arrive=r2((arr - f1) / FPS), flight=r2(m['v'][f1] / max(m['v'][f0:f1 + 1].max(), 1e-6)),
                 vmax=r2(m['v'][f0:arr + 1].max(), 1), chest0=int(off(m['chest'], to_r)[f0]), chest1=int(off(m['chest'], to_r)[arr]), hand=r2(m['hand'][max(0, arr - 4):arr + 14].max()),
                 hip=r2(m['hip'][max(0, arr - 12):arr + 12].min()), steps=int(m['land'][max(0, arr - 26):arr + 5].sum()))
        out['closeouts'].append(x)
        for bad, word in ((x['hand'] < 0.10, 'low hands'), (x['hip'] > 0.88, 'upright'), (x['first'] is None or x['first'] > 0.35, 'late'), (x['flight'] < 0.55, 'slows down')):
            if bad:
                out['alerts'].append(f'{word}: close-out of {k} to {r} at {x["t"]} s')
    for k in A.players:
        m, g = M[k], G[k]
        if g.team == 'X':
            c = np.diff(np.concatenate([[0], ((g.help > 0.5) & (m['v'] > 0.7) & (f < end)).astype(int), [0]]))
            for a, b in zip(np.where(c == 1)[0], np.where(c == -1)[0]):
                if b - a < 18 or g.dist[min(b, n - 1)] > 2.6 or g.dist[a] - g.dist[a:b].min() < 0.8:
                    continue
                w = slice(a, b)
                x = dict(who=k, t=[r2(a / FPS), r2(b / FPS)], hip=r2(np.median(m['hip'][w])), lean=int(np.median(m['lean'][w])), hand=r2(np.median(m['hand'][w])),
                         chest=int(np.median(off(m['chest'], to(k, ball))[w])), head=int(np.median(off(m['head'], to(k, ball))[w])), vmax=r2(m['v'][w].max(), 1))
                out['helpers'].append(x)
                for bad, word in ((x['hip'] > 0.90 and x['lean'] < 14, 'upright'), (x['hand'] < -0.35, 'low hands'), (x['head'] > 50, 'back to the ball')):
                    if bad:
                        out['alerts'].append(f'{word}: help of {k} at {x["t"][0]} s')
            w = f < end
            slow = w & (m['v'] < 3.0)
            look = np.minimum(off(m['head'], to(k, ball)), off(m['head'], to(k, root[man[k]])) if man.get(k) in root else 360)
            clip = np.array([t.startswith('dribble') for t in m['tag']])
            x = dict(who=k, hip=r2(np.median(m['hip'][slow])) if slow.any() else None, lean=int(np.median(m['lean'][w])), low=r2((m['hand'][slow] < -0.40).mean()) if slow.any() else 0.0, clip=r2(clip[w].mean()), look=int(np.median(look[w])))
            out['defence'].append(x)
            for bad, word in ((x['low'] > 0.5, 'low hands'), (x['clip'] > 0.02, 'ball clip')):
                if bad:
                    out['alerts'].append(f'{word}: {k}')
        else:
            free = np.array([A.ball.holder(i) != k for i in range(n)])
            w = free & (m['v'] < 1.4) & (f < end)
            if w.sum() < 60:
                continue
            x = dict(who=k, seconds=r2(w.sum() / FPS, 1), moves=r2(np.median(m['v'][w])), knee=int(np.median(m['knee'][w])), hand=r2(np.median(m['hand'][w])), steps=r2(m['land'][w].sum() / (w.sum() / FPS)))
            out['waiting'].append(x)
            if x['moves'] < 0.05 and x['steps'] < 0.2:
                out['alerts'].append(f'statue: {k}')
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
    if any(p.get('guards') for p in play['players']):
        out.update(guards(A, play, J, H))
    ring = [x for x in ((A.extra or {}).get('ball') or {}).get('events', []) if x['k'] == 'hang']
    dunker = {e['player'] for e in play['ball'] if e.get('dunk')}
    out['air'] = [dict(who=k, **x) for k in ids for x in airs(J[k], [(x['t'], x['t1']) for x in ring] if k in dunker else ())]
    out['alerts'] = out.get('alerts', []) + [f'{x["bad"]}: {x["who"]} {x["t"][0]} to {x["t"][1]} s ({x["seconds"]} s in the air, {100 * x["height"]:.0f} cm up, gravity allows {x["most"]} s)' if x['bad'] == 'floats'
                                             else f'hops: {x["who"]} {x["t"][0]} to {x["t"][1]} s at {x["speed"]} m/s' for x in out['air'] if x['bad']]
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
        for k in ('contests', 'finish', 'stance', 'screens', 'overlap', 'closeouts', 'helpers', 'defence', 'waiting'):
            for x in r.get(k, ()):
                print('  %-9s' % k, ' '.join(f'{a}={b}' for a, b in x.items()))
        print('  air       %d stretches without a foot on the floor, longest %.2f s' % (len(r['air']), max([x['seconds'] for x in r['air']] + [0])))
        for x in r.get('alerts', ()):
            print('  ALERT    ', x)
    if a.json:
        with open(a.json, 'w') as fh:
            json.dump(R, fh, indent=1)


if __name__ == '__main__':
    main()
