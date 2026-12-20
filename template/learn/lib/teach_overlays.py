#!/usr/bin/env python3
"""E2A Learn TEACHING OVERLAY PRESETS v1 (20 Dec 2026, overnight V002 visual lab).

Five reusable presets (drop, blitz, help, closeout, transition) that turn ONE play + the roles of a few players into a
list of existing engine ov3 overlays (defSep, openSpace, ring, passLane, covLink, closeout, shotWindow, groupBand).
Every anchor is computed from the play's real tracks and ball events at the moment of the read: no hand-placed
coordinates, no engine change, no new defaults. Times come out in SHOT time (via the shot's remap), so the list can be
appended to a shot's ov3 as-is.

    from teach_overlays import preset, validate
    ov = preset('drop', play, shot, handler='O1', big='X5')
    errors = validate(ov, play, shot)

CLI (writes a props copy with the preset applied to one shot; the master's props are never modified in place):
    python3 template/learn/lib/teach_overlays.py <props.json> <shotId> <preset> key=value ... --out <new.props.json>
            [--replace]    # drop the shot's own non-marker overlays first (pure "after" view)
"""
import json, math, sys

GOLD, CORAL, WHITE, BLUE = '#C9A24D', '#E5483A', '#FFFFFF', '#7FB2FF'


# ---------- play helpers (same conventions as learn_qa.py: tracks {pid: [[t, x, y], ...]}) ----------
def pos(play, pid, t):
    tr = play['tracks'][pid]
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    for a, b in zip(tr, tr[1:]):
        if b[0] >= t:
            u = (t - a[0]) / max(1e-9, b[0] - a[0])
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u
    return tr[-1][1], tr[-1][2]


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def shot_time(shot, pt):
    """play time -> shot time through the shot's piecewise-linear remap [[shot_t, play_t], ...]."""
    rm = shot['remap']
    if pt <= rm[0][1]:
        return rm[0][0]
    for a, b in zip(rm, rm[1:]):
        if b[1] >= pt:
            return a[0] + (b[0] - a[0]) * (pt - a[1]) / max(1e-9, b[1] - a[1])
    return rm[-1][0]


def shot_len(shot):
    return shot['remap'][-1][0]


def camera_yaw(shot, st, default=0.0):
    """yaw (deg) of the shot's orbit camera at shot time `st` (keyframes [{at, rig: {yaw}}], interpolated linearly
    between keys; a dict camera or a missing yaw gives `default`). Used to orient floor labels so they read upright."""
    cam = shot.get('camera')
    if isinstance(cam, dict):
        return float((cam.get('rig') or cam).get('yaw', default))
    keys = [(k.get('at', 0.0), (k.get('rig') or {}).get('yaw')) for k in (cam or []) if (k.get('rig') or {}).get('yaw') is not None]
    if not keys:
        return default
    if st <= keys[0][0]:
        return float(keys[0][1])
    for (a0, y0), (a1, y1) in zip(keys, keys[1:]):
        if a1 >= st:
            return float(y0 + (y1 - y0) * (st - a0) / max(1e-9, a1 - a0))
    return float(keys[-1][1])


def first(play, kind, **kw):
    for b in play['ball']:
        if b['type'] == kind and all(b.get(k) == v for k, v in kw.items()):
            return b
    raise ValueError(f"no {kind} event with {kw} in play {play.get('id')}")


def gather(play, player, before):
    """start of the last non-dribble hold of `player` that ends at or before `before` (the gather before a shot/pass)."""
    best = None
    for b in play['ball']:
        if b['type'] == 'hold' and b.get('player') == player and not b.get('dribble') and b['to'] <= before + 1e-6:
            best = b['from']
    return best if best is not None else before - 0.3


def nearest(play, pid, team, t, exclude=()):
    p = pos(play, pid, t)
    c = [(dist(p, pos(play, q, t)), q) for q in play['tracks'] if q[0] == team and q not in exclude and q != pid]
    return min(c)[1]


def _t(shot, a, b):
    return {'from': round(max(0.0, shot_time(shot, a)), 3), 'to': round(min(shot_len(shot), shot_time(shot, b)), 3)}


# ---------- presets ----------
def drop(play, shot, handler, big, **_):
    """PnR vs drop: the gap the big gives (live metres), the space between them, the shot window before he can contest."""
    sh = first(play, 'shot', player=handler)
    g = gather(play, handler, sh['t0'])
    t_read = g - 0.5                                   # half a second before the gather: the read is made here
    h, b = pos(play, handler, t_read), pos(play, big, t_read)
    mid = ((h[0] + b[0]) / 2, (h[1] + b[1]) / 2)
    r = max(0.8, min(1.4, 0.35 * dist(h, b)))
    return [
        {'type': 'defSep', 'a': handler, 'b': big, 'until': sh['t0'], 'color': GOLD, **_t(shot, t_read - 0.8, sh['t0'])},
        {'type': 'openSpace', 'at': [round(mid[0], 2), round(mid[1], 2)], 'r': round(r, 2), 'color': GOLD, **_t(shot, t_read - 0.4, sh['t1'])},
        {'type': 'shotWindow', 'shooter': handler, 't0': round(g, 3), 't1': round(sh['t0'], 3), 'defender': big, **_t(shot, g - 0.2, sh['t1'] + 0.4)},
        {'type': 'ring', 'player': big, 'color': CORAL, 'size': 0.9, 'pulse': False, **_t(shot, t_read, sh['t1'])},
    ]


def blitz(play, shot, handler, trappers, release, **_):
    """PnR vs blitz: the two trappers (one band), the 4 v 3 behind them, the release pass and the space it reaches."""
    p = first(play, 'pass', **{'from': handler})
    t_trap = p['t0'] - 0.45
    land = pos(play, release, p['t1'])
    return [
        {'type': 'groupBand', 'ids': list(trappers), 'color': CORAL, **_t(shot, t_trap - 0.4, p['t1'])},
        {'type': 'ring', 'player': trappers[0], 'color': CORAL, 'size': 0.9, 'pulse': False, **_t(shot, t_trap - 0.4, p['t1'])},
        {'type': 'ring', 'player': trappers[1], 'color': CORAL, 'size': 0.9, 'pulse': False, **_t(shot, t_trap - 0.4, p['t1'])},
        {'type': 'passLane', 'src': handler, 'dst': release, 'color': GOLD, **_t(shot, t_trap, p['t1'] + 0.2)},
        {'type': 'openSpace', 'at': [round(land[0], 2), round(land[1], 2)], 'r': 1.2, 'color': GOLD, **_t(shot, t_trap, p['t1'] + 0.6)},
    ]


def help_(play, shot, driver, helper, open_player, **_):
    """Help defence: who leaves whom (live link helper -> driver), the man he left, the pass that punishes it."""
    p = first(play, 'pass', **{'from': driver, 'to': open_player})
    t_help = p['t0'] - 0.7
    return [
        {'type': 'covLink', 'a': helper, 'b': driver, 'color': CORAL, **_t(shot, t_help - 0.3, p['t0'])},
        {'type': 'ring', 'player': helper, 'color': CORAL, 'size': 0.9, 'pulse': False, **_t(shot, t_help - 0.3, p['t1'])},
        {'type': 'defSep', 'a': open_player, 'b': helper, 'until': p['t1'], 'color': GOLD, **_t(shot, t_help, p['t1'])},
        {'type': 'passLane', 'src': driver, 'dst': open_player, 'color': GOLD, **_t(shot, p['t0'] - 0.35, p['t1'] + 0.2)},
    ]


def _label(label, shot, pt):
    if str(label).lower() in ('false', '0', 'no', 'off'):
        return {'label': False}
    return {'label': True, 'labelYaw': round(camera_yaw(shot, shot_time(shot, pt)), 1)}


def closeout(play, shot, defender, shooter, label=True, **_):
    """Closeout: the defender's real route and distance (LATE if he arrives after the catch) + the shooter's window.
    The distance label (V004) is oriented to the shot camera's yaw at the catch (closeout `labelYaw`, opt-in engine key),
    so it reads upright from the usual Learn cameras; label=false drops it."""
    c = first(play, 'pass', to=shooter)
    nxt = [b for b in play['ball'] if b['type'] in ('shot', 'pass', 'layup') and (b.get('player') == shooter or b.get('from') == shooter) and b['t0'] > c['t1']]
    t_end = nxt[0]['t0'] if nxt else c['t1'] + 1.0
    # arrival = first time the defender is within 1.3 m of the shooter after the pass is thrown
    t, arrive = c['t0'], None
    while t <= t_end + 1.0:
        if dist(pos(play, defender, t), pos(play, shooter, t)) < 1.3:
            arrive = t; break
        t += 1 / 30
    arrive = arrive or t_end
    return [
        {'type': 'closeout', 'id': defender, 't0': round(c['t0'], 3), 't1': round(arrive, 3), **_label(label, shot, c['t1']), **_t(shot, c['t0'] - 0.2, t_end + 0.4)},
        {'type': 'shotWindow', 'shooter': shooter, 't0': round(c['t1'], 3), 't1': round(min(arrive, t_end), 3), 'defender': defender, **_t(shot, c['t1'] - 0.1, t_end + 0.4)},
    ]


def transition(play, shot, defenders, open_player, passer, **_):
    """Transition defence (outnumbered): the tandem as one unit, the man nobody has, the pass they must take away."""
    p = first(play, 'pass', **{'from': passer, 'to': open_player})
    t_read = p['t0'] - 0.6
    return [
        {'type': 'groupBand', 'ids': list(defenders), 'color': BLUE, **_t(shot, t_read - 0.8, p['t1'])},
        {'type': 'ring', 'player': open_player, 'color': GOLD, 'size': 1.0, 'pulse': True, **_t(shot, t_read, p['t1'] + 0.3)},
        {'type': 'defSep', 'a': open_player, 'b': nearest(play, open_player, 'X', t_read), 'until': p['t1'], 'color': GOLD, **_t(shot, t_read, p['t1'])},
        {'type': 'passLane', 'src': passer, 'dst': open_player, 'color': CORAL, **_t(shot, p['t0'] - 0.3, p['t1'] + 0.2)},
    ]


PRESETS = {'drop': drop, 'blitz': blitz, 'help': help_, 'closeout': closeout, 'transition': transition}


def preset(name, play, shot, **roles):
    return PRESETS[name](play, shot, **roles)


# ---------- validation ----------
REFS = ('player', 'a', 'b', 'src', 'dst', 'id', 'shooter', 'defender', 'at', 'user')


def validate(ov, play, shot):
    """errors: unknown players, empty/out-of-shot windows, anchors off the court, overlays that start after the action."""
    err = []
    L = shot_len(shot)
    for i, o in enumerate(ov):
        tag = f"{i}:{o['type']}"
        for k in REFS:
            if isinstance(o.get(k), str) and o[k] not in play['tracks']:
                err.append(f'{tag}: unknown player {o[k]}')
        if isinstance(o.get('dst'), list) and not (abs(o['dst'][0]) <= 7.5 and -0.5 <= o['dst'][1] <= 28.5):
            err.append(f"{tag}: point {o['dst']} off the court")
        for q in list(o.get('ids', [])) + list(o.get('attackers', [])) + list(o.get('defenders', [])):
            if q not in play['tracks']:
                err.append(f'{tag}: unknown player {q}')
        if not (0 <= o['from'] < o['to'] <= L + 1e-6):
            err.append(f"{tag}: window {o['from']}-{o['to']} outside shot 0-{L:.2f} or empty")
        elif o['to'] - o['from'] < 0.6:
            err.append(f"{tag}: on screen only {o['to'] - o['from']:.2f} s (< 0.6 s, unreadable)")
        if isinstance(o.get('at'), list) and not (abs(o['at'][0]) <= 7.5 and -0.5 <= o['at'][1] <= 28.5):
            err.append(f"{tag}: anchor {o['at']} off the court")
        for k in ('t0', 't1'):
            if k in o and not (0 <= o[k] <= play['duration'] + 1e-6):
                err.append(f'{tag}: {k}={o[k]} outside the play')
    return err


def main(argv):
    if len(argv) < 4 or '--out' not in argv:
        print(__doc__); return 2
    src, shot_id, name = argv[1:4]
    out = argv[argv.index('--out') + 1]
    roles = {}
    for a in argv[4:]:
        if '=' in a:
            k, v = a.split('=', 1)
            roles[k] = v.split(',') if ',' in v else v
    props = json.load(open(src))
    E = props['episode']
    shot = next(s for s in E['shots'] if s['id'] == shot_id)
    play = E['plays'][shot['play']]
    if name in PRESETS:
        ov = preset(name, play, shot, **roles)
    else:                                   # V004 viz-lab presets (viz_metrics.OV_PRESETS), same contract
        import viz_metrics
        ov = viz_metrics.OV_PRESETS[name](play, shot, **roles)
    err = validate(ov, play, shot)
    if err:
        print('INVALID:\n  ' + '\n  '.join(err)); return 1
    if '--replace' in argv:
        shot['ov3'] = [o for o in shot.get('ov3', []) if o['type'] in ('marker', 'screen')]
    shot['ov3'] = shot.get('ov3', []) + ov
    json.dump(props, open(out, 'w'))
    print(f'OK {name} on {shot_id}: {len(ov)} overlays ->', out)
    for o in ov:
        print('  ', json.dumps(o))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
