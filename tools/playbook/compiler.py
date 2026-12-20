#!/usr/bin/env python3
"""E2A Playbook Engine: compiler  e2a.playbook/v1  ->  existing engine play JSON (template/src/tactical/play.ts).

One playbook = one set (players, roles, start spots) with one or more BRANCHES (the same set, a different offensive or
defensive read). Every branch compiles to ONE engine play that the current pipeline renders unchanged
(Tactical3D / E2ALearn, validated by template/scripts/test-play.mts). Optional: a minimal E2ALearn props file (one shot,
camera from the branch camera hints, ov3 overlays from the branch annotations) for stills.

    python3 tools/playbook/compiler.py playbook/hammer.playbook.json [--branch A] [--out-dir DIR] [--props]

Movements come in two authoring levels (both compile to the engine's timed waypoints [[t, x, y], ...]):
  * high level  {"kind": "cut", "t0": 0.4, "via": [[x, y]], "to": [x, y], "speed": 4.5 | "dur": 1.2, "linear": false}
    timed EXACTLY like template/scripts/build-play.mts (eased rest-to-rest legs, peak speed = `speed`) — ported 1:1;
  * low level   {"kind": "cut", "points": [[t, x, y], ...]}   explicit timed points (what the importer writes: lossless);
  * hold        {"kind": "hold", "t1": t}                     stand still until t (an explicit stop point).
"""
import copy
import json
import math
import os
import sys
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

SCHEMA_ID = 'e2a.playbook/v1'
EASE = 1.5  # peak / average speed of a rest-to-rest cubic run (build-play.mts)

# ball vocabulary: playbook type -> engine type (+ the flag that distinguishes it)
BALL_TO_ENGINE = {'hold': 'hold', 'dribble': 'hold', 'pass': 'pass', 'handoff': 'pass', 'shot': 'shot',
                  'layup': 'layup', 'rebound': 'reb'}

# camera presets -> engine orbit rigs (values taken from the E2A Learn masters' most used rigs)
CAMERA_PRESETS = {
    'overview': {'dist': 18.65, 'pitch': 46, 'yaw': -24, 'fov': 38},
    'broadcast': {'dist': 22.0, 'pitch': 36, 'yaw': 0, 'fov': 38},
    'high': {'dist': 16.5, 'pitch': 58, 'yaw': 0, 'fov': 38},
    'tight': {'dist': 14.6, 'pitch': 42, 'yaw': 0, 'fov': 38},
    'baseline': {'dist': 15.0, 'pitch': 30, 'yaw': 180, 'fov': 40},
    'wing': {'dist': 16.0, 'pitch': 40, 'yaw': -45, 'fov': 38},
}


class PlaybookError(ValueError):
    pass


def js_fixed3(v):
    """+v.toFixed(3) in JavaScript (round half away from zero on the exact binary value)."""
    return float(Decimal(v).quantize(Decimal('0.001'), rounding=ROUND_HALF_UP))


def _inv_smooth(y):
    y = min(1.0, max(0.0, y))
    return 0.5 - math.sin(math.asin(1 - 2 * y) / 3)


def build_track(pid, start, movements, duration, fly=False, ctx=''):
    """Timed waypoints for one player (port of build-play.mts buildTracks + explicit points/holds)."""
    wp = [[0, start[0], start[1]] + (['fly'] if fly else [])]
    t = 0.0
    pos = [start[0], start[1]]
    for m in movements:
        kind = m.get('kind', 'move')
        if kind == 'hold' or 'until' in m:
            until = m.get('t1', m.get('until'))
            if until is None or until < t - 1e-9:
                raise PlaybookError(f'{ctx}/{pid}: hold until {until} < {t}')
            t = until
            wp.append([until, pos[0], pos[1]])
            continue
        if 'points' in m:
            t0 = m.get('t0', t)
            if t0 < t - 1e-9:
                raise PlaybookError(f'{ctx}/{pid}: movement at {t0} starts before the previous one ends ({t})')
            if t0 > t + 1e-9:
                wp.append([t0, pos[0], pos[1]])
            last = t0
            for p in m['points']:
                if p[0] < last - 1e-9:
                    raise PlaybookError(f'{ctx}/{pid}: points not in time order at {p[0]}')
                wp.append(list(p))
                last = p[0]
            t = last
            pos = [m['points'][-1][1], m['points'][-1][2]]
            continue
        at = m.get('t0', m.get('at'))
        start_t = t + float(at) if isinstance(at, str) else (t if at is None else at)
        if start_t < t - 1e-9:
            raise PlaybookError(f'{ctx}/{pid}: leg at {start_t} starts before the previous one ends ({t})')
        if start_t > t:
            wp.append([js_fixed3(start_t), pos[0], pos[1]])
        pts = list(m.get('via') or []) + ([m['to']] if m.get('to') else [])
        if not pts:
            raise PlaybookError(f'{ctx}/{pid}: movement without points')
        seg = [pos] + pts
        lens = [math.hypot(q[0] - seg[i][0], q[1] - seg[i][1]) for i, q in enumerate(seg[1:])]
        total = sum(lens)
        if total <= 0:
            raise PlaybookError(f'{ctx}/{pid}: zero-length movement at {start_t}')
        dur = m['dur'] if m.get('dur') is not None else max(total * EASE / m.get('speed', 4), math.sqrt(6 * total / 14))
        acc = 0.0
        for i, q in enumerate(pts):
            acc += lens[i]
            u = acc / total if m.get('linear') else _inv_smooth(acc / total)
            wp.append([js_fixed3(start_t + dur * u), js_fixed3(q[0]), js_fixed3(q[1])])
        t = start_t + dur
        pos = list(pts[-1])
    if t < duration:
        wp.append([duration, pos[0], pos[1]])
    elif t > duration + 1e-9:
        raise PlaybookError(f'{ctx}/{pid}: moves until {t:.2f} s, after the play ends ({duration})')
    return wp


# ---------------------------------------------------------------- branch resolution (inherits / diverge_at)
def _end_time(m):
    if m.get('kind') == 'hold' or 'until' in m:
        return m.get('t1', m.get('until'))
    if 'points' in m:
        return m['points'][-1][0]
    return None  # high level: computed on compile


def _ball_end(e):
    return e.get('to', e.get('t1', 0)) if e.get('type') in ('hold', 'dribble') else e.get('t1', 0)


def resolve_branch(pb, branch_id):
    """Return a FLAT branch (no inheritance). A branch with "inherits": B and "diverge_at": T keeps B's set up to T:
    every movement / ball event / screen / cue of B that ENDS by T, then its own (which must start at or after T for the
    players and events it overrides). Players the branch does not mention keep ALL of B's movements."""
    by_id = {b['id']: b for b in pb['branches']}
    if branch_id not in by_id:
        raise PlaybookError(f"{pb.get('id')}: no branch {branch_id}")
    b = by_id[branch_id]
    if not b.get('inherits'):
        return copy.deepcopy(b)
    seen = {branch_id}
    base_id = b['inherits']
    if base_id in seen or base_id not in by_id:
        raise PlaybookError(f"{pb.get('id')}/{branch_id}: bad inherits {base_id}")
    base = resolve_branch(pb, base_id)
    T = b.get('diverge_at')
    if T is None:
        raise PlaybookError(f"{pb.get('id')}/{branch_id}: inherits needs diverge_at")
    out = copy.deepcopy(base)
    for k, v in b.items():
        if k not in ('diverge_player', 'movements', 'ball', 'screens', 'cues', 'start', 'marks', 'phases', 'claims', 'annotations', 'camera', 'inherits'):
            out[k] = copy.deepcopy(v)
    out['inherits'] = base_id
    out['start'] = {**base.get('start', {}), **b.get('start', {})}
    # movements: per player, base legs that end by T (high-level legs of the base are pre-compiled to points first)
    mv = {}
    for pid, legs in base.get('movements', {}).items():
        mv[pid] = legs
    if b.get('movements'):
        flat = _points_view(base, pb)
        for pid, legs in b['movements'].items():
            Tp = b.get('diverge_player', {}).get(pid, T)
            keep = [m for m in flat.get(pid, []) if (_end_time(m) or 0) <= Tp + 1e-9]
            mv[pid] = keep + copy.deepcopy(legs)
    out['movements'] = mv
    keep_ball = [e for e in base.get('ball', []) if _ball_end(e) <= T + 1e-9]
    out['ball'] = keep_ball + copy.deepcopy(b.get('ball', [])) if 'ball' in b else base.get('ball', [])
    if 'screens' in b:
        out['screens'] = [s for s in base.get('screens', []) if s['to'] <= T + 1e-9] + copy.deepcopy(b['screens'])
    if 'cues' in b:
        cues = copy.deepcopy(base.get('cues', {}))
        for pid, acts in b['cues'].items():  # a player the branch re-cues keeps only the base cues that end by T
            kept = []
            for a in cues.get(pid, []):  # cues that end by T stay; a cue running across T is cut at T
                if a.get('to', a.get('from', 0)) <= T + 1e-9:
                    kept.append(a)
                elif a.get('from', 0) < T - 1e-9 and 'to' in a:
                    kept.append({**a, 'to': T})
            cues[pid] = kept + copy.deepcopy(acts)
        out['cues'] = cues
    out['marks'] = {**{k: v for k, v in base.get('marks', {}).items() if v <= T + 1e-9}, **b.get('marks', {})}
    for k in ('phases', 'claims', 'annotations', 'camera'):
        if k in b:
            if k == 'phases':
                out[k] = [p for p in base.get(k, []) if p['to'] <= T + 1e-9] + copy.deepcopy(b[k])
            elif k == 'claims':
                bm = out['marks']
                out[k] = [c for c in base.get(k, []) if _claim_time(c, bm) is not None and _claim_time(c, bm) <= T + 1e-9] + copy.deepcopy(b[k])
            else:
                out[k] = copy.deepcopy(b[k])
    return out


def _claim_time(c, marks):
    at = c.get('at', c.get('event'))
    if c.get('type') == 'order':
        ts = [marks.get(m) for m in c.get('marks', [])]
        return None if None in ts else max(ts)
    return at if isinstance(at, (int, float)) else marks.get(at)


def _points_view(branch, pb):
    """the branch's movements with every high-level leg expanded to explicit points (exact compile timing)."""
    dur = branch['duration']
    out = {}
    for p in pb['players']:
        pid = p['id']
        legs = branch.get('movements', {}).get(pid, [])
        if pid not in branch.get('start', {}):
            raise PlaybookError(f"{pb['id']}/{branch['id']}: no start spot for {pid}")
        start = branch['start'][pid]
        wp = build_track(pid, start, legs, dur, ctx=pb['id'])
        out[pid] = waypoints_to_movements(wp, dur, branch, pid)[1]
    return out


# ---------------------------------------------------------------- waypoints <-> movements (lossless)
def _same(p, q):
    return abs(p[1] - q[1]) < 1e-6 and abs(p[2] - q[2]) < 1e-6


def waypoints_to_movements(wp, duration, branch=None, pid=None):
    """engine waypoints -> (start, movements, fly). Exact inverse of build_track for explicit points / holds."""
    start = [wp[0][1], wp[0][2]]
    fly = len(wp[0]) > 3 and wp[0][3] == 'fly'
    mv = []
    i = 1
    while i < len(wp):
        if _same(wp[i], wp[i - 1]):
            mv.append({'kind': 'hold', 't1': wp[i][0]})
            i += 1
            continue
        j = i
        pts = []
        while j < len(wp) and not _same(wp[j], wp[j - 1]):
            pts.append([wp[j][0], wp[j][1], wp[j][2]])
            j += 1
        mv.append({'kind': 'move', 't0': wp[i - 1][0], 'points': pts})
        i = j
    return start, mv, fly


# ---------------------------------------------------------------- compile
def _ball_to_engine(e):
    e = copy.deepcopy(e)
    ty = e.pop('type')
    eng = {'type': BALL_TO_ENGINE[ty]}
    if ty == 'dribble':
        e['dribble'] = True
    if ty == 'handoff':
        e['style'] = 'handoff'
    eng.update(e)
    return eng


def _screen_to_action(s):
    a = {'type': 'screen', 'from': s['from'], 'to': s['to']}
    eng = s.get('engine', {})
    if s.get('target') is not None and 'face' not in eng:
        a['face'] = s['target']
    a.update(eng)
    return a


def compile_branch(pb, branch_id=None):
    """playbook + branch id -> engine play dict (template/src/tactical/play.ts Play + the optional engine flags)."""
    branch_id = branch_id or pb.get('default_branch') or pb['branches'][0]['id']
    b = resolve_branch(pb, branch_id)
    ctx = f"{pb['id']}/{branch_id}"
    dur = b['duration']
    play = {'id': b.get('play_id') or f"pb-{pb['id']}-{branch_id}".lower(),
            'title': b.get('title') or f"{pb['name']} — {b.get('label', branch_id)}",
            'duration': dur}
    roles = b.get('roles', {})
    guards = b.get('guards', {})
    extra = b.get('player_extra', {})
    players = []
    for p in pb['players']:
        q = {'id': p['id'], 'team': p['team'], 'role': roles.get(p['id'], p.get('role', ''))}
        if p['team'] == 'X' and guards.get(p['id']):
            q['guards'] = guards[p['id']]
        q.update(extra.get(p['id'], {}))
        players.append(q)
    order = b.get('player_order')
    if order:
        players.sort(key=lambda q: order.index(q['id']) if q['id'] in order else 99)
    play['players'] = players
    fly = set(b.get('fly', []))
    tracks = {}
    for p in pb['players']:
        pid = p['id']
        if pid not in b.get('start', {}):
            raise PlaybookError(f'{ctx}: no start spot for {pid}')
        tracks[pid] = build_track(pid, b['start'][pid], b.get('movements', {}).get(pid, []), dur, pid in fly, ctx)
    torder = b.get('track_order')
    if torder:
        tracks = {k: tracks[k] for k in torder if k in tracks} | {k: v for k, v in tracks.items() if k not in torder}
    play['tracks'] = tracks
    play['ball'] = [_ball_to_engine(e) for e in b.get('ball', [])]
    actions = {pid: copy.deepcopy(a) for pid, a in b.get('cues', {}).items()}
    for s in b.get('screens', []):
        actions.setdefault(s['screener'], []).append(_screen_to_action(s))
    for pid in actions:
        actions[pid].sort(key=lambda a: (a.get('from', 0), a.get('type', '')))
    play['actions'] = actions
    play['claims'] = copy.deepcopy(b.get('claims', []))
    play['marks'] = copy.deepcopy(b['marks']) if 'marks' in b else {'start': 0, 'end': dur}
    if b.get('notes') is not None:
        play['notes'] = copy.deepcopy(b['notes'])
    eng = copy.deepcopy(b.get('engine', {}))
    play['screens'] = eng.pop('screens', [])
    play.update(eng)
    play['playbook'] = {'schema': SCHEMA_ID, 'id': pb['id'], 'branch': branch_id, 'status': pb.get('status', '')}
    return play


def compile_all(pb):
    return {b['id']: compile_branch(pb, b['id']) for b in pb['branches']}


# ---------------------------------------------------------------- props (camera hints + annotations -> one E2ALearn shot)
def _pos_at(track, t):
    if t <= track[0][0]:
        return track[0][1], track[0][2]
    for a, c in zip(track, track[1:]):
        if c[0] >= t:
            u = (t - a[0]) / max(1e-9, c[0] - a[0])
            return a[1] + (c[1] - a[1]) * u, a[2] + (c[2] - a[2]) * u
    return track[-1][1], track[-1][2]


def camera_keys(branch, play):
    hints = branch.get('camera') or [{'t': 0, 'preset': 'overview'}]
    keys = []
    for h in hints:
        rig = dict(CAMERA_PRESETS[h.get('preset', 'overview')])
        tgt = h.get('target', [0.0, 6.5])
        if isinstance(tgt, str):
            tgt = list(_pos_at(play['tracks'][tgt], h.get('t', 0)))
        for k in ('dist', 'pitch', 'yaw', 'fov'):
            if k in h:
                rig[k] = h[k]
        keys.append({'at': h.get('t', 0), 'rig': {'type': 'orbit', 'target': [round(tgt[0], 3), round(tgt[1], 3), 0.6], **rig}, 'ease': 'inOut'})
    if keys[-1]['at'] < play['duration']:
        keys.append({**copy.deepcopy(keys[-1]), 'at': play['duration'], 'ease': 'linear'})
    return keys


def annotations_to_ov3(branch, play):
    """branch annotations (play time; ov3 types, or {"type": "preset", "name": "drop", "roles": {...}}) -> ov3 list."""
    from pb_annotations import to_ov3  # noqa: E402  (local module)
    return to_ov3(branch.get('annotations', []), play)


def compile_props(pb, branch_id=None, markers=True, voice=None):
    """A minimal E2ALearn / Tactical3D props file: one shot over the whole compiled play (identity remap)."""
    branch_id = branch_id or pb.get('default_branch') or pb['branches'][0]['id']
    b = resolve_branch(pb, branch_id)
    play = compile_branch(pb, branch_id)
    dur = play['duration']
    ov3 = []
    if markers:
        ov3 += [{'type': 'marker', 'player': p['id'], 'from': 0.0, 'to': dur} for p in play['players']]
    ov3 += annotations_to_ov3(b, play)
    shot = {'id': f'pb-{branch_id}', 'name': f"{pb['id']}-{branch_id}", 'at': 0.0, 'play': play['id'],
            'remap': [[0.0, 0.0], [dur, dur]], 'camera': camera_keys(b, play), 'ov3': ov3}
    ep = {'id': f"playbook-{pb['id']}-{branch_id}".lower(), 'title': f"E2A Playbook — {pb['name']} ({branch_id})", 'fps': 30,
          'tail': 0.5, 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33', 'noSubtitles': True,
          'words': [{'text': '', 'start': 0.0, 'end': dur}],  # no narration: one empty word sets the length (Tactical3D)
          'shots': [shot], 'plays': {play['id']: play}}
    if voice:  # Tactical3D always plays ep.voice: pass a (silent) audio file under the public dir for stills/renders
        ep['voice'] = voice
    return {'episode': ep, 'learn': []}


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('playbook')
    ap.add_argument('--branch')
    ap.add_argument('--out-dir', default=None)
    ap.add_argument('--props', action='store_true', help='also write <play>.props.json (E2ALearn, one shot)')
    ap.add_argument('--voice', default=None, help='audio file (public dir) for the props, e.g. a silent wav')
    a = ap.parse_args(argv)
    from schema import validate_playbook  # noqa: E402
    pb = json.load(open(a.playbook))
    errs = validate_playbook(pb)
    if errs:
        print('\n'.join('INVALID  ' + e for e in errs))
        return 1
    out = a.out_dir or os.path.join(os.path.dirname(os.path.abspath(a.playbook)), 'compiled')
    os.makedirs(out, exist_ok=True)
    for bid in ([a.branch] if a.branch else [b['id'] for b in pb['branches']]):
        play = compile_branch(pb, bid)
        fn = os.path.join(out, play['id'] + '.json')
        json.dump(play, open(fn, 'w'), indent=1)
        print('wrote', fn)
        if a.props:
            fp = os.path.join(out, play['id'] + '.props.json')
            json.dump(compile_props(pb, bid, voice=a.voice), open(fp, 'w'), indent=1)
            print('wrote', fp)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
