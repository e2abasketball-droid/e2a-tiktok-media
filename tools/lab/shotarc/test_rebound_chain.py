#!/usr/bin/env python3
"""Lab rebchain: tests of the chained rebound (tools/lab/shotarc/rebound_chain.py) + the two committed plays.
  python3 -I tools/lab/shotarc/test_rebound_chain.py [--quick]      (--quick skips the ~40 s determinism re-generation)
"""
import json
import math
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'ball'))
import rebound_chain as rc  # noqa: E402
import ownership_suite as osu  # noqa: E402

fails = 0


def ok(name, cond, info=''):
    global fails
    fails += 0 if cond else 1
    print(('PASS ' if cond else 'FAIL ') + name + ('  ' + info if info else ''))


# ---------------------------------------------------------------- 1. catch window (synthetic ballistic keys)
def arc(p0, v0, T=1.6, hz=120):
    out = []
    for i in range(int(T * hz) + 1):
        t = i / hz
        z = p0[2] + v0[2] * t - 4.905 * t * t
        if z < rc.rb.C['BALL_R']:
            break
        out.append([t, p0[0] + v0[0] * t, p0[1] + v0[1] * t, z])
    return out


k = arc([0.0, 1.9, 3.1], [-2.0, 1.0, 3.0])
w = rc.catch_window(k, 10.0)
ok('window: every key 2.0-3.4 m high', all(2.0 <= x['B'][2] <= 3.4 for x in w) and len(w) > 10, f'{len(w)} keys')
ok('window: apex or descending only (vz <= 0.25)', all(x['vz'] <= 0.25 for x in w))
ok('window: none in the first 0.25 s off the ring', min(x['dt'] for x in w) >= rc.MIN_AFTER_RING)
ok('window: never over the basket (>= 0.75 m from the ring axis)', all(math.hypot(x['B'][0], x['B'][1] - 1.575) >= rc.NO_TOUCH for x in w))
ok('window: absolute times = ring time + dt', abs(w[0]['t'] - (10.0 + w[0]['dt'])) < 1e-5)
ok('window: nothing after the first floor contact', rc.catch_window(k, 10.0, [('floor', 0.3, None)]) == [])
k_up = arc([0.0, 1.9, 3.1], [-2.0, 1.0, 9.0], T=0.5)          # still rising fast
ok('window: a rising ball is never caught', rc.catch_window(k_up, 0.0) == [])

# ---------------------------------------------------------------- 2. rebounder choice (synthetic play)
def mini(players):
    return {'id': 't', 'duration': 6.0, 'players': [{'id': i, 'team': t} for i, t, _ in players],
            'tracks': {i: [[0.0, *p], [6.0, *p]] for i, _, p in players}, 'ball': []}


k2 = arc([-0.3, 1.9, 3.2], [-2.2, 0.8, 2.5])
land = next(x for x in rc.catch_window(k2, 1.0) if x['B'][2] < 2.6)['B']
pl = mini([('A', 'X', (land[0] - 0.4, land[1])), ('B', 'O', (land[0] - 1.0, land[1] + 0.5)), ('C', 'O', (5.0, 7.0))])
best, ver, n = rc.choose(pl, k2, 1.0, ['A', 'B', 'C'], 0.75)
ok('choice: the player nearest the carom (A) gets it', best is not None and best['player'] == 'A', str({q: v.get('catch_t') for q, v in ver.items()}))
ok('choice: the far player (C) is reported infeasible with a reason', ver['C']['catch_t'] is None and 'INFEASIBLE' in ver['C']['why'])
pl2 = mini([('B', 'O', (land[0] - 1.0, land[1] + 0.5)), ('C', 'O', (5.0, 7.0))])
b2, v2, _ = rc.choose(pl2, k2, 1.0, ['B', 'C'], 0.75)
ok('choice: without A the next feasible player (B) gets it, later', b2 is not None and b2['player'] == 'B' and b2['t'] > best['t'])
b3, v3, _ = rc.choose(pl, k2, 1.0, ['A', 'B', 'C'], 0.0)
ok('choice: h-max 0 (nobody jumps) -> only catches at standing height or none', b3 is None or b3['B'][2] <= rc.Z_STAND + 1e-9)
ok('choice: deterministic', rc.choose(pl, k2, 1.0, ['A', 'B', 'C'], 0.75)[0] == best)

# ---------------------------------------------------------------- 3. committed plays: hands, continuity, possession
PL = {'zone32d-c-rebchain-def': ('X5', 'X'), 'zone32d-c-rebchain-off': ('O4', 'O')}
for pid, (who, team) in PL.items():
    path = os.path.join(rc.PLAYS, pid + '.json')
    play = json.load(open(path))
    reb = next(e for e in play['ball'] if e['type'] == 'reb')
    sh = next(e for e in play['ball'] if e['type'] == 'shot')
    ok(f'{pid}: reb by {who}, t0 = ring contact, path from dt 0 to t1', reb['player'] == who and reb['t0'] == sh['t1']
       and reb['path'][0][0] == 0 and abs(reb['path'][-1][0] - (reb['t1'] - reb['t0'])) < 1e-4)
    ok(f'{pid}: catch in the window (2.0-3.4 m, apex/descending)', 2.0 <= reb['path'][-1][3] <= 3.4
       and (reb['path'][-1][3] - reb['path'][-3][3]) <= 0.25 * 2 / 120, f"z {reb['path'][-1][3]:.2f}")
    r = subprocess.run(['node', '--import', os.path.join(rc.ROOT, 'tools/lab/ball/json_hook.mjs'), '--experimental-strip-types',
                        os.path.join(HERE, 'chain_state.mts'), path, '--check'], cwd=rc.TEMPLATE, capture_output=True, text=True)
    st, chk = [json.loads(x) for x in r.stdout.strip().splitlines()[-2:]]
    d = math.dist(st[0]['P1'], reb['path'][-1][1:])
    ok(f'{pid}: V3.3 catch point == last path key == to (< 1 cm)', d < 0.01 and math.dist(reb['to'], reb['path'][-1][1:]) < 1e-4, f'{d * 100:.2f} cm')
    c = chk[0]
    ok(f'{pid}: palms on the ball at the catch (0.12-0.16 m from its centre, as Rebound IQ reb2-open: 0.133)',
       all(p is not None and 0.12 <= p <= 0.16 for p in c['palmDist']), str([round(p, 3) for p in c['palmDist']]))
    ok(f'{pid}: V3.3 ball continuous through the catch (<= 10 m/s, no teleport)', c['maxStep240'] * 240 <= 10, f"{c['maxStep240'] * 240:.1f} m/s")
    with tempfile.TemporaryDirectory() as td:
        dp = os.path.join(td, 'd.json')
        subprocess.run(['node', '--experimental-strip-types', 'scripts/dump-play-frames.mts', path, dp, '60'], cwd=rc.TEMPLATE, capture_output=True, check=True)
        dump = json.load(open(dp))
    res = osu.run(play, dump)
    ok(f'{pid}: ownership_suite / ball_state V2 clean (no FAIL)', res['fail'] == [], str(res['fail']))
    fr = osu.bs.classify(play, dump)
    ok(f'{pid}: REBOUND state frames exist', any(x['s'] == 'REBOUND' for x in fr))
    owners = []
    for x in fr:
        if x['o'] and (not owners or owners[-1] != x['o']):
            owners.append(x['o'])
    tm = {p['id']: p['team'] for p in play['players']}
    i_reb = owners.index(who) if who in owners else -1
    ok(f'{pid}: possession {tm[sh["player"]]} -> {team} recorded at the rebound (owner sequence {owners})',
       i_reb > 0 and tm[owners[i_reb - 1]] == 'O' and tm[who] == team)
    B = [f['B'] for f in dump['frames']]
    step = max(math.dist(B[i], B[i + 1]) * 60 for i in range(len(B) - 1)
               if reb['t1'] - 0.2 <= dump['frames'][i]['t'] <= reb['t1'] + 0.6)
    ok(f'{pid}: legacy sampler ball continuous through the catch and the secure (<= 12 m/s)', step <= 12, f'{step:.1f} m/s')

# ---------------------------------------------------------------- 4. determinism: re-generate, byte-identical
if '--quick' not in sys.argv:
    with tempfile.TemporaryDirectory() as td:
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_rebchain_plays.py'), '--out-dir', td], capture_output=True, check=True)
        for pid in PL:
            same = open(os.path.join(td, pid + '.json'), 'rb').read() == open(os.path.join(rc.PLAYS, pid + '.json'), 'rb').read()
            ok(f'{pid}: re-generation byte-identical (deterministic)', same)
print('ALL PASS' if not fails else f'{fails} FAIL')
sys.exit(1 if fails else 0)
