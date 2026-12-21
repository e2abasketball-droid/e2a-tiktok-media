#!/usr/bin/env python3
"""Lab rebclip tests:  python3 -I tools/lab/shotarc/test_rebclip.py [--fast]
--fast skips the V3.3 skeleton dumps and the generator determinism run."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clip_props_v33 as cp  # noqa: E402
import rebclip_motion as rm  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TPL = os.path.join(ROOT, 'template')
PLAYS = os.path.join(TPL, 'tactical', 'plays')
FAST = '--fast' in sys.argv
res = []


def check(name, ok, info=''):
    res.append(ok)
    print(('PASS ' if ok else 'FAIL ') + name + (f'  [{info}]' if info else ''))


def load(pid):
    return json.load(open(os.path.join(PLAYS, pid + '.json')))


# 1. still props: overlays/title start before frame 0 (the cause of the invisible ring / rebArc / title)
with tempfile.TemporaryDirectory() as td:
    out = os.path.join(td, 's.json')
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'still_props_v33.py'), '--play', 'zone32d-c-rebchain-def',
                    '--title', 'A|B', '--out', out], check=True, capture_output=True)
    sh = json.load(open(out))['episode']['shots'][0]
    check('still: every ov3 starts before frame 0', all(o['from'] < 0 for o in sh['ov3']), str([o['from'] for o in sh['ov3']]))
    check('still: title starts before frame 0', sh['screen'][0]['from'] < 0)
    check('still: ring + rebArc present', [o['type'] for o in sh['ov3']] == ['ring', 'rebArc'])

# 2. clip props: window, duration cap, 1:1 remap, camera keys ordered, overlays local times
for pid, after in (('zone32d-c-rebchain-def-lj', False), ('zone32d-c-rebchain-off', True)):
    play = load(pid)
    props, meta = cp.build(play)
    ep = props['episode']
    sh = ep['shots'][0]
    reb = next(e for e in play['ball'] if e['type'] == 'reb')
    check(f'clip {pid}: <= 4.5 s and covers release..catch+0.6', meta['dur'] <= 4.5 and meta['start'] <= 1.95 and meta['end'] >= reb['t1'] + 0.6, str(meta))
    check(f'clip {pid}: duration = words end + tail', abs(ep['words'][-1]['end'] + ep['tail'] - meta['dur']) < 1e-6)
    (l0, p0), (l1, p1) = sh['remap']
    check(f'clip {pid}: remap 1:1 real speed', abs((p1 - p0) - (l1 - l0)) < 1e-6)
    ats = [k['at'] for k in sh['camera']]
    check(f'clip {pid}: camera keys increasing inside the clip', ats == sorted(ats) and ats[-1] <= meta['dur'] + 1e-6, str(ats))
    check(f'clip {pid}: v33 + cinema + <= 2 overlays', ep['athleteRenderer'] == 'v33' and ep['env'] == 'cinema' and len(sh['ov3']) <= 2)
    ring = sh['ov3'][0]
    check(f'clip {pid}: ring appears at the rim contact (local)', abs(ring['from'] - (reb['t0'] - meta['start'])) < 1e-6)
    check(f'clip {pid}: kick-out detected = {after}', bool(meta['after']) == after)
    check(f'clip {pid}: catch frame inside', 0 < meta['catch_frame'] < meta['frames'])
_, m2 = cp.build(load('zone32d-c-rebchain-off'), cap=3.0)
check('clip: --max caps the duration', abs(m2['dur'] - 3.0) < 1e-6, str(m2['dur']))

# 3. motion helpers
check('seg_seg parallel', abs(rm.seg_seg([0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0]) - 1.0) < 1e-9)
check('seg_seg crossing', rm.seg_seg([-1, 0, 0], [1, 0, 0], [0, -1, 0.3], [0, 1, 0.3]) - 0.3 < 1e-9)
check('seg_seg point-point', abs(rm.seg_seg([0, 0, 0], [0, 0, 0], [3, 4, 0], [3, 4, 0]) - 5) < 1e-9)
J = {k: [0.0, 0.0, 1.0] for k in ['pelvis', 'chest', 'neck', 'head', 'shL', 'elL', 'wrL', 'shR', 'elR', 'wrR', 'hipL', 'knL', 'anL', 'hipR', 'knR', 'anR']}
J['chest'] = [0, 0, 1.5]
J2 = {k: [v[0] + 0.2, v[1], v[2]] for k, v in J.items()}
J3 = {k: [v[0] + 2.0, v[1], v[2]] for k, v in J.items()}
check('body_gap overlapping bodies < 0', rm.body_gap(J, J2)[0] < 0)
check('body_gap far bodies > 1 m', rm.body_gap(J, J3)[0] > 1.0)

# 4. committed plays: the new id exists, the wave-6 plays are unchanged in kind, lower jump + v33still
lj, d = load('zone32d-c-rebchain-def-lj'), load('zone32d-c-rebchain-def')
rl = next(e for e in lj['ball'] if e['type'] == 'reb')
rd = next(e for e in d['ball'] if e['type'] == 'reb')
check('def-lj: same rebounder, lower jump', rl['player'] == rd['player'] == 'X5' and rl['H'] < 0.5 < rd['H'], f"{rl['H']} vs {rd['H']}")
check('def-lj: v33still on the rebounder (box-out move kept separate)', lj.get('v33still', {}).get('X5') == [[3.15, 3.75]])
check('def-lj: path ends exactly at `to`', rl['path'][-1][1:] == rl['to'])
check('wave-6 def untouched (no v33still)', 'v33still' not in d)

if not FAST:
    with tempfile.TemporaryDirectory() as td:
        for pid, opp, expect in (('zone32d-c-rebchain-def-lj', 'O4', 'PASS'), ('zone32d-c-rebchain-off', 'X5', 'PASS')):
            md = os.path.join(td, pid + '.json')
            subprocess.run(['npx', 'tsx', 'scripts/lab-qc-motion-dump.mts', os.path.join(PLAYS, pid + '.json'), md, '120'],
                           cwd=TPL, check=True, capture_output=True)
            r = rm.analyse(load(pid), json.load(open(md)), opp)
            check(f'motion {pid}: {expect}', r['verdict'] == expect, '; '.join(r['errors']) or 'no errors')
            check(f'motion {pid}: palms on the ball (<= 0.19 m) while owner', r['hands']['max_nearest_palm_while_owner'] <= 0.19)
            check(f'motion {pid}: jump apex within 50 ms of the catch, ballistic air time', abs(r['jump']['apex_minus_catch']) <= 0.05 and 0.8 <= r['jump']['air_time_ratio'] <= 1.2)
            check(f'motion {pid}: lands with the ball', r['landing']['owner'] == r['rebounder'])
            fr = json.load(open(md))['players'][r['rebounder']]['frames']
            lo = min(f['J']['pelvis'][2] for f in fr if 1.9 < f['t'] < r['catch'])
            check(f'motion {pid}: rebounder pelvis never below 0.6 m before the catch', lo > 0.6, f'{lo:.3f}')
        md = os.path.join(td, 'def.json')
        subprocess.run(['npx', 'tsx', 'scripts/lab-qc-motion-dump.mts', os.path.join(PLAYS, 'zone32d-c-rebchain-def.json'), md, '120'],
                       cwd=TPL, check=True, capture_output=True)
        fr = json.load(open(md))['players']['X5']['frames']
        lo = min(f['J']['pelvis'][2] for f in fr if 1.9 < f['t'] < 3.9)
        check('regression witness: wave-6 def still has the pelvis drop (< 0.3 m) that def-lj fixes', lo < 0.3, f'{lo:.3f}')
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'gen_rebclip_plays.py'), '--out-dir', td], check=True, capture_output=True)
        a = open(os.path.join(td, 'zone32d-c-rebchain-def-lj.json'), 'rb').read()
        b = open(os.path.join(PLAYS, 'zone32d-c-rebchain-def-lj.json'), 'rb').read()
        check('generator deterministic (byte-identical to the committed play)', a == b)

print(f'{sum(res)}/{len(res)} PASS' + ('' if all(res) else '  -> FAILURES'))
sys.exit(0 if all(res) else 1)
