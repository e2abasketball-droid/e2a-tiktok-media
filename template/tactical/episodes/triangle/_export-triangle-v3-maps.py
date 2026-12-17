#!/usr/bin/env python3
"""EP04 V3: SHARED STATE at the fork + BALL EVENT MAP (owner ball states) for the tri3 plays.
  python3 tactical/episodes/triangle/_export-triangle-v3-maps.py OUT_DIR"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
PL = os.path.join(HERE, '..', '..', 'plays')
out = sys.argv[1] if len(sys.argv) > 1 else '.'
os.makedirs(out, exist_ok=True)


def pos(tr, t):
    if t <= tr[0][0]:
        return tr[0][1:]
    for a, b in zip(tr, tr[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f]
    return tr[-1][1:]


def coach(p):   # engine -> owner frame (x = -engine x)
    return [round(-p[0], 3), round(p[1], 3)]


plays = {k: json.load(open(os.path.join(PL, f'tri3-{k}.json'))) for k in ('stay', 'help', 'back')}
d = plays['stay']
f = d['branch']['fork']
state = {'name': 'EP04 V3 SHARED STATE', 'fork_t': f, 'definition': 'Jordan (O5) has just caught the post entry legally (bounce pass, low side); '
         'identical in the three variants (decision_validate: shared possession state <= 3 mm)', 'frame': 'owner frame: origin baseline centre, +X strong side, rim (0, 1.575)',
         'players': {}, 'ball': {'owner': 'O5', 'state': 'CATCH_TRANSITION -> HELD'}, 'camera': 'Camera D (common decision camera) starts from this frame in all three variants'}
for pl in d['players']:
    tr = d['tracks'][pl['id']]
    p0, p1 = pos(tr, f - 0.04), pos(tr, f + 0.04)
    v = [round(-(p1[0] - p0[0]) / 0.08, 2), round((p1[1] - p0[1]) / 0.08, 2)]
    act = next((a for a in d['actions'][pl['id']] if a['from'] <= f < a['to']), {})
    state['players'][pl['id']] = {'num': pl.get('num'), 'role': pl.get('role'), 'pos': coach(pos(tr, f)), 'vel': v,
                                  'action': {k: v2 for k, v2 in act.items() if k not in ('from', 'to')},
                                  'assignment': ('O' + pl['id'][1]) if pl['id'][0] == 'X' else None}
json.dump(state, open(os.path.join(out, 'E2A_EP04_V3_Shared_State.json'), 'w'), indent=1)
bem = {'name': 'EP04 V3 BALL EVENT MAP', 'states': ['HELD', 'DRIBBLING', 'PASS_IN_FLIGHT', 'CATCH_TRANSITION', 'SHOT_IN_FLIGHT', 'RIM_CONTACT', 'NET_INTERACTION', 'LOOSE_BALL'],
       'note': 'one owner at a time; CATCH_TRANSITION = 0.3 s secure window after contact (secure_catch); graphics are triggered by these events', 'variants': {}}
for k, p in plays.items():
    ev = []
    for e in p['ball']:
        if e['type'] == 'hold':
            ev.append({'t0': e['from'], 't1': e['to'], 'state': 'DRIBBLING' if e.get('dribble') else 'HELD', 'owner': e['player']})
        elif e['type'] == 'pass':
            ev += [{'t': e['t0'], 'event': 'PASS_RELEASE', 'from': e['from'], 'to': e['to'], 'style': e['style']},
                   {'t0': e['t0'], 't1': e['t1'], 'state': 'PASS_IN_FLIGHT', 'lead': bool(e.get('lead'))},
                   {'t': e['t1'], 'event': 'PASS_CATCH', 'by': e['to']},
                   {'t0': e['t1'], 't1': round(e['t1'] + 0.3, 3), 'state': 'CATCH_TRANSITION', 'owner': e['to']}]
        elif e['type'] in ('shot', 'layup'):
            t0, t1 = e.get('t0', e.get('release')), e.get('t1')
            ev += [{'t': t0, 'event': 'SHOT_RELEASE', 'by': e.get('player')}, {'t0': t0, 't1': t1, 'state': 'SHOT_IN_FLIGHT'},
                   {'t': t1, 'event': 'RIM_CONTACT' if not e.get('make', True) else 'MAKE (NET_INTERACTION)'}]
    bem['variants'][k] = {'marks': p['marks'], 'events': ev}
json.dump(bem, open(os.path.join(out, 'E2A_EP04_V3_Ball_Event_Map.json'), 'w'), indent=1)
print('ok', state['players']['O5'], len(bem['variants']))
