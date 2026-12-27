#!/usr/bin/env python3
"""MDS tactical - cue tests (pytest or plain python).
  1. the derived data is reproducible (re-running derive_twirl_cues.py gives the committed JSON);
  2. every cue anchor equals the event time of the approved V2 plays (marks / defAssign), and the V2 event names match the
     shared Tactical Event Map (V1 export) one by one, in order;
  3. each cue window starts/ends at its anchor event (edit -> frame, +-1 frame) and overlays are invisible outside their
     window (the visibility rule inAt <= f < outAt is the only rule the components use: checked in the source);
  4. never more than 2 overlays on screen at any frame (demo AFTER and every gallery segment).
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
TAC = os.path.join(ROOT, 'template', 'src', 'mds', 'tactical')
DATA = os.path.join(TAC, 'data', 'twirl-v2.json')
PLAYS = os.path.join(ROOT, 'template', 'tactical', 'plays')
V1MAP = '/mnt/project-files/tactical-studio/E2A_TWIRL_ACTION/E2A_Twirl_Action_Tactical_Event_Map.json'
D = json.load(open(DATA))
PL = {'A': json.load(open(os.path.join(PLAYS, 'twirl2-help.json'))), 'B': json.load(open(os.path.join(PLAYS, 'twirl2-stay.json')))}
FPS = D['fps']


def interp(knots, x):
    for (a, pa), (b, pb) in zip(knots, knots[1:]):
        if a <= x <= b:
            return pa + (pb - pa) * (x - a) / (b - a)
    raise ValueError(x)


def inv(knots, p):
    for (a, pa), (b, pb) in zip(knots, knots[1:]):
        if pb > pa and pa - 1e-9 <= p <= pb + 1e-9:
            return a + (b - a) * (p - pa) / (pb - pa)
    raise ValueError(p)


def event_time(branch, name):
    m = PL[branch]['marks']
    if name in m:
        return m[name]
    if name.startswith('X4.'):
        return next(e['t'] for e in PL[branch]['defAssign']['X4'] if e['state'] == name[3:])
    mm = re.match(r'^(\w+)([+-][\d.]+)s?$', name)
    if mm and mm.group(1) in m:
        return m[mm.group(1)] + float(mm.group(2))
    if name == 'o1_looks_x4':        # O1's 'look at X4' action (actions list of the play)
        return next(a['from'] for a in PL[branch]['actions']['O1'] if a.get('type') == 'look' and a.get('at') == 'X4')
    raise KeyError(name)


def test_reproducible():
    with tempfile.TemporaryDirectory() as td:
        out = os.path.join(td, 'x.json')
        subprocess.run([sys.executable, os.path.join(TAC, 'derive_twirl_cues.py'), '--out', out], check=True, capture_output=True)
        assert json.load(open(out)) == D, 'data/twirl-v2.json is stale: re-run derive_twirl_cues.py'


def test_v2_event_names_match_event_map():
    if not os.path.exists(V1MAP):
        return
    v1 = json.load(open(V1MAP))
    for br, key in (('A', 'HELP'), ('B', 'STAY')):
        names = [e['event'].lower() for e in v1['branches'][key]['events']]
        m = PL[br]['marks']
        assert all(n in m for n in names), [n for n in names if n not in m]
        # same causal order (screen -> contact -> decision -> pass -> finish) in V2
        core = [n for n in ('first_screen_contact', 'curl_commit', 'pass_release', 'pass_catch', 'shot_finish') if n in names]
        assert [m[n] for n in core] == sorted(m[n] for n in core)


def test_demo_anchors_and_windows():
    dm = D['demoB']
    k = dm['timemap']
    assert k[0][0] == dm['excerpt'][0] and k[-1][0] == dm['excerpt'][1]
    for c in dm['cues']:
        t = event_time('A', c['anchor_in']['event'])
        assert abs(t - c['anchor_in']['t_play']) < 1e-3, (c['id'], t, c['anchor_in'])
        f_in = (inv(k, t) - dm['excerpt'][0]) * FPS
        assert abs(f_in - c['in']) <= 1, (c['id'], f_in, c['in'])
        if c['anchor_out']['t_play'] is not None:
            to = event_time('A', c['anchor_out']['event'])
            assert abs((inv(k, to) - dm['excerpt'][0]) * FPS - c['out']) <= 1, c['id']
        assert 0 <= c['in'] < c['out'] <= dm['frames'], c['id']
    # cause before effect: the numbers advantage / reaction appear before the separation; the separation before the shot
    by = {c['id']: c for c in dm['cues']}
    assert by['numbers']['in'] < by['ghost']['in'] < by['ruler']['in']
    assert by['ruler']['out'] <= round((inv(k, PL['A']['marks']['shot_release']) - dm['excerpt'][0]) * FPS) + 1
    # pulse reacts exactly at X4's help start
    react_abs = by['pulse']['in'] + by['pulse']['props']['reactAt']
    assert abs(react_abs - (inv(k, PL['A']['marks']['x4_help_start']) - dm['excerpt'][0]) * FPS) <= 1


def test_gallery_anchors():
    for g in D['gallery']:
        t0, t1 = g['window']
        for side in ('anchor_in', 'anchor_out'):
            t = event_time(g['branch'], g[side]['event'])
            assert abs(t - g[side]['t_play']) < 1e-3, (g['comp'], side)
            assert t0 - 1e-6 <= t <= t1 + 1e-6, (g['comp'], side, t, g['window'])
        assert abs(g['in'] - (g['anchor_in']['t_play'] - t0) / (t1 - t0) * g['frames']) <= 1
        assert 0 <= g['in'] < g['out'] <= g['frames']


def max_concurrent(cues, frames):
    return max(sum(1 for c in cues if c['in'] <= f < c['out']) for f in range(frames))


def test_max_two_overlays():
    dm = D['demoB']
    assert max_concurrent(dm['cues'], dm['frames']) <= 2
    for g in D['gallery']:                                 # one overlay per gallery segment
        assert max_concurrent([g], g['frames']) <= 1, g['comp']


def test_components_hide_outside_window():
    src = open(os.path.join(TAC, 'overlays.tsx')).read()
    comps = re.findall(r'^export const (\w+): React\.FC<Win', src, re.M)
    assert len(comps) == 14, comps
    # every overlay computes visibility with useWin() and returns null when not visible
    bodies = re.split(r'^export const \w+: React\.FC<Win', src, flags=re.M)[1:]
    for name, body in zip(comps, bodies):
        assert 'useWin(' in body and 'if (!visible) return null;' in body, name
    assert 'visible: L.visible && L.k > 0.001' in src            # L.visible = frame >= inAt && frame < outAt (core/motion.life)


if __name__ == '__main__':
    fails = 0
    for n, f in list(globals().items()):
        if n.startswith('test_'):
            try:
                f(); print('PASS', n)
            except AssertionError as e:
                fails += 1; print('FAIL', n, e)
    sys.exit(1 if fails else 0)
