"""Who reacts to a shot, and the small changes of the authored tracks that this needs (landing space for the shooter, straight jumps, screeners who
are set in time). Decided from distances, speeds and times of the play, never per play. The bodies are made in behave.py."""
import numpy as np

from mx import gauss, smooth01, unit

FPS = 60
RIM = np.array([0.0, 1.575])
TO, LA = -8, 20              # take-off and landing of a contest jump, frames from the release: 0.47 s in the air, 27 cm, highest 0.10 s after the release
IN, HOLD, OUT = 28, 22, 30   # frames: a screened defender closes the last gap, stays on the screener, comes free
TOUCH = 0.47                 # m, pelvis to pelvis at the contact with a screener: first guess, behave.meet() corrects it with the real skins
RUNNING = 1.9                # m/s: a faster defender does not jump, he arrives with a high hand (a flying defender lands on the shooter)


def dilate(x, k):
    p = np.pad(x, k, mode='edge')
    return np.max(np.stack([p[i:i + len(x)] for i in range(2 * k + 1)]), 0)


def bump(n, a, b, up, down):
    """0 -> 1 in `up` frames before a, 1 on [a, b], back to 0 in `down` frames after b"""
    f = np.arange(n)
    return smooth01((f - (a - up)) / max(up, 1)) * smooth01(((b + down) - f) / max(down, 1))


DUNK_ROOM = 2.3              # m: a defender this close to a dunk either challenges it or is beaten
LATE = 5                     # frames: the challenger of a dunk leaves the floor after the finisher
CLEAR = 1.45                 # m: how far a beaten defender stays from the man who dunks


def in_front(tr, s, k, f0):
    """cosine of the angle between the way to the ring and the way to the defender k, seen from the finisher s"""
    a, b = tr[k][f0] - tr[s][f0], RIM - tr[s][f0]
    return float(unit(a) @ unit(b))


def beaten(play, tr):
    """[(finisher, defender, frame)]: men close to a dunk who do not challenge it"""
    team = {p['id']: p['team'] for p in play['players']}
    react = roles(play, tr, len(next(iter(tr.values()))))
    out = []
    for e in play['ball']:
        if e.get('dunk'):
            s, f0 = e['player'], int(round(e['t0'] * FPS))
            out += [(s, k, f0) for k in tr if team[k] != team[s] and np.linalg.norm(tr[k][f0] - tr[s][f0]) < DUNK_ROOM and not any(r['f0'] == f0 and r['kind'] in ('jump', 'closeout') for r in react[k])]
    return out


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
        dunk = [k for k in sorted(foes, key=d.get) if e.get('dunk') and d[k] < DUNK_ROOM]
        up = next((k for k in dunk if in_front(tr, s, k, f0) > -0.35), None)               # a dunk has one late challenger: the nearest man who is not behind the finisher
        for k in sorted(foes, key=d.get):
            r = dict(shot=e['type'], shooter=s, f0=f0, dist=d[k])
            if k in dunk and k != up:                                                     # the others are beaten: they stay down and out of the way (plan_paths, dunk.py)
                continue
            if d[k] < 2.3 and near < (3 if e['type'] == 'layup' else 2):
                near += 1
                rim = np.linalg.norm(tr[k][f0] - RIM)
                r['kind'] = 'jump' if d[k] < 1.0 or v[k] < RUNNING and d[k] < 1.9 else 'closeout'
                r['both'] = bool(e['type'] == 'layup' and near == 1 and rim < 2.6 and k != up)       # rim protector: straight up, both arms
                r['late'] = k == up                                                         # a dunk is challenged late, with one hand, from the side
            elif d[k] < 4.8:
                r['kind'], r['both'] = 'active', False
            else:
                continue
            out[k].append(r)
    return out


def second_later(react, lag=8):
    """two men who jump at the same shot do not jump like one: the one who is farther away leaves the floor 0.13 s later"""
    for r in (r for rs in react.values() for r in rs):
        if r.pop('late', False):
            r['f0'] += LATE
    for f0 in {r['f0'] for rs in react.values() for r in rs}:
        for r in sorted((r for rs in react.values() for r in rs if r['kind'] == 'jump' and r['f0'] == f0), key=lambda r: r['dist'])[1:]:
            r['f0'] += lag


def contacts(play, tr, n):
    """[(screener, defender, first frame, last frame, frame of the contact)] of every authored screen that a defender runs into"""
    acts, out = play.get('actions') or {}, []
    for s, aa in acts.items():
        for a in aa:
            if a['type'] != 'screen' or a.get('face') not in tr or s not in tr:
                continue
            k, f0, f1 = a['face'], int(a['from'] * FPS), min(n - 1, int(a['to'] * FPS) + 18)
            if f1 - f0 < 12:
                continue
            hit = [b['from'] for b in acts.get(k, []) if b['type'] == 'bump' and a['from'] - 0.4 <= b['from'] <= a['to'] + 0.3]
            d = np.linalg.norm(tr[k] - tr[s], axis=1)[f0:f1]
            if not hit and d.min() > 0.95:
                continue
            out.append((s, k, f0, f1, int(round(hit[0] * FPS)) if hit else f0 + int(np.argmin(d))))
    return out


def warp(x, shift):
    """a track read `shift` frames later (positive = the player is ahead of the authored time)"""
    f = np.clip(np.arange(len(x)) + shift, 0, len(x) - 1)
    return np.stack([np.interp(f, np.arange(len(x)), x[:, c]) for c in range(x.shape[1])], 1)


def plan_paths(play, tr, n):
    """authored tracks -> (tracks with landing space, vertical jumps and screeners who are set in time, reactions to shots, screen contacts).
    The change is smooth and as small as it can be"""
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

    # ---- the screener comes 0.2 s earlier: set, wide and still before anybody touches him
    for s, aa in (play.get('actions') or {}).items():
        for a in aa:
            if a['type'] != 'screen' or s not in out:
                continue
            f0, f1 = int(a['from'] * FPS), min(n - 1, int(a['to'] * FPS))
            v = np.linalg.norm(np.gradient(gauss(out[s], 2), axis=0), axis=1) * FPS
            still = np.where(v[max(0, f0 - 36):f1] < 0.25)[0]
            if not len(still):
                continue
            st = max(0, f0 - 36) + int(still[0])
            if st < 50 or v[max(0, st - 60):st].max() < 0.8:
                continue
            out[s] = gauss(warp(out[s], 12 * smooth01((f - (st - 62)) / 44) * (1 - smooth01((f - st) / 30))), 2)
    # ---- frames in which every screener stands: from his arrival to the end of the screen, or until his own track leaves
    sets = {k: [] for k in tr}
    for s, aa in (play.get('actions') or {}).items():
        for a in aa:
            if a['type'] != 'screen' or s not in out:
                continue
            f0, f1 = int(a['from'] * FPS), min(n - 1, int(a['to'] * FPS))
            v = np.linalg.norm(np.gradient(gauss(out[s], 2), axis=0), axis=1) * FPS
            go = v > 0.35
            st = f0
            while st > max(2, f0 - 45) and not go[st - 1] and not go[st]:
                st -= 1
            while st < f1 and go[st]:
                st += 1
            en = st
            while en < f1 and not go[en]:
                en += 1
            if en - st > 24:
                sets[s].append((st, en))
    hits = contacts(play, out, n)

    # ---- arm's length to the man with the ball (further from a handler who probes low), nobody inside a team mate
    has = {k: np.zeros(n) for k in tr}
    for e in play['ball']:
        if e['type'] == 'hold':
            has[e['player']][int(e['from'] * FPS):int(e['to'] * FPS) + 1] = 1
    def apart():
        for k in tr:
            for s in tr:
                if team[k] != 'X' or team[s] == 'X' or np.linalg.norm(out[k] - out[s], axis=1).min() > 1.0:
                    continue
                v = np.linalg.norm(np.gradient(gauss(out[s], 4), axis=0), axis=1) * FPS
                push(k, s, 0.60 + gauss((has[s] * (0.12 + 0.20 * (1 - smooth01((v - 1.4) / 1.4))))[:, None], 9)[:, 0])
        ids = [k for k in tr if team[k] == 'X']
        for i, a in enumerate(ids):
            for b in ids[i + 1:]:
                push(a, b, np.full(n, play.get('room', 0.66)), 0.5)
    apart()
    # ---- the screened defender runs INTO the screener: from 0.45 s before the contact he closes the gap that the scenario engine leaves (its bodies are circles of
    # 0.64 m), stays on him for HOLD, then goes round him. The last centimetres come from the skins (behave.meet)
    for s, k, f0, f1, c in hits:
        out[k] = gauss(warp(out[k], -5.5 * bump(n, c + 6, c + 12, 14, 34)), 2)
        push(k, s, 0.80 * bump(n, min(f0, c - 26), c - 20, 24, 16) + 0.80 * bump(n, c + HOLD + 24, max(f1, c + HOLD + 24), 24, 24))    # no thigh touches before and after it
        v = out[s] - out[k]
        L = np.linalg.norm(v, axis=1)
        w = bump(n, c + 1, c + HOLD, IN, OUT)
        u = unit(gauss(unit(v), 5))
        out[k] = out[k] + u * gauss((np.clip(L - TOUCH, -0.10, 0.45) * w)[:, None], 2.5)
    for e in play['ball']:
        if e['type'] not in ('shot', 'layup'):
            continue
        s, f0 = e['player'], int(round(e['t0'] * FPS))
        foes = [k for k in tr if any(r['f0'] == f0 for r in react[k])]
        for k in foes:
            # a finisher carries the ball half a metre in front of him: whoever stands between him and the rim needs more room than a man beside him
            a, b = out[k][f0 - 14] - out[s][f0 - 14], RIM - out[s][f0 - 14]
            front = float(np.clip((unit(a) @ unit(b) - 0.2) / 0.5, 0, 1))
            room = 0.98 if e['type'] == 'shot' else 0.84 + 0.30 * front
            push(k, s, room * bump(n, f0 - 22, f0 + 48, 30, 60) + 0.72 * smooth01((f - f0 - 48) / 60))
        for i, a in enumerate(foes):
            for b in foes[i + 1:]:
                push(a, b, 0.96 * smooth01((f - f0 + 40) / 30), 0.5)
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
    for s, k, f0 in beaten(play, out):                                                      # a beaten man gives the dunk its room, also when the finisher comes down
        push(k, s, CLEAR * bump(n, f0 - 20, f0 + 80, 34, 40))
    second_later(react)
    return out, react, hits, sets
