"""Who reacts to a shot, and the small changes of the authored tracks that this needs (landing space for the shooter, straight jumps, screeners who
are set in time). Decided from distances, speeds and times of the play, never per play. The bodies are made in behave.py."""
import numpy as np

from mx import gauss, smooth01, unit

FPS = 60
RIM = np.array([0.0, 1.575])
TO, LA = -8, 20              # take-off and landing of a contest jump, frames from the release: 0.47 s in the air, 27 cm, highest 0.10 s after the release
RUNNING = 1.9                # m/s: a faster defender does not jump, he arrives with a high hand (a flying defender lands on the shooter)


def dilate(x, k):
    p = np.pad(x, k, mode='edge')
    return np.max(np.stack([p[i:i + len(x)] for i in range(2 * k + 1)]), 0)


def bump(n, a, b, up, down):
    """0 -> 1 in `up` frames before a, 1 on [a, b], back to 0 in `down` frames after b"""
    f = np.arange(n)
    return smooth01((f - (a - up)) / max(up, 1)) * smooth01(((b + down) - f) / max(down, 1))


def roles(play, tr, n):
    """{defender: [reaction]} for every shot, from distance and speed around the release"""
    team = {p['id']: p['team'] for p in play['players']}
    out = {k: [] for k in tr}
    for e in play['ball']:
        if e['type'] not in ('shot', 'layup'):
            continue
        s, f0 = e['player'], int(round(e['t0'] * FPS))
        if not 40 < f0 < n - 12:
            continue
        foes = [k for k in tr if team[k] != team[s]]
        w = slice(f0 - 8, min(n, f0 + 7))
        d = {k: float(np.linalg.norm(tr[k] - tr[s], axis=1)[w].min()) for k in foes}
        v = {k: float(np.linalg.norm(np.gradient(gauss(tr[k], 4), axis=0)[f0 - 8]) * FPS) for k in foes}
        near = 0
        for k in sorted(foes, key=d.get):
            r = dict(shot=e['type'], shooter=s, f0=f0, dist=d[k])
            if d[k] < 2.3 and near < (3 if e['type'] == 'layup' else 2):
                near += 1
                rim = np.linalg.norm(tr[k][f0] - RIM)
                r['kind'] = 'jump' if d[k] < 1.0 or v[k] < RUNNING and d[k] < 1.9 else 'closeout'
                r['both'] = bool(e['type'] == 'layup' and near == 1 and rim < 2.6)       # rim protector: straight up, both arms
            elif d[k] < 4.8:
                r['kind'], r['both'] = 'active', False
            else:
                continue
            out[k].append(r)
    return out


def plan_paths(play, tr, n):
    """authored tracks -> (tracks with landing space and vertical jumps, reactions). The change is smooth and as small as it can be"""
    team = {p['id']: p['team'] for p in play['players']}
    react = roles(play, tr, n)
    out = {k: v.copy() for k, v in tr.items()}
    f = np.arange(n)

    def push(a, b, dmin, share=1.0):
        """moves a away from b (and b from a by 1 - share) until they are dmin apart"""
        for _ in range(8):
            v = out[a] - out[b]
            L = np.linalg.norm(v, axis=1)
            need = np.maximum(0, dmin - L)
            if need.max() < 0.004:
                return
            u = unit(gauss(unit(v), 7))
            amp = gauss(dilate(need, 7)[:, None], 7)
            out[a] = out[a] + u * amp * share
            out[b] = out[b] - u * amp * (1 - share)
    for e in play['ball']:
        if e['type'] not in ('shot', 'layup'):
            continue
        s, f0 = e['player'], int(round(e['t0'] * FPS))
        foes = [k for k in tr if any(r['f0'] == f0 for r in react[k])]
        room = 0.98 if e['type'] == 'shot' else 0.84
        for k in foes:
            push(k, s, room * bump(n, f0 - 14, f0 + 48, 30, 60) + 0.72 * smooth01((f - f0 - 48) / 60))
        for i, a in enumerate(foes):
            for b in foes[i + 1:]:
                push(a, b, 0.80 * smooth01((f - f0 + 40) / 30), 0.5)
        for k in foes:
            r = next(r for r in react[k] if r['f0'] == f0)
            if r['kind'] != 'jump':
                continue
            # straight up: the run is over before the take-off, the landing is where he jumped (a little further with what is left of his speed)
            a, b = f0 + TO, min(n - 1, f0 + LA + 8)
            if b - a < 6:
                continue
            p = gauss(out[k], 5)
            v = (p[a] - p[a - 6]) / 6
            sp = np.linalg.norm(v)
            v = v * min(1.0, 0.45 / FPS / max(sp, 1e-9))
            jump = p[a] + v * (f - a)[:, None]
            w = smooth01((f - (a - 16)) / 16) * smooth01((b + 48 - f) / 48)
            out[k] = gauss(out[k] * (1 - w[:, None]) + np.where((f <= b)[:, None], jump, jump[b]) * w[:, None], 3)
    return out, react
