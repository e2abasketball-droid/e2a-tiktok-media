#!/usr/bin/env python3
"""E2A Playbook: 2D half-court diagram (SVG) of every branch, drawn by the shared E2A Learn renderer
docs/e2a-learn/pilot-resources/court_svg.py (imported, not modified).

    python3 tools/playbook/diagram.py playbook/hammer.playbook.json [--out-dir playbook/diagrams]

Drawn from the COMPILED play (same tracks the 3D engine renders): start spots, attackers' paths (dribble = zigzag,
screen runs end with a bar), passes (dashed white), the shot, and the defenders whose coverage is the read (red).
Engine x is converted to the coach view with the playbook's court.coach_x_sign.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, 'docs', 'e2a-learn', 'pilot-resources'))
from court_svg import render  # noqa: E402
from compiler import compile_branch, resolve_branch, _pos_at  # noqa: E402

RIM = (0.0, 1.575)


def _thin(pts, k=5):
    if len(pts) <= k:
        return pts
    idx = sorted({round(i * (len(pts) - 1) / (k - 1)) for i in range(k)})
    return [pts[i] for i in idx]


def branch_spec(pb, branch_id):
    b = resolve_branch(pb, branch_id)
    play = compile_branch(pb, branch_id)
    sx = pb['court'].get('coach_x_sign', 1)
    C = lambda p: [round(sx * p[0], 3), round(p[1], 3)]  # noqa: E731
    team = {p['id']: p['team'] for p in play['players']}
    holder0 = next((e.get('player') or e.get('from') for e in play['ball']), None)
    players = [{'id': pid[1:], 'team': team[pid], 'at': C(play['tracks'][pid][0][1:3]), 'ball': pid == holder0} for pid in play['tracks']]
    arrows = []
    screeners = {s['screener'] for s in b.get('screens', [])}
    readers = {c['defender'] for c in b.get('coverages', [])}
    for pid, legs in b.get('movements', {}).items():
        if team.get(pid) == 'X' and pid not in readers:
            continue
        tr = play['tracks'][pid]
        # path per moving run of the compiled track
        run = []
        for a, c in zip(tr, tr[1:]):
            moving = math.hypot(c[1] - a[1], c[2] - a[2]) > 1e-6
            if moving:
                if not run:
                    run = [a]
                run.append(c)
            if (not moving or c is tr[-1]) and len(run) >= 2:
                pts = [C(w[1:3]) for w in _thin(run)]
                L = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(pts, pts[1:]))
                if L > 0.6:
                    mid = (run[0][0] + run[-1][0]) / 2
                    drib = any(e['type'] == 'hold' and e.get('dribble') and e.get('player') == pid and e['from'] - 1e-6 <= mid <= e['to'] + 1e-6 for e in play['ball'])
                    scr = pid in screeners and any(abs(s['from'] - run[-1][0]) < 0.9 and s['screener'] == pid for s in b.get('screens', []))
                    ty = 'defense' if team[pid] == 'X' else ('dribble' if drib else ('screen' if scr else 'cut'))
                    arrows.append({'type': ty, 'pts': pts})
                run = []
    for s in b.get('screens', []):
        moved = any(a['type'] == 'screen' and a['pts'] and abs(a['pts'][-1][0] - C(_pos_at(play['tracks'][s['screener']], s['from']))[0]) < 0.3 for a in arrows)
        if not moved and s.get('target'):
            p = _pos_at(play['tracks'][s['screener']], s['from'])
            q = _pos_at(play['tracks'][s['target']], s['from'])
            d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
            arrows.append({'type': 'screen', 'pts': [C(p), C((p[0] + 0.45 * (q[0] - p[0]) / d, p[1] + 0.45 * (q[1] - p[1]) / d))]})
    for e in play['ball']:
        if e['type'] == 'pass' and e.get('style') != 'handoff':
            arrows.append({'type': 'pass', 'pts': [C(_pos_at(play['tracks'][e['from']], e['t0'])), C(_pos_at(play['tracks'][e['to']], e['t1']))]})
        elif e['type'] in ('shot', 'layup'):
            arrows.append({'type': 'shot', 'pts': [C(_pos_at(play['tracks'][e['player']], e['t0'])), C(RIM)]})
    title = f"{pb['name']} — {branch_id}: {b.get('label', '')}"
    title = title if len(title) <= 62 else title[:60].rstrip() + '…'
    notes = [b['read']['cue'] + ' → ' + b['read']['answer']] if b.get('read') else []
    return {'title': title, 'players': players, 'arrows': arrows, 'notes': notes}


def write_diagrams(pb, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    out = []
    for b in pb['branches']:
        fn = os.path.join(out_dir, f"{pb['id']}-{b['id']}.svg")
        open(fn, 'w').write(render(branch_spec(pb, b['id'])))
        out.append(fn)
    return out


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('playbooks', nargs='+')
    ap.add_argument('--out-dir', default=os.path.join(REPO, 'playbook', 'diagrams'))
    a = ap.parse_args(argv)
    for fn in a.playbooks:
        for f in write_diagrams(json.load(open(fn)), a.out_dir):
            print('wrote', f)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
