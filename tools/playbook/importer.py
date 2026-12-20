#!/usr/bin/env python3
"""E2A Playbook: importer  existing engine plays  ->  e2a.playbook/v1  (lossless; proven by the round-trip test).

    python3 tools/playbook/importer.py --id hammer --name Hammer template/tactical/plays/hammer-a-skip.json \
        template/tactical/plays/hammer-b-rim.json --out playbook/hammer.playbook.json
    # a play inside an E2A Learn props file:  /tmp/learnreg/props_cur/050.json:spain

Each input play becomes one BRANCH (same roster; the first is the default). Waypoints become explicit timed movement
points (kind inferred: dribble / cut / screen_set / closeout / defend / move), ball events get the playbook vocabulary
(dribble, handoff, ...), 'screen' actions become screens (target, user and angle inferred from the tracks), other body
actions stay as cues, the remaining engine flags (realism, kits, zone, inbound, ...) pass through untouched.
"""
import copy
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
from compiler import waypoints_to_movements, compile_branch, _pos_at  # noqa: E402

CORE = {'id', 'title', 'duration', 'players', 'tracks', 'ball', 'actions', 'claims', 'marks', 'notes', 'playbook'}
COVERAGE_WORDS = [('blitz', 'blitz'), ('trap', 'blitz'), ('drop', 'drop'), ('switch', 'switch'), ('chase', 'chase'),
                  ('trail', 'trail'), ('under', 'under'), ('over', 'over'), ('tags', 'tag'), ('tag ', 'tag'),
                  ('helps', 'help'), ('help', 'help'), ('stays', 'stay'), ('deni', 'deny'), ('overplay', 'overplay'),
                  ('hedge', 'hedge'), ('ice', 'ice'), ('jumps', 'show')]


def load_play(spec):
    """'file.json' (engine play) or 'props.json:playId' (a play inside an E2A Learn props file)."""
    if ':' in spec and not os.path.exists(spec):
        fn, pid = spec.rsplit(':', 1)
        d = json.load(open(fn))
        play = copy.deepcopy(d['episode']['plays'][pid])
        return play, {'props': os.path.basename(fn), 'play': pid}
    rel = os.path.relpath(os.path.abspath(spec), REPO)
    return json.load(open(spec)), {'file': rel if not rel.startswith('..') else os.path.basename(spec)}


def _peak_speed(start, pts):
    prev = start
    best = 0.0
    for p in pts:
        dt = p[0] - prev[0]
        if dt > 1e-6:
            best = max(best, math.hypot(p[1] - prev[1], p[2] - prev[2]) / dt)
        prev = p
    return best


def _infer_kind(pid, team, seg, start_pt, play, screens):
    t0, t1 = seg['t0'], seg['points'][-1][0]
    mid = (t0 + t1) / 2
    if team == 'O':
        for e in play['ball']:
            if e['type'] == 'hold' and e.get('player') == pid and e.get('dribble') and e['from'] - 1e-6 <= mid <= e['to'] + 1e-6:
                return 'dribble'
        for s in screens:
            if s['screener'] == pid and -0.05 <= s['from'] - t1 <= 0.8:
                return 'screen_set'
        return 'cut' if _peak_speed(start_pt, seg['points']) > 3.0 else 'move'
    for a in play.get('actions', {}).get(pid, []):
        if a['type'] in ('closeout', 'blitz') and a.get('from', 0) - 0.3 <= mid <= a.get('to', 0) + 0.3:
            return 'closeout' if a['type'] == 'closeout' else 'trap'
    return 'defend'


def _screens_from_actions(play, kind_hint=None):
    team = {p['id']: p['team'] for p in play['players']}
    screens, cues = [], {}
    for pid, acts in play.get('actions', {}).items():
        for a in acts:
            if a['type'] != 'screen':
                cues.setdefault(pid, []).append(copy.deepcopy(a))
                continue
            face = a.get('face')
            target = face if isinstance(face, str) and team.get(face) == 'X' else None
            eng = {k: v for k, v in a.items() if k not in ('type', 'from', 'to') and not (k == 'face' and target)}
            # user = the attacker who passes closest to the screener while the screen is live
            best, user = 9e9, None
            t = a['from']
            while t <= a['to'] + 1e-9:
                sp = _pos_at(play['tracks'][pid], t)
                for q, tm in team.items():
                    if tm == 'O' and q != pid:
                        qp = _pos_at(play['tracks'][q], t)
                        dd = math.hypot(qp[0] - sp[0], qp[1] - sp[1])
                        if dd < best:
                            best, user = dd, q
                t += 0.05
            ang = None
            if target:
                sp, tp = _pos_at(play['tracks'][pid], a['from']), _pos_at(play['tracks'][target], a['from'])
                ang = round(math.degrees(math.atan2(tp[1] - sp[1], tp[0] - sp[0])), 1)
            holder = any(e['type'] == 'hold' and e.get('player') == user and e['from'] - 0.2 <= a['from'] <= e['to'] + 0.2 for e in play['ball'])
            s = {'screener': pid, 'target': target, 'user': user if best < 2.5 else None, 'from': a['from'], 'to': a['to'],
                 'angle_deg': ang, 'kind': 'ball' if holder else (kind_hint or 'other')}
            if eng:
                s['engine'] = eng
            screens.append(s)
    return screens, cues


def _ball_from_engine(e):
    e = copy.deepcopy(e)
    if e['type'] == 'hold' and e.get('dribble') is True:
        e.pop('dribble')
        e['type'] = 'dribble'
    elif e['type'] == 'pass' and e.get('style') == 'handoff':
        e.pop('style')
        e['type'] = 'handoff'
    elif e['type'] == 'reb':
        e['type'] = 'rebound'
    return e


def _phases(play):
    evs = []
    for e in play['ball']:
        if e['type'] == 'pass':
            evs.append((e['t0'], ('Handoff ' if e.get('style') == 'handoff' else 'Pass ') + f"{e['from']} to {e['to']}"))
        elif e['type'] in ('shot', 'layup'):
            evs.append((e['t0'], f"{'Layup' if e['type'] == 'layup' else 'Shot'} {e['player']}"))
    evs = sorted(x for x in evs if 0.05 < x[0] < play['duration'] - 0.05)
    cuts = [(0.0, 'Set and first action')] + evs
    out = []
    for i, (t, name) in enumerate(cuts):
        end = cuts[i + 1][0] if i + 1 < len(cuts) else play['duration']
        if end - t > 1e-6:
            out.append({'id': f'p{len(out) + 1}', 'name': name, 'from': round(t, 3), 'to': round(end, 3)})
    return out


def _coverages(play):
    """coverage words in the title, attached to the defender the title names (nothing when no defender is named)."""
    import re
    title = play.get('title', '')
    low = title.lower()
    named = [x for x in re.findall(r'\bX[1-5]\b', title)]
    if not named:
        return []
    found = []
    for w, c in COVERAGE_WORDS:
        if w in low and c not in [x['type'] for x in found]:
            found.append({'type': c, 'defender': named[0],
                          'note': f'inferred from the play title ("{w.strip()}"): REVIEW_REQUIRED (coach)'})
    return found


def play_to_branch(play, roster, branch_id, kind_hint=None):
    team = {p['id']: p['team'] for p in play['players']}
    screens, cues = _screens_from_actions(play, kind_hint)
    b = {'id': branch_id, 'play_id': play['id'], 'title': play['title'], 'label': play['title'].split(':', 1)[-1].strip(),
         'duration': play['duration'],
         'roles': {p['id']: p.get('role', '') for p in play['players']},
         'guards': {p['id']: p['guards'] for p in play['players'] if p.get('guards')}}
    extra = {p['id']: {k: v for k, v in p.items() if k not in ('id', 'team', 'role', 'guards')} for p in play['players']}
    extra = {k: v for k, v in extra.items() if v}
    if extra:
        b['player_extra'] = extra
    order = [p['id'] for p in play['players']]
    if order != [p['id'] for p in roster]:
        b['player_order'] = order
    if list(play['tracks']) != [p['id'] for p in roster]:
        b['track_order'] = list(play['tracks'])
    start, mv, fly = {}, {}, []
    for pid, wp in play['tracks'].items():
        s, legs, f = waypoints_to_movements(wp, play['duration'])
        start[pid] = s
        prev = [0, s[0], s[1]]
        for m in legs:
            if m['kind'] == 'move':
                m['kind'] = _infer_kind(pid, team[pid], m, prev, play, screens)
                prev = m['points'][-1]
            else:
                prev = [m['t1'], prev[1], prev[2]]
        if legs:
            mv[pid] = legs
        if f:
            fly.append(pid)
    b['start'] = start
    if fly:
        b['fly'] = fly
    b['movements'] = mv
    b['ball'] = [_ball_from_engine(e) for e in play['ball']]
    b['screens'] = screens
    b['cues'] = cues
    cov = _coverages(play)
    if cov:
        b['coverages'] = cov
    b['phases'] = _phases(play)
    b['marks'] = copy.deepcopy(play.get('marks', {}))
    b['claims'] = copy.deepcopy(play.get('claims', []))
    if 'notes' in play:
        b['notes'] = copy.deepcopy(play['notes'])
    eng = {k: copy.deepcopy(v) for k, v in play.items() if k not in CORE}
    b['engine'] = eng
    return b


def diverge_time(pa, pb_, tol=0.05, step=0.02):
    """first time two compiled branches differ (any player > tol m apart), or None if identical over the shorter one."""
    T = min(pa['duration'], pb_['duration'])
    t = 0.0
    while t <= T + 1e-9:
        for pid in pa['tracks']:
            if pid in pb_['tracks']:
                a, c = _pos_at(pa['tracks'][pid], t), _pos_at(pb_['tracks'][pid], t)
                if math.hypot(a[0] - c[0], a[1] - c[1]) > tol:
                    return round(t, 2)
        t += step
    return None


def import_plays(specs, pb_id, name, branch_ids=None, kind_hint=None, meta=None):
    plays, sources = [], []
    for s in specs:
        p, src = load_play(s) if isinstance(s, str) else (copy.deepcopy(s), {'inline': s.get('id')})
        plays.append(p)
        sources.append(src)
    first = plays[0]
    roster = [{'id': p['id'], 'team': p['team']} for p in first['players']]
    ids = branch_ids or [chr(ord('A') + i) for i in range(len(plays))]
    coords = first.get('coords', {})
    sign = -1 if 'x = -sx' in str(coords.get('coach_to_engine', '')) else 1
    full = first.get('court') == 'full'
    pb = {'schema': 'e2a.playbook/v1', 'id': pb_id, 'name': name,
          'status': 'REVIEW_REQUIRED (coach)',
          'source': {'kind': 'imported', 'plays': sources},
          'court': {'type': 'full' if full else 'half', 'units': 'm', 'frame': 'engine', 'coach_x_sign': sign},
          'format': {'4v4': '4v4', '3v3': '3v3'}.get(first.get('format'), '5v5'),
          'defense': 'zone' if first.get('zone') else 'man',
          'players': roster, 'default_branch': ids[0], 'branches': []}
    if meta:
        pb.update(copy.deepcopy(meta))
    for p, bid in zip(plays, ids):
        if sorted(x['id'] for x in p['players']) != sorted(x['id'] for x in roster):
            raise ValueError(f"{p['id']}: roster differs from {first['id']} (a branch must be the same set)")
        pb['branches'].append(play_to_branch(p, roster, bid, kind_hint))
    base = compile_branch(pb, ids[0])
    for b in pb['branches'][1:]:
        b['diverges_at_measured'] = diverge_time(base, compile_branch(pb, b['id']))
    return pb


# ---------------------------------------------------------------- round trip
def canonical(play):
    p = copy.deepcopy(play)
    p.pop('playbook', None)
    p['players'] = sorted(p['players'], key=lambda q: q['id'])
    p['actions'] = {k: sorted(v, key=lambda a: (a.get('from', 0), a.get('type', ''), json.dumps(a, sort_keys=True)))
                    for k, v in p.get('actions', {}).items() if v}
    p.setdefault('screens', [])
    p.setdefault('claims', [])
    p['tracks'] = {k: [[round(float(x), 9) if not isinstance(x, str) else x for x in w] for w in v] for k, v in p['tracks'].items()}
    return json.loads(json.dumps(p, sort_keys=True))


def roundtrip_diff(original, compiled):
    """[] when the compiled play equals the original (canonical form), else the differing top-level keys."""
    a, b = canonical(original), canonical(compiled)
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('plays', nargs='+')
    ap.add_argument('--id', required=True)
    ap.add_argument('--name', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    pb = import_plays(a.plays, a.id, a.name)
    json.dump(pb, open(a.out, 'w'), indent=1)
    print('wrote', a.out)
    for spec, br in zip(a.plays, pb['branches']):
        orig, _ = load_play(spec)
        d = roundtrip_diff(orig, compile_branch(pb, br['id']))
        print(f"  round trip {br['id']} ({orig['id']}): {'EXACT' if not d else 'DIFF ' + ','.join(d)}")
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
