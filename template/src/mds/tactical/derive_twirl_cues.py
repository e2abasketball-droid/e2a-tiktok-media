#!/usr/bin/env python3
"""MDS tactical - reproducible derivation of the Twirl Action data + overlay cues (no rendering, no network).

Source of truth = the APPROVED V2 plays merged on main (template/tactical/plays/twirl2-help.json, twirl2-stay.json) and the
V2 plate map (template/tactical/episodes/twirl/_gen-twirl-v2-plates.py build()). The approved render
E2A_Twirl_Action_V2_3D_Only_9x16.mp4 was made from exactly these plays and this shot map.

NOTE on the event map: /mnt/project-files/tactical-studio/E2A_TWIRL_ACTION/E2A_Twirl_Action_Tactical_Event_Map.json and
..._Trajectories.csv were exported on 16 Dec from the V1 plays (twirl-help / twirl-stay, fork 1.79 s). V2 (17 Dec, the
published version) moved the fork to 1.99 s and re-timed the help / recovery / pass. Every cue here is timed from the V2
marks (same event names); the V1 map is only cross-checked for event names and order (see `v1_check` in the output).

Output: template/src/mds/tactical/data/twirl-v2.json  (coach frame, metres: x across, + = offence right; y from the baseline;
rim (0, 1.575)). Run from the repo root or anywhere:
  python3 template/src/mds/tactical/derive_twirl_cues.py [--v1-map PATH]
"""
import argparse, importlib.util, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(HERE, '..', '..', '..'))          # template/
TW = os.path.join(T, 'tactical', 'episodes', 'twirl')
MNT = '/mnt/project-files/tactical-studio/E2A_TWIRL_ACTION'
FPS = 30
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
r3 = lambda x: round(float(x), 3)

# BEFORE excerpt of the approved public render (edit seconds). 9.9 = start of "the shooter curls toward the basket";
# 20.9 = last frame of shot a2 (the three) before the STAY match cut at 20.95.
EXCERPT = (9.9, 20.9)


def load_play(name):
    return json.load(open(os.path.join(T, 'tactical', 'plays', f'{name}.json')))


def pos(pl, pid, t):
    w = pl['tracks'][pid]
    t = min(pl['duration'], max(0.0, t))
    if t <= w[0][0]:
        p = w[0][1:3]
    elif t >= w[-1][0]:
        p = w[-1][1:3]
    else:
        for a, b in zip(w, w[1:]):
            if a[0] <= t <= b[0]:
                f = (t - a[0]) / max(1e-9, b[0] - a[0])
                p = [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
                break
    return [-p[0], p[1]]                                           # engine -> coach frame (x = -sx)


def branch(pl, label, dt=0.05):
    n = int(math.floor(pl['duration'] / dt + 1e-9)) + 1
    tracks = {i: [[r3(c) for c in pos(pl, i, k * dt)] for k in range(n)] for i in ALL}
    nums = {p['id']: p.get('num', p['id'][1:]) for p in pl['players']}
    return {'play': pl['id'], 'label': label, 'duration': pl['duration'], 'dt': dt, 'tracks': tracks, 'nums': nums,
            'ball': pl['ball'], 'marks': pl['marks'], 'decision': pl['decision'], 'defAssign': pl['defAssign'],
            'expectedRoute': pl.get('expectedRoute')}


def plate_map():
    os.environ['TWIRL_SET'] = 'v2'
    sys.path.insert(0, TW)
    spec = importlib.util.spec_from_file_location('twirl_v2_plates', os.path.join(TW, '_gen-twirl-v2-plates.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _, meta = mod.build(False)
    return meta


def seg_play(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def make_timemap(meta):
    """edit seconds -> play seconds for the excerpt, as [[edit, play], ...] knots (piecewise linear, monotonic)."""
    shots = [m for m in meta['map'] if m['play'] == 'A' and m['id'] in ('m2', 'fk', 'a1', 'a2')]
    knots = []
    for m in shots:
        e0 = m['edit'][0]
        for lt, pt in m['remap']:
            e = e0 + lt
            if knots and abs(knots[-1][0] - e) < 1e-6:
                continue
            knots.append([r3(e), r3(pt)])
    # clip to the excerpt
    e_a, e_b = EXCERPT
    out = [[e_a, r3(interp(knots, e_a))]] + [k for k in knots if e_a < k[0] < e_b] + [[e_b, r3(interp(knots, e_b))]]
    return out, shots


def interp(knots, x):
    if x <= knots[0][0]:
        return knots[0][1]
    for (a, pa), (b, pb) in zip(knots, knots[1:]):
        if a <= x <= b:
            return pa + (pb - pa) * (x - a) / max(1e-9, b - a)
    return knots[-1][1]


def inv(knots, p):
    for (a, pa), (b, pb) in zip(knots, knots[1:]):
        if pb > pa and pa - 1e-9 <= p <= pb + 1e-9:
            return a + (b - a) * (p - pa) / (pb - pa)
    raise ValueError(f'play time {p} not in the excerpt')


def srt(path, a, b):
    out = []
    if not os.path.exists(path):
        return out
    ts = lambda s: sum(float(x) * m for x, m in zip(re.split('[:,]', s)[:3], (3600, 60, 1))) + int(s.split(',')[1]) / 1000
    for blk in open(path, encoding='utf-8').read().strip().split('\n\n'):
        lines = blk.strip().split('\n')
        s0, s1 = [ts(x.strip()) for x in lines[1].split('-->')]
        if min(b, s1) - max(a, s0) >= 0.3:                    # skip a phrase that only grazes the excerpt edge
            out.append({'start': r3(max(0, s0 - a)), 'end': r3(min(b, s1) - a), 'text': ' '.join(lines[2:])})
    return out


def defassign_t(pl, x, state):
    for e in pl['defAssign'][x]:
        if e['state'] == state:
            return e['t']
    raise KeyError(state)


def demo_cues(A, knots):
    """DEMO B AFTER: every overlay window is anchored to a V2 play event (play seconds -> edit seconds -> excerpt frames)."""
    m = A['marks']
    e = lambda t: inv(knots, t)
    prep = defassign_t(A, 'X4', 'HELP_PREPARATION')
    cues = [
        # cause 1: the first screen hangs X2 -> the curl is 2 threats for ONE defender (X4). Leaves when X4 commits.
        dict(id='numbers', comp='NumbersAdvantage', anchor_in=('first_screen_contact', m['first_screen_contact']), anchor_out=('x4_help_start', m['x4_help_start']),
             props={'attackers': ['O2', 'O4'], 'defenders': ['X4'], 'label': '2v1'}),
        # the decision maker: attention ring from his HELP_PREPARATION, pulse when he reacts (help start), gone 0.7 s later
        dict(id='pulse', comp='ReactionPulse', anchor_in=('X4.HELP_PREPARATION', prep), anchor_out=('x4_help_start+0.7s', None), out_offset_s=0.7,
             out_base=('x4_help_start', m['x4_help_start']), props={'player': 'X4', 'react': ('x4_help_start', m['x4_help_start']), 'label': 'HELPS', 'preLabel': "SCREENER'S DEFENDER"}),
        # effect 1: his spot at the commitment frame stays as a ghost while he helps -> O4 is left alone
        dict(id='ghost', comp='BeforeAfterScreen', anchor_in=('x4_help_start', m['x4_help_start']), anchor_out=('x4_help_established', m['x4_help_established']),
             props={'ids': ['X4'], 't': m['twirl_curl_commitment_frame'], 'label': 'HIS SPOT'}),
        # advantage: live separation O4-X4 from the moment the help is established until the shot leaves the hand
        dict(id='ruler', comp='DistanceRuler', anchor_in=('x4_help_established', m['x4_help_established']), anchor_out=('shot_release', m['shot_release']),
             props={'a': 'O4', 'b': 'X4'}),
        # why the advantage holds: X4 sees O4 gone, but the second screen (O5) sits on his straight line until the catch
        dict(id='screen', comp='ScreenAdvantage', anchor_in=('x4_recognises_o4', m['x4_recognises_o4']), anchor_out=('pass_catch', m['pass_catch']),
             props={'screener': 'O5', 'defender': 'X4', 'target': 'O4', 'label': 'SECOND SCREEN', 'showLine': False}),
    ]
    out = []
    for c in cues:
        t_in = c['anchor_in'][1]
        e_in = e(t_in)
        if c.get('out_offset_s'):
            e_out = e(c['out_base'][1]) + c['out_offset_s']
        else:
            e_out = e(c['anchor_out'][1])
        props = dict(c['props'])
        if 'react' in props:
            ev, tv = props.pop('react')
            props['reactAt'] = round((e(tv) - EXCERPT[0]) * FPS - round((e_in - EXCERPT[0]) * FPS))   # frames, relative to the cue
            props['reactEvent'] = ev
        out.append({'id': c['id'], 'comp': c['comp'], 'props': props,
                    'anchor_in': {'event': c['anchor_in'][0], 't_play': r3(t_in), 't_edit': r3(e_in)},
                    'anchor_out': {'event': c['anchor_out'][0], 't_play': None if c['anchor_out'][1] is None else r3(c['anchor_out'][1]), 't_edit': r3(e_out)},
                    'in': round((e_in - EXCERPT[0]) * FPS), 'out': round((e_out - EXCERPT[0]) * FPS)})
    return out


def gallery(A, B):
    """MdsTacticalGallery: one segment per overlay (100 frames), a window of ONE branch played linearly; cue windows from events."""
    a, b = A['marks'], B['marks']
    prep = defassign_t(A, 'X4', 'HELP_PREPARATION')
    S = [
        ('NumbersAdvantage', 'Numbers advantage', 'First screen hangs X2: two threats, one defender', 'A', (1.45, 2.45),
         ('first_screen_contact', a['first_screen_contact']), ('x4_help_start', a['x4_help_start']), {'attackers': ['O2', 'O4'], 'defenders': ['X4'], 'label': '2v1'}),
        ('OpenSpace', 'Open space', 'O4 at the catch: free space up to the nearest defender', 'A', (3.6, 4.75),
         ('pass_catch', a['pass_catch']), ('shot_release', a['shot_release']), {'player': 'O4'}),
        ('ScreenAdvantage', 'Screen advantage', 'The second screen sits on X4\'s line to O4', 'A', (2.95, 4.3),
         ('x4_recognises_o4', a['x4_recognises_o4']), ('pass_catch', a['pass_catch']), {'screener': 'O5', 'defender': 'X4', 'target': 'O4', 'label': 'SECOND SCREEN'}),
        ('RotationArrows', 'Rotation arrows', 'X4 helps, then recovers late; X2 trails the curl', 'A', (1.9, 5.1),
         ('x4_help_commit', a['x4_help_commit']), ('x4_closeout', a['x4_closeout']),
         {'moves': [{'id': 'X4', 't0': a['x4_help_commit'], 't1': a['x4_help_established'], 'label': 'HELP'},
                    {'id': 'X4', 't0': a['x4_plant_reverse'], 't1': a['x4_closeout'], 'label': 'RECOVERY'},
                    {'id': 'X2', 't0': a['x4_help_commit'], 't1': a['pass_release'], 'label': 'TRAILS'}]}),
        ('PassingLane', 'Passing lane', 'O1 to O4: X5 sits in the lane, then it opens (live, 0.9 m rule)', 'A', (2.75, 4.3),
         ('x4_help_established', a['x4_help_established']), ('pass_catch', a['pass_catch']), {'from': 'O1', 'to': 'O4', 'clear': 0.9, 'ignore': ['X1']}),
        ('DistanceRuler', 'Distance ruler', 'Live metres between O4 and X4, catch to release', 'A', (2.8, 4.8),
         ('x4_help_established', a['x4_help_established']), ('shot_release', a['shot_release']), {'a': 'O4', 'b': 'X4'}),
        ('DriveLane', 'Drive lane', 'Stay branch: nobody walls the curl', 'B', (1.85, 3.7),
         ('x4_stay_commit', b['x4_stay_commit']), ('pass_catch', b['pass_catch']), {'player': 'O2'}),
        ('FinishOptions', 'Finish options', 'The two finishes the action creates', 'A', (1.7, 2.9),
         ('twirl_curl_commitment_frame', a['twirl_curl_commitment_frame']), ('x4_help_established', a['x4_help_established']),
         {'options': [{'at': [r3(x) for x in pos_branch(B, 'O2', b['layup_release'])], 'label': 'RIM', 'source': 'twirl2-stay layup_release'},
                      {'at': [r3(x) for x in pos_branch(A, 'O4', a['pass_catch'])], 'label': 'WING THREE', 'source': 'twirl2-help pass_catch'}], 'chosen': 1}),
        ('DefensivePositions', 'Defensive positions', 'Ghost: where X4 is in the stay branch at the same time', 'A', (2.0, 3.4),
         ('x4_help_start', a['x4_help_start']), ('x4_recognises_o4', a['x4_recognises_o4']), {'targets': [{'id': 'X4', 'branch': 'B'}], 'label': 'STAY SPOT'}),
        ('AdvantageWindow', 'Advantage window', 'Opens when the help is set, closes at the closeout', 'A', (2.6, 5.3),
         ('x4_help_established', a['x4_help_established']), ('x4_closeout', a['x4_closeout']), {'openT': a['x4_help_established'], 'closeT': a['x4_closeout'], 'label': 'O4 OPEN'}),
        ('DecisionFork', 'Decision fork', 'O1 reads X4: curl to the rim or the twirl to the wing', 'A', (1.6, 2.6),
         ('o1_looks_x4', 1.74), ('first_screen_release', a['first_screen_release']),
         {'player': 'O1', 'branches': [{'to': [r3(x) for x in pos_branch(B, 'O2', b['pass_catch'])], 'label': 'STAY'}, {'to': [r3(x) for x in pos_branch(A, 'O4', a['pass_catch'])], 'label': 'HELP'}], 'taken': 1}),
        ('ReactionPulse', 'Reaction pulse', 'X4 reads the curl, then reacts', 'A', (1.55, 2.75),
         ('X4.HELP_PREPARATION', prep), ('x4_help_start+0.5', a['x4_help_start'] + 0.5), {'player': 'X4', 'reactT': a['x4_help_start'], 'label': 'HELPS'}),
        ('RightVsWrong', 'Right vs wrong', 'Help branch pass: O2 covered by X3 (ghost) vs O4 open', 'A', (3.0, 4.35),
         ('pass_release-0.3', a['pass_release'] - 0.3), ('pass_catch', a['pass_catch']), {'wrong': {'from': 'O1', 'to': 'O2'}, 'right': {'from': 'O1', 'to': 'O4'}, 'errorSide': 'offence', 'labels': ['COVERED', 'OPEN']}),
        ('BeforeAfterScreen', 'Before / after screen', 'Ghosts at the commitment frame, live positions after', 'A', (2.0, 3.5),
         ('x4_help_start', a['x4_help_start']), ('x4_recognises_o4', a['x4_recognises_o4']), {'ids': ['O4', 'X4'], 't': a['twirl_curl_commitment_frame'], 'label': 'BEFORE'}),
    ]
    N = 100
    out = []
    for i, (comp, name, note, br, (t0, t1), ain, aout, props) in enumerate(S):
        f = lambda t: round((t - t0) / (t1 - t0) * N)
        out.append({'index': i + 1, 'comp': comp, 'name': name, 'note': note, 'branch': br, 'window': [r3(t0), r3(t1)], 'frames': N,
                    'anchor_in': {'event': ain[0], 't_play': r3(ain[1])}, 'anchor_out': {'event': aout[0], 't_play': r3(aout[1])},
                    'in': f(ain[1]), 'out': f(aout[1]), 'props': props})
    return out


def pos_branch(br, pid, t):
    k = t / br['dt']
    i = int(math.floor(k))
    tr = br['tracks'][pid]
    i = max(0, min(len(tr) - 2, i))
    f = k - i
    return [tr[i][0] + f * (tr[i + 1][0] - tr[i][0]), tr[i][1] + f * (tr[i + 1][1] - tr[i][1])]


def v1_check(path, A):
    if not os.path.exists(path):
        return {'available': False}
    v1 = json.load(open(path))
    ev = [e['event'].lower() for e in v1['branches']['HELP']['events']]
    missing = [x for x in ev if x not in A['marks']]
    return {'available': True, 'path': path, 'v1_fork': v1['fork'], 'v2_fork': A['marks']['twirl_curl_commitment_frame'],
            'events_missing_in_v2': missing,
            'v1_vs_v2_t': {x: [v1e['t'], A['marks'].get(x)] for v1e in v1['branches']['HELP']['events'] for x in [v1e['event'].lower()]}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--v1-map', default=os.path.join(MNT, 'E2A_Twirl_Action_Tactical_Event_Map.json'))
    ap.add_argument('--out', default=os.path.join(HERE, 'data', 'twirl-v2.json'))
    a = ap.parse_args()
    A = branch(load_play('twirl2-help'), 'HELP')
    B = branch(load_play('twirl2-stay'), 'STAY')
    meta = plate_map()
    knots, shots = make_timemap(meta)
    data = {
        'note': 'Generated by template/src/mds/tactical/derive_twirl_cues.py - do not edit by hand. Coach frame metres (x across, + = offence right; '
                'y from the baseline; rim (0, 1.575)). Times: play seconds unless noted; cue in/out in frames at 30 fps.',
        'source': {'plays': ['template/tactical/plays/twirl2-help.json', 'template/tactical/plays/twirl2-stay.json'],
                   'shot_map': 'template/tactical/episodes/twirl/_gen-twirl-v2-plates.py build()',
                   'render': f'{MNT}/V2/E2A_Twirl_Action_V2_3D_Only_9x16.mp4 (owner approved, published 17 Dec)'},
        'fps': FPS, 'rim': [0, 1.575],
        'branches': {'A': A, 'B': B},
        'demoB': {'excerpt': list(EXCERPT), 'frames': round((EXCERPT[1] - EXCERPT[0]) * FPS), 'timemap': knots,
                  'shots': [{'id': s['id'], 'edit': s['edit'], 'remap': s['remap']} for s in shots],
                  'subtitles': srt(os.path.join(MNT, 'V2', 'E2A_Twirl_Action_V2_3D_Only_Subtitles.srt'), *EXCERPT),
                  'cues': demo_cues(A, knots)},
        'gallery': gallery(A, B),
        'v1_check': v1_check(a.v1_map, A),
    }
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(data, open(a.out, 'w'), separators=(',', ':'))
    print(a.out, os.path.getsize(a.out), 'bytes')
    for c in data['demoB']['cues']:
        print(f"  {c['comp']:18s} in {c['in']:4d} out {c['out']:4d}  ({c['anchor_in']['event']} -> {c['anchor_out']['event']})")


if __name__ == '__main__':
    main()
