#!/usr/bin/env python3
"""Tests of the E2A Playbook Engine: schema, compile, round trip, branches, timing consistency, invalid inputs.

    python3 -m pytest -q tools/playbook/tests
"""
import copy
import glob
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PB_DIR = os.path.abspath(os.path.join(HERE, '..'))
REPO = os.path.abspath(os.path.join(PB_DIR, '..', '..'))
sys.path.insert(0, PB_DIR)

from schema import validate_playbook, SCHEMA  # noqa: E402
from compiler import compile_branch, compile_props, build_track, resolve_branch, PlaybookError, _pos_at  # noqa: E402
from importer import import_plays, roundtrip_diff, play_to_branch  # noqa: E402
from diagram import branch_spec  # noqa: E402
import build_library as L  # noqa: E402

PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')
LIB = sorted(glob.glob(os.path.join(REPO, 'playbook', '*.playbook.json')))
HAS_NODE = shutil.which('node') is not None and os.path.isdir(os.path.join(REPO, 'template', 'node_modules'))


def load(fn):
    return json.load(open(fn))


@pytest.fixture(scope='module')
def zoom():
    return L.zoom()


# ---------------------------------------------------------------- schema
def test_library_has_at_least_8_concepts_all_valid():
    assert len(LIB) >= 8
    names = set()
    for fn in LIB:
        pb = load(fn)
        assert validate_playbook(pb) == [], fn
        assert 'REVIEW_REQUIRED (coach)' in pb['status']
        names.add(pb['id'])
    assert {'spain-pnr', 'hammer', 'elevator', 'ram', 'ghost', 'horns', 'stagger', 'floppy', 'iverson', 'chicago'} <= names


def test_library_files_are_up_to_date():
    """playbook/*.playbook.json equal what build_library.py generates (no hand edits drift)."""
    gen = {c['id']: L.imported(c) for c in L.CATALOG}
    gen['zoom'] = L.zoom()
    for fn in LIB:
        pb = load(fn)
        assert json.loads(json.dumps(gen[pb['id']])) == pb, fn


def test_dumped_schema_matches_code():
    fn = os.path.join(PB_DIR, 'playbook.schema.json')
    assert load(fn) == json.loads(json.dumps(SCHEMA))


# ---------------------------------------------------------------- invalid inputs rejected
def _mut(pb, fn):
    q = copy.deepcopy(pb)
    fn(q)
    return validate_playbook(q)


@pytest.mark.parametrize('name,mutation,needle', [
    ('schema tag', lambda q: q.update(schema='e2a.playbook/v0'), 'schema'),
    ('no status review', lambda q: q.update(status='ready'), 'REVIEW_REQUIRED'),
    ('team mismatch', lambda q: q['players'][0].update(team='X'), 'team'),
    ('unknown key', lambda q: q.update(colour='red'), 'schema'),
    ('missing start', lambda q: q['branches'][0]['start'].pop('O3'), 'no start spot'),
    ('pass to self', lambda q: q['branches'][0]['ball'][2].update(to='O5'), 'pass to himself'),
    ('pass to defender', lambda q: q['branches'][0]['ball'][2].update(to='X2'), 'defender'),
    ('ball after end', lambda q: q['branches'][0]['ball'][-1].update(t1=99), 'outside the play'),
    ('ball gap', lambda q: q['branches'][0]['ball'][1].update({'from': 2.6}), 'gap/overlap'),
    ('screen by defender', lambda q: q['branches'][0]['screens'][0].update(screener='X4'), 'not an attacker'),
    ('screen target attacker', lambda q: q['branches'][0]['screens'][0].update(target='O1'), 'not a defender'),
    ('movement off court', lambda q: q['branches'][0]['movements']['O4'][0].update(to=[9.0, 3.0]), 'off the court'),
    ('leg overruns the play', lambda q: q['branches'][0]['movements']['O4'].append({'kind': 'cut', 't0': 6.0, 'to': [-3, 3], 'speed': 2}), 'compile'),
    ('legs out of order', lambda q: q['branches'][0]['movements']['O4'].append({'kind': 'cut', 't0': 0.5, 'to': [3, 4], 'speed': 4}), 'starts'),
    ('bad annotation type', lambda q: q['branches'][0]['annotations'].append({'type': 'laserBeam', 'from': 0, 'to': 1}), 'ov3'),
    ('annotation unknown player', lambda q: q['branches'][0]['annotations'].append({'type': 'ring', 'player': 'O9', 'from': 0, 'to': 1}), 'unknown player'),
    ('annotation window', lambda q: q['branches'][0]['annotations'].append({'type': 'ring', 'player': 'O2', 'from': 3, 'to': 30}), 'outside the play'),
    ('bad preset', lambda q: q['branches'][0]['annotations'].append({'type': 'preset', 'name': 'zonebuster', 'roles': {}}), 'preset'),
    ('inherit cycle', lambda q: q['branches'][0].update(inherits='B', diverge_at=1.0), 'cycle'),
    ('inherit unknown', lambda q: q['branches'][1].update(inherits='Z'), 'unknown branch'),
    ('default branch', lambda q: q.update(default_branch='Q'), 'default_branch'),
    ('phase overlap', lambda q: q['branches'][0]['phases'][1].update({'from': 1.0}), 'overlaps'),
    ('mark after end', lambda q: q['branches'][0]['marks'].update(late=50.0), 'outside the play'),
    ('camera preset', lambda q: q['branches'][0]['camera'].append({'t': 1, 'preset': 'drone'}), 'schema'),
    ('speed too high', lambda q: q['branches'][0]['movements']['O4'][0].update(speed=12), 'schema'),
])
def test_invalid_inputs_rejected(zoom, name, mutation, needle):
    assert validate_playbook(zoom) == []
    errs = _mut(zoom, mutation)
    assert errs, name
    assert any(needle.lower() in e.lower() for e in errs), (name, errs[:5])


# ---------------------------------------------------------------- compile
def test_compile_produces_engine_play_shape(zoom):
    for b in zoom['branches']:
        p = compile_branch(zoom, b['id'])
        assert set(p) >= {'id', 'title', 'duration', 'players', 'tracks', 'ball', 'actions', 'claims', 'marks', 'screens'}
        assert len(p['players']) == 10 and set(p['tracks']) == {q['id'] for q in p['players']}
        assert all(q['guards'] for q in p['players'] if q['team'] == 'X')
        assert {e['type'] for e in p['ball']} <= {'hold', 'pass', 'shot', 'layup', 'reb'}
        assert any(a['type'] == 'screen' for a in p['actions']['O4'])


def test_build_track_matches_build_play_mts_formula():
    """high-level legs: same eased timing as template/scripts/build-play.mts (checked numerically)."""
    wp = build_track('O2', [5.2, 1.3], [{'kind': 'cut', 't0': 1.2, 'via': [[4.9, 3.4], [4.7, 5.9]], 'to': [3.6, 7.9], 'speed': 5.0}], 6.2)
    total = math.hypot(-0.3, 2.1) + math.hypot(-0.2, 2.5) + math.hypot(-1.1, 2.0)
    dur = max(total * 1.5 / 5.0, math.sqrt(6 * total / 14))
    assert wp[0] == [0, 5.2, 1.3] and wp[1] == [1.2, 5.2, 1.3]
    assert abs(wp[-2][0] - round(1.2 + dur, 3)) < 1e-9 and wp[-1] == [6.2, 3.6, 7.9]
    assert all(b[0] >= a[0] for a, b in zip(wp, wp[1:]))


@pytest.mark.skipif(not HAS_NODE, reason='node / template node_modules missing')
def test_build_track_equals_build_play_mts_on_real_specs(tmp_path):
    specs = ['hammer-a-skip', 'ram-a-drop', 'floppy-a-curl', 'chicago-a-take', 'ghost-b-reject']
    for sid in specs:
        sp = os.path.join(REPO, 'template', 'tactical', 'specs', sid + '.spec.json')
        out = tmp_path / (sid + '.json')
        subprocess.run(['node', '--experimental-strip-types', 'scripts/build-play.mts', sp, str(out)], cwd=os.path.join(REPO, 'template'),
                       check=True, capture_output=True)
        ref = load(out)
        spec = load(sp)
        for p in spec['players']:
            legs = [dict(m, kind='hold', t1=m['until']) if 'until' in m else dict(m, kind='move') for m in spec.get('legs', {}).get(p['id'], [])]
            for m in legs:
                if 'at' in m:
                    m['t0'] = m.pop('at')
            got = build_track(p['id'], spec['start'][p['id']], legs, spec['duration'])
            assert len(got) == len(ref['tracks'][p['id']]), (sid, p['id'])
            for g, r in zip(got, ref['tracks'][p['id']]):
                assert all(abs(a - b) <= 1.0001e-3 for a, b in zip(g, r)), (sid, p['id'], g, r)


def test_compile_props_camera_and_overlays(zoom):
    for b in zoom['branches']:
        props = compile_props(zoom, b['id'])
        ep = props['episode']
        shot = ep['shots'][0]
        play = ep['plays'][shot['play']]
        assert shot['remap'] == [[0.0, 0.0], [play['duration'], play['duration']]]
        assert shot['camera'][0]['rig']['type'] == 'orbit' and shot['camera'][-1]['at'] == play['duration']
        types = {o['type'] for o in shot['ov3']}
        assert 'marker' in types and 'screen' in types
        assert not types & {'arrow', 'highlight', 'preset'}  # aliases and presets resolved to engine types
        for o in shot['ov3']:
            assert 0 <= o['from'] < o['to'] <= play['duration'] + 1e-6
    a = {o['type'] for o in compile_props(zoom, 'A')['episode']['shots'][0]['ov3']}
    assert {'closeout', 'shotWindow', 'route', 'ring'} <= a   # closeout preset + aliases
    bb = {o['type'] for o in compile_props(zoom, 'B')['episode']['shots'][0]['ov3']}
    assert {'defSep', 'openSpace', 'shotWindow'} <= bb         # drop preset


# ---------------------------------------------------------------- round trip
ROUND = ['hammer-a-skip', 'e2al50-spain', 'elevator-a-chase', 'ram-b-blitz', 'ghost-b-reject', 'hornsdr-roll', 'e2al22-stagger',
         'floppy-b-fade', 'iverson-b-backdoor', 'chicago-a-take', 'e2al50-dhopnr', 'e2al47-iverson', 'pistol-a-under']


@pytest.mark.parametrize('pid', ROUND)
def test_import_compile_roundtrip_is_exact(pid):
    fn = os.path.join(PLAYS, pid + '.json')
    pb = import_plays([fn], 'rt-' + pid.replace('_', '-'), 'RT')
    assert validate_playbook(pb) == []
    assert roundtrip_diff(load(fn), compile_branch(pb, 'A')) == []


def test_roundtrip_from_learn_props_if_available():
    fn = '/tmp/learnreg/props_cur/050.json'
    if not os.path.exists(fn):
        pytest.skip('learn props cache not present')
    pb = import_plays([fn + ':spain'], 'rt-props', 'RT')
    orig = load(fn)['episode']['plays']['spain']
    assert roundtrip_diff(orig, compile_branch(pb, 'A')) == []


def test_roundtrip_detects_a_change():
    fn = os.path.join(PLAYS, 'hammer-a-skip.json')
    pb = import_plays([fn], 'rt', 'RT')
    pb['branches'][0]['movements']['O1'][1]['points'][0][1] += 0.3
    assert 'tracks' in roundtrip_diff(load(fn), compile_branch(pb, 'A'))


def test_importer_semantics_hammer():
    pb = load(os.path.join(REPO, 'playbook', 'hammer.playbook.json'))
    a = pb['branches'][0]
    s = a['screens'][0]
    assert s['screener'] == 'O4' and s['target'] == 'X2' and s['kind'] == 'hammer'
    assert [m['kind'] for m in a['movements']['O1'] if m['kind'] != 'hold'] == ['dribble']
    assert [m['kind'] for m in a['movements']['O4'] if m['kind'] != 'hold'] == ['screen_set']
    assert {e['type'] for e in a['ball']} == {'dribble', 'pass', 'hold', 'shot'}


# ---------------------------------------------------------------- branches
def test_branch_inherits_shares_the_set_until_diverge(zoom):
    A, B = compile_branch(zoom, 'A'), compile_branch(zoom, 'B')
    T = zoom['branches'][1]['diverge_at']
    per = zoom['branches'][1]['diverge_player']
    for pid in A['tracks']:
        Tp = per.get(pid, T)
        t = 0.0
        while t <= Tp:
            a, b = _pos_at(A['tracks'][pid], t), _pos_at(B['tracks'][pid], t)
            assert math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-9, (pid, t)
            t += 0.05
    for pid in ('X2', 'X5', 'O2'):
        assert _pos_at(A['tracks'][pid], 4.5) != _pos_at(B['tracks'][pid], 4.5)
    assert A['ball'][0] == B['ball'][0]                # the shared possession before the read
    assert A['ball'][-1]['type'] == 'shot' and B['ball'][-1].get('three') is False
    rb = resolve_branch(zoom, 'B')
    assert rb['start'] == zoom['branches'][0]['start'] and rb['guards'] == zoom['branches'][0]['guards']


def test_imported_pairs_are_the_same_set():
    for fn in LIB:
        pb = load(fn)
        ids = {p['id'] for p in pb['players']}
        for b in pb['branches']:
            assert set(compile_branch(pb, b['id'])['tracks']) == ids
            assert b.get('read', {}).get('cue') and b['read'].get('answer')


def test_importer_rejects_a_different_roster(tmp_path):
    p = load(os.path.join(PLAYS, 'hammer-a-skip.json'))
    q = copy.deepcopy(p)
    q['players'] = q['players'][:-1]
    q['tracks'].pop('X5')
    with pytest.raises(ValueError):
        import_plays([p, q], 'bad', 'Bad')


# ---------------------------------------------------------------- timing consistency
@pytest.mark.parametrize('fn', LIB, ids=[os.path.basename(f) for f in LIB])
def test_timing_consistency(fn):
    pb = load(fn)
    for b in pb['branches']:
        p = compile_branch(pb, b['id'])
        D = p['duration']
        for pid, tr in p['tracks'].items():
            assert tr[0][0] == 0 and tr[-1][0] >= D - 1e-9, (pid, b['id'])
            assert all(y[0] >= x[0] - 1e-9 for x, y in zip(tr, tr[1:])), (pid, b['id'])
        prev = None
        for e in p['ball']:
            a, z = (e['from'], e['to']) if e['type'] == 'hold' else (e['t0'], e['t1'])
            assert 0 <= a <= z <= D + 1e-6
            if prev is not None and e['type'] != 'reb' and not e.get('rebound'):
                assert abs(a - prev) <= 0.05, (b['id'], e)
            prev = z
        assert all(-1e-9 <= t <= D + 1e-6 for t in p['marks'].values())
        rb = resolve_branch(pb, b['id'])
        ph = rb.get('phases', [])
        assert all(x['to'] <= y['from'] + 1e-6 for x, y in zip(ph, ph[1:]))


def test_screen_is_stationary_in_compiled_zoom(zoom):
    p = compile_branch(zoom, 'A')
    s = zoom['branches'][0]['screens'][0]
    a, b = _pos_at(p['tracks']['O4'], s['from']), _pos_at(p['tracks']['O4'], s['to'])
    assert a == b


# ---------------------------------------------------------------- engine validator + diagrams
@pytest.mark.skipif(not HAS_NODE, reason='node / template node_modules missing')
def test_zoom_and_miami_pass_the_engine_validator(zoom, tmp_path):
    files = []
    miami = load(os.path.join(REPO, 'playbook', 'miami.playbook.json'))
    for pb in (zoom, miami):
        for b in pb['branches']:
            p = compile_branch(pb, b['id'])
            f = tmp_path / (p['id'] + '.json')
            json.dump(p, open(f, 'w'))
            files.append(str(f))
    r = subprocess.run(['node', '--experimental-strip-types', 'scripts/test-play.mts', *files], cwd=os.path.join(REPO, 'template'),
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]
    assert 'FAIL' not in r.stdout


def test_diagram_spec_and_svg(zoom):
    sys.path.insert(0, os.path.join(REPO, 'docs', 'e2a-learn', 'pilot-resources'))
    from court_svg import render
    for b in zoom['branches']:
        spec = branch_spec(zoom, b['id'])
        assert len(spec['players']) == 10 and sum(p['ball'] for p in spec['players']) == 1
        kinds = {a['type'] for a in spec['arrows']}
        assert {'cut', 'dribble', 'shot'} <= kinds and ('screen' in kinds)
        svg = render(spec)
        assert svg.startswith('<svg') and svg.count('<circle') >= 6
