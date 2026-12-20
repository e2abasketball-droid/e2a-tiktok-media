#!/usr/bin/env python3
"""E2AL-052 V4 (owner review 20 Dec: legs of D4/D5/A5 at 0:30, 3:58, 3:59, 4:19, 4:24, 4:27, 4:33, 4:50).
Deterministic post-process of the V2 plays (media commit d02586f0); no re-run of plays.py, tracks/ball/actions untouched
(tactical movements identical, validators unchanged).

  1. every e2al52-* play gets the opt-in engine flags
       v33legs       (E2AL-006 V4 leg fix: braking cadence, reach guarantee, closing step, auto pivots)
       v33legsJump   (new 20 Dec: the reach guarantee also covers the foot that lands from a rebound jump and the last
                      planted foot before the take-off, and a run that starts while the other foot is about to lift takes
                      a short first step instead of a two-foot hop: the 052 crashers/box-out players dragged a foot 2-4 m/s)
       v33legsReach  per play (0.45-0.6 m, chosen by learn/tools/leg_audit33.mts on the frames shown in the video)
  2. SYS-7 caption timing of the V3 candidate (V004 MASTERS-VIDEO, 20 Dec): 2 captions lengthened (9.18 s, 130.60 s)
  3. the same plays are embedded in e2al052.props.json: durations, cuts, cameras and audio unchanged (V2 = 10,791 frames)

  python3 learn/episodes/E2AL-052/_v4legs.py      (from template/; idempotent: starts from the V2 JSONs in git)
"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
V2 = 'd02586f0'
git = lambda path: json.loads(subprocess.check_output(['git', 'show', f'{V2}:template/{path}'], cwd=T))
REACH = {
    'e2al52-box': 0.45, 'e2al52-box-hold': 0.45, 'e2al52-box-push': 0.45, 'e2al52-g1': 0.5, 'e2al52-g2': 0.5,
    'e2al52-g3': 0.45, 'e2al52-g4': 0.55, 'e2al52-g4-bad': 0.45, 'e2al52-g4-bad-pb': 0.6, 'e2al52-leak': 0.45,
    'e2al52-long': 0.45, 'e2al52-m-assume': 0.55, 'e2al52-m-turn': 0.45, 'e2al52-m-weak': 0.45, 'e2al52-outlet-bad': 0.6,
    'e2al52-post': 0.45, 'e2al52-post-late': 0.6, 'e2al52-recog': 0.45, 'e2al52-rot-close': 0.6, 'e2al52-rot-help': 0.45,
    'e2al52-rot-pnr': 0.45, 'e2al52-rot-switch': 0.45, 'e2al52-rot-xout': 0.45, 'e2al52-second': 0.45,
    'e2al52-second-pb': 0.6, 'e2al52-secure': 0.5, 'e2al52-ws-corner': 0.45, 'e2al52-ws-top': 0.45,
}
SYS7 = {(9.176, 'THE OFFENSE GETS THE BALL BACK'): 11.594, (130.602, 'MANY MISSES COME OFF THE WEAK SIDE'): 133.312}
P = os.path.join(HERE, 'e2al052.props.json')
props = git('learn/episodes/E2AL-052/e2al052.props.json')
ep = props['episode']
plays = {}
for key, pl in ep['plays'].items():
    pid = pl['id']
    if pid not in plays:
        p = git(f'tactical/plays/{pid}.json')
        p['v33legs'] = True
        p['v33legsJump'] = True
        p['v33legsReach'] = REACH.get(pid, 0.5)  # plays embedded but not cut into the edit: 0.5
        plays[pid] = p
        json.dump(p, open(os.path.join(T, 'tactical', 'plays', f'{pid}.json'), 'w'), indent=1)
    ep['plays'][key] = plays[pid]
n = 0
for it in props['learn']:
    k = (it.get('from'), it.get('text'))
    if it.get('type') == 'caption' and k in SYS7:
        it['to'] = SYS7[k]
        n += 1
assert n == 2, n
json.dump(props, open(P, 'w'))
print('plays', len(plays), 'captions SYS-7', n)
