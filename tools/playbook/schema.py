#!/usr/bin/env python3
"""E2A Playbook: JSON Schema of "e2a.playbook/v1" + semantic checks (who/when/where), used by every tool.

    python3 tools/playbook/schema.py playbook/*.playbook.json        # validate (exit 1 on any error)
    python3 tools/playbook/schema.py --dump tools/playbook/playbook.schema.json

validate_playbook(pb) -> [error strings]  (empty = valid). Checks: JSON Schema (structure, enums), unique ids, the
default branch, inheritance (exists, no cycle, diverge_at inside the play), every player has a start spot, movement
timing (monotonic, inside the play, in bounds), ball events (known players, the ball always with the offense unless an
interception, t0 < t1, in order, no gaps or overlaps > 0.05 s), screens (screener on offense, target on defense, user on
offense, from < to), phases (ordered, inside the play), marks inside the play, camera presets, annotations (engine ov3
types or presets, windows inside the play) and that the branch COMPILES.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

PT = {'type': 'array', 'items': {'type': 'number'}, 'minItems': 2, 'maxItems': 2}
TPT = {'type': 'array', 'items': {'type': 'number'}, 'minItems': 3, 'maxItems': 3}
MOVE_KINDS = ['move', 'cut', 'dribble', 'screen_set', 'roll', 'pop', 'slip', 'curl', 'fade', 'flare', 'backdoor', 'lift',
              'drift', 'relocate', 'sprint', 'jog', 'shuffle', 'defend', 'help', 'recover', 'closeout', 'chase', 'switch',
              'trap', 'drop', 'hedge', 'rotate', 'hold']
COVERAGES = ['man', 'drop', 'blitz', 'hedge', 'switch', 'ice', 'chase', 'over', 'under', 'trail', 'top_lock', 'deny',
             'help', 'tag', 'stay', 'closeout', 'rotate', 'zone', 'show', 'stunt', 'scram', 'overplay', 'other']
SCREEN_KINDS = ['ball', 'down', 'pin_down', 'back', 'flare', 'cross', 'stagger', 'elevator', 'hammer', 'ram', 'ghost',
                'spain_back', 'handoff', 'flex', 'up', 'other']

MOVEMENT = {'type': 'object', 'required': ['kind'], 'properties': {
    'kind': {'enum': MOVE_KINDS},
    't0': {'type': ['number', 'string']}, 't1': {'type': 'number'},
    'to': PT, 'via': {'type': 'array', 'items': PT}, 'speed': {'type': 'number', 'exclusiveMinimum': 0, 'maximum': 9},
    'dur': {'type': 'number', 'exclusiveMinimum': 0}, 'linear': {'type': 'boolean'},
    'points': {'type': 'array', 'items': TPT, 'minItems': 1}, 'curve': {'enum': ['smooth', 'linear']},
    'note': {'type': 'string'}}, 'additionalProperties': False}

BALL = {'type': 'object', 'required': ['type'], 'properties': {
    'type': {'enum': ['hold', 'dribble', 'pass', 'handoff', 'shot', 'layup', 'rebound']},
    'player': {'type': 'string'}, 'from': {'type': ['string', 'number']}, 'to': {'type': ['string', 'number']},
    't0': {'type': 'number'}, 't1': {'type': 'number'}}, 'additionalProperties': True}

SCREEN = {'type': 'object', 'required': ['screener', 'from', 'to'], 'properties': {
    'screener': {'type': 'string'}, 'target': {'type': ['string', 'null']}, 'user': {'type': ['string', 'null']},
    'from': {'type': 'number'}, 'to': {'type': 'number'}, 'angle_deg': {'type': ['number', 'null']},
    'kind': {'enum': SCREEN_KINDS}, 'engine': {'type': 'object'}}, 'additionalProperties': False}

BRANCH = {'type': 'object', 'required': ['id', 'duration'], 'properties': {
    'id': {'type': 'string', 'pattern': '^[A-Za-z0-9_-]+$'},
    'label': {'type': 'string'}, 'title': {'type': 'string'}, 'play_id': {'type': 'string', 'pattern': '^[a-z0-9-]+$'},
    'read': {'type': 'object', 'properties': {'by': {'enum': ['offense', 'defense']}, 'cue': {'type': 'string'},
                                              'answer': {'type': 'string'}}, 'additionalProperties': False},
    'inherits': {'type': ['string', 'null']}, 'diverge_at': {'type': ['number', 'null']},
    'diverge_player': {'type': 'object', 'additionalProperties': {'type': 'number'}},
    'diverges_at_measured': {'type': ['number', 'null']},
    'duration': {'type': 'number', 'exclusiveMinimum': 0, 'maximum': 60},
    'roles': {'type': 'object', 'additionalProperties': {'type': 'string'}},
    'guards': {'type': 'object', 'additionalProperties': {'type': 'string'}},
    'player_extra': {'type': 'object'}, 'player_order': {'type': 'array'}, 'track_order': {'type': 'array'},
    'fly': {'type': 'array', 'items': {'type': 'string'}},
    'start': {'type': 'object', 'additionalProperties': PT},
    'movements': {'type': 'object', 'additionalProperties': {'type': 'array', 'items': MOVEMENT}},
    'ball': {'type': 'array', 'items': BALL},
    'screens': {'type': 'array', 'items': SCREEN},
    'cues': {'type': 'object', 'additionalProperties': {'type': 'array', 'items': {'type': 'object', 'required': ['type']}}},
    'coverages': {'type': 'array', 'items': {'type': 'object', 'required': ['type', 'defender'], 'properties': {
        'type': {'enum': COVERAGES}, 'defender': {'type': 'string'}, 'vs': {'type': ['string', 'null']},
        'from': {'type': 'number'}, 'to': {'type': 'number'}, 'note': {'type': 'string'}}, 'additionalProperties': False}},
    'phases': {'type': 'array', 'items': {'type': 'object', 'required': ['id', 'name', 'from', 'to'], 'properties': {
        'id': {'type': 'string'}, 'name': {'type': 'string'}, 'from': {'type': 'number'}, 'to': {'type': 'number'},
        'description': {'type': 'string'}}, 'additionalProperties': False}},
    'marks': {'type': 'object', 'additionalProperties': {'type': 'number'}},
    'claims': {'type': 'array', 'items': {'type': 'object', 'required': ['type', 'says']}},
    'camera': {'type': 'array', 'items': {'type': 'object', 'required': ['preset'], 'properties': {
        't': {'type': 'number', 'minimum': 0}, 'preset': {'enum': ['overview', 'broadcast', 'high', 'tight', 'baseline', 'wing']},
        'target': {'type': ['array', 'string']}, 'dist': {'type': 'number'}, 'pitch': {'type': 'number'},
        'yaw': {'type': 'number'}, 'fov': {'type': 'number'}}, 'additionalProperties': False}},
    'annotations': {'type': 'array', 'items': {'type': 'object', 'required': ['type']}},
    'notes': {'type': 'array', 'items': {'type': 'string'}},
    'engine': {'type': 'object'}}, 'additionalProperties': False}

SCHEMA = {
    '$schema': 'https://json-schema.org/draft/2020-12/schema',
    '$id': 'e2a.playbook/v1',
    'title': 'E2A Playbook v1 (one set, its branches/reads; compiles to the E2A tactical engine play format)',
    'type': 'object',
    'required': ['schema', 'id', 'name', 'status', 'court', 'players', 'branches'],
    'properties': {
        'schema': {'const': 'e2a.playbook/v1'},
        'id': {'type': 'string', 'pattern': '^[a-z0-9-]+$'},
        'name': {'type': 'string', 'minLength': 1},
        'family': {'type': 'string'}, 'concepts': {'type': 'array', 'items': {'type': 'string'}},
        'level': {'enum': ['Beginner', 'Foundation', 'Intermediate', 'Advanced']},
        'summary': {'type': 'string'},
        'status': {'type': 'string', 'minLength': 1},
        'review_notes': {'type': 'array', 'items': {'type': 'string'}},
        'source': {'type': 'object'},
        'court': {'type': 'object', 'required': ['type', 'units'], 'properties': {
            'type': {'enum': ['half', 'full']}, 'units': {'const': 'm'}, 'frame': {'const': 'engine'},
            'coach_x_sign': {'enum': [1, -1]}}, 'additionalProperties': False},
        'format': {'enum': ['5v5', '4v4', '3v3']},
        'defense': {'enum': ['man', 'zone', 'mixed']},
        'players': {'type': 'array', 'minItems': 2, 'items': {'type': 'object', 'required': ['id', 'team'], 'properties': {
            'id': {'type': 'string', 'pattern': '^[OX][0-9]$'}, 'team': {'enum': ['O', 'X']}, 'role': {'type': 'string'},
            'position': {'type': 'string'}}, 'additionalProperties': False}},
        'default_branch': {'type': 'string'},
        'branches': {'type': 'array', 'minItems': 1, 'items': BRANCH},
        'meta': {'type': 'object'},
    },
    'additionalProperties': False,
}


def _ball_window(e):
    if e['type'] in ('hold', 'dribble'):
        return e.get('from'), e.get('to')
    return e.get('t0'), e.get('t1')


def validate_branch_semantics(pb, b, err):
    from compiler import resolve_branch, compile_branch, PlaybookError  # noqa: E402
    tag = f"{pb.get('id')}/{b['id']}"
    team = {p['id']: p['team'] for p in pb['players']}
    try:
        f = resolve_branch(pb, b['id'])
    except PlaybookError as e:
        err.append(str(e))
        return
    dur = f['duration']
    full = pb['court']['type'] == 'full'
    ymax = 28.0 if full else 14.0
    for pid in team:
        if pid not in f.get('start', {}):
            err.append(f'{tag}: no start spot for {pid}')
    for pid in f.get('start', {}):
        if pid not in team:
            err.append(f'{tag}: start spot for unknown player {pid}')
    inbound = f.get('engine', {}).get('inbound')
    for pid, (x, y) in f.get('start', {}).items():
        if abs(x) > 7.5 or y > ymax + 1.6 or y < (-1.6 if inbound else 0.0):
            err.append(f'{tag}: {pid} starts out of bounds ({x}, {y})')
    for pid, legs in f.get('movements', {}).items():
        if pid not in team:
            err.append(f'{tag}: movements for unknown player {pid}')
            continue
        last = 0.0
        for k, m in enumerate(legs):
            t0 = m.get('t0')
            if isinstance(t0, (int, float)) and t0 < last - 1e-6:
                err.append(f'{tag}: {pid} movement {k} starts at {t0} before the previous one ends ({last})')
            for p in m.get('points', []):
                if p[0] < last - 1e-6:
                    err.append(f'{tag}: {pid} movement {k}: time goes backwards at {p[0]}')
                if p[0] > dur + 1e-6:
                    err.append(f'{tag}: {pid} movement {k}: point at {p[0]} after the play ends ({dur})')
                last = max(last, p[0])
                if abs(p[1]) > 7.5 or p[2] > ymax + 1.6 or p[2] < -1.6:
                    err.append(f'{tag}: {pid} movement {k}: point ({p[1]}, {p[2]}) off the court')
            for q in (m.get('via') or []) + ([m['to']] if m.get('to') else []):
                if abs(q[0]) > 7.5 or q[1] > ymax + 1.6 or q[1] < -1.6:
                    err.append(f'{tag}: {pid} movement {k}: point {q} off the court')
            if m.get('kind') == 'hold':
                if m.get('t1') is None:
                    err.append(f'{tag}: {pid} hold {k} without t1')
                else:
                    last = max(last, m['t1'])
            elif 'points' not in m and not (m.get('to') or m.get('via')):
                err.append(f'{tag}: {pid} movement {k} has no points / to / via')
    prev_end = None
    for k, e in enumerate(f.get('ball', [])):
        ty = e['type']
        a, z = _ball_window(e)
        if not isinstance(a, (int, float)) or not isinstance(z, (int, float)):
            err.append(f'{tag}: ball {k} ({ty}) without a numeric time window')
            continue
        if z < a - 1e-9 or (ty not in ('hold', 'dribble') and z <= a):
            err.append(f'{tag}: ball {k} ({ty}) ends before it starts ({a} -> {z})')
        if a < -1e-9 or z > dur + 1e-6:
            err.append(f'{tag}: ball {k} ({ty}) {a}-{z} outside the play (0-{dur})')
        if prev_end is not None and abs(a - prev_end) > 0.05 and not e.get('rebound') and ty != 'rebound':
            err.append(f'{tag}: ball {k} ({ty}) starts at {a}, previous ends at {prev_end} (gap/overlap)')
        prev_end = z
        if ty in ('pass', 'handoff'):
            if e.get('from') not in team or e.get('to') not in team:
                err.append(f'{tag}: ball {k} pass with unknown player {e.get("from")}->{e.get("to")}')
            elif e['from'] == e['to']:
                err.append(f'{tag}: ball {k} pass to himself ({e["from"]})')
            elif team[e['to']] != 'O' and not e.get('intercept'):
                err.append(f'{tag}: ball {k} pass to a defender ({e["to"]}) without intercept')
        else:
            pl = e.get('player')
            if pl not in team:
                err.append(f'{tag}: ball {k} ({ty}) unknown player {pl}')
            elif team[pl] != 'O' and ty in ('dribble', 'shot', 'layup') and not f.get('engine', {}).get('turnover'):
                err.append(f'{tag}: ball {k} ({ty}) by a defender {pl}')
    for k, s in enumerate(f.get('screens', [])):
        if team.get(s['screener']) != 'O':
            err.append(f'{tag}: screen {k}: screener {s["screener"]} is not an attacker')
        if s.get('target') is not None and team.get(s['target']) != 'X':
            err.append(f'{tag}: screen {k}: target {s["target"]} is not a defender')
        if s.get('user') is not None and team.get(s['user']) != 'O':
            err.append(f'{tag}: screen {k}: user {s["user"]} is not an attacker')
        if not (0 <= s['from'] < s['to'] <= dur + 1e-6):
            err.append(f'{tag}: screen {k}: window {s["from"]}-{s["to"]} outside the play')
    for k, c in enumerate(f.get('coverages', [])):
        if team.get(c['defender']) != 'X':
            err.append(f'{tag}: coverage {k}: {c["defender"]} is not a defender')
    last = -1
    for ph in f.get('phases', []):
        if not (0 <= ph['from'] < ph['to'] <= dur + 1e-6):
            err.append(f'{tag}: phase {ph["id"]} {ph["from"]}-{ph["to"]} outside the play or empty')
        if ph['from'] < last - 1e-6:
            err.append(f'{tag}: phase {ph["id"]} overlaps the previous one')
        last = ph['to']
    for name, t in f.get('marks', {}).items():
        if not (-1e-9 <= t <= dur + 1e-6):
            err.append(f'{tag}: mark {name}={t} outside the play')
    for c in f.get('camera', []):
        if c.get('t', 0) > dur + 1e-6:
            err.append(f'{tag}: camera hint at {c.get("t")} after the play ends')
    if b.get('inherits') and b.get('diverge_at') is not None and not (0 < b['diverge_at'] < dur):
        err.append(f'{tag}: diverge_at {b["diverge_at"]} outside the play')
    if err:
        return
    try:
        play = compile_branch(pb, b['id'])
    except (PlaybookError, KeyError, ValueError, IndexError, TypeError) as e:
        err.append(f'{tag}: does not compile: {e}')
        return
    from pb_annotations import check  # noqa: E402
    err += [f'{tag}: {e}' for e in check(f.get('annotations', []), play)]


def validate_playbook(pb):
    err = []
    try:
        import jsonschema
        v = jsonschema.Draft202012Validator(SCHEMA)
        for e in sorted(v.iter_errors(pb), key=lambda e: list(e.path)):
            err.append(f"schema: {'/'.join(map(str, e.path)) or '(root)'}: {e.message[:200]}")
    except ImportError:  # minimal structural fallback
        for k in SCHEMA['required']:
            if k not in pb:
                err.append(f'schema: missing {k}')
    if err:
        return err
    ids = [p['id'] for p in pb['players']]
    if len(set(ids)) != len(ids):
        err.append('duplicate player ids')
    for p in pb['players']:
        if p['id'][0] != p['team']:
            err.append(f"player {p['id']} team {p['team']} does not match its id")
    bids = [b['id'] for b in pb['branches']]
    if len(set(bids)) != len(bids):
        err.append('duplicate branch ids')
    if pb.get('default_branch') and pb['default_branch'] not in bids:
        err.append(f"default_branch {pb['default_branch']} is not a branch")
    pids = [b.get('play_id') for b in pb['branches'] if b.get('play_id')]
    if len(set(pids)) != len(pids):
        err.append('duplicate play_id across branches')
    for b in pb['branches']:
        seen, cur = {b['id']}, b
        while cur.get('inherits'):
            nxt = next((x for x in pb['branches'] if x['id'] == cur['inherits']), None)
            if nxt is None:
                err.append(f"branch {b['id']}: inherits unknown branch {cur['inherits']}")
                break
            if nxt['id'] in seen:
                err.append(f"branch {b['id']}: inheritance cycle")
                break
            seen.add(nxt['id'])
            cur = nxt
    if 'REVIEW_REQUIRED' not in pb['status'] and 'APPROVED' not in pb['status']:
        err.append('status must say REVIEW_REQUIRED (coach) unless an owner/coach approval is recorded')
    if err:
        return err
    for b in pb['branches']:
        validate_branch_semantics(pb, b, err)
    return err


def main(argv):
    if argv[:1] == ['--dump']:
        json.dump(SCHEMA, open(argv[1], 'w'), indent=1)
        print('wrote', argv[1])
        return 0
    bad = 0
    for fn in argv:
        errs = validate_playbook(json.load(open(fn)))
        print(('INVALID ' if errs else 'VALID   ') + fn + (f' ({len(errs)} errors)' if errs else ''))
        for e in errs[:30]:
            print('   -', e)
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
