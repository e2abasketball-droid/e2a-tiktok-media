"""Lab cine2: cut planner, size-aware smart camera (v2), 16:9 mode, episode anchor resolver.
python3 -m pytest -q tools/tests/test_lab_cut_planner.py   (needs node for the engine frame dump; ~2-3 min)"""
import json, math, os, shutil, sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'lab', 'camera'))
import cut_planner as cp  # noqa: E402
import smart_camera as sc  # noqa: E402
from episode_resolve import make_resolver, resolve_episode  # noqa: E402

needs_node = pytest.mark.skipif(shutil.which('node') is None, reason='engine dump needs node')

PLAYS = {  # play, t0, t1, dur
    'horns-rp-a-help': (2.2, 10.3, 8.6),
    'stack-a-three': (1.2, 5.0, None),
    'flex-a-elbow': (0.35, 6.25, None),
}
# narration for the horns range (shot-local seconds): names the screen, the kick-out and the shot
HORNS_WORDS = [{'text': w, 'start': s, 'end': s + 0.3} for w, s in
               [('Watch', 0.4), ('the', 0.75), ('screen', 3.0), ('then', 4.2), ('the', 4.5), ('kick', 5.6), ('out', 5.95),
                ('and', 6.9), ('shoot', 7.3)]]


@pytest.fixture(scope='module')
def plans():
    out = {}
    for pid, (t0, t1, dur) in PLAYS.items():
        out[pid] = cp.plan(pid, t0, t1, dur, HORNS_WORDS if pid == 'horns-rp-a-help' else None, title_until=3.9 if pid == 'horns-rp-a-help' else 0)
    return out


# ------------------------------------------------------------------ pure planning logic (no engine)
def test_cut_candidates_never_in_flight_and_respect_min_shot():
    play = {'ball': [{'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 1.6}, {'type': 'shot', 'player': 'O2', 't0': 3.0, 't1': 4.0}],
            'actions': {'O5': [{'type': 'screen', 'from': 0.5, 'to': 1.0}]}}
    ev, fl = cp.play_events(play, 0, 5)
    clock = cp.Clock([[0, 0], [5, 5]])
    fl_l = [(a, b, ty, s, d) for a, b, ty, s, d in fl]
    cuts = cp.candidate_cuts(ev, clock, fl_l, 5.0, 1.2)
    ts = [c for c, _ in cuts]
    assert 0.5 not in ts                            # screen at 0.5 s: first shot would be < 1.2 s
    assert any(abs(t - 1.7) < 1e-6 for t in ts)     # catch + 0.1
    assert any(abs(t - 2.5) < 1e-6 for t in ts)     # gather before the shot
    assert all(not (1.0 < t < 1.7 - 1e-9) and not (3.0 < t < 4.1 - 1e-9) for t in ts)


def test_word_snap_keeps_cut_out_of_flight():
    play = {'ball': [{'type': 'pass', 'from': 'O1', 'to': 'O2', 't0': 1.0, 't1': 2.0}]}
    ev, fl = cp.play_events(play, 0, 5)
    words = [{'text': 'now', 'start': 1.95, 'end': 2.1}, {'text': 'look', 'start': 2.3, 'end': 2.5}]
    cuts = cp.candidate_cuts(ev, cp.Clock([[0, 0], [5, 5]]), fl, 5.0, 1.2, words)
    assert [c for c, _ in cuts] == [2.3]            # 1.95 is inside the flight -> snapped to the next word start


def test_beats_merge_short_and_same_family():
    ev_l = [{'lt': 2.0, 'kind': 'shot', 'actor': 'O2'}]
    fl = [(0.5, 1.0, 'pass', 'O1', 'O2'), (2.0, 3.0, 'shot', 'O2', 'rim')]
    beats = cp.plan_beats([(1.1, 'catch O2'), (1.5, 'gather O2')], 4.0, ev_l, fl, 1.2)
    assert all(b['b'] - b['a'] >= 1.2 - 1e-9 for b in beats)
    assert all(x['family'] != y['family'] for x, y in zip(beats, beats[1:]))
    assert beats[0]['a'] == 0 and beats[-1]['b'] == 4.0


def test_direction_check_flags_a_180_cut():
    a = {'target': [0, 6, 0.6], 'dist': 18, 'pitch': 56, 'yaw': 0, 'fov': 44}
    b = dict(a, yaw=180)
    line = ((-3.0, 7.0, 1.0), (3.0, 7.0, 1.0))
    assert cp.direction_ok(a, dict(a, yaw=8), line, sc.ASPECTS['9:16'])[0]
    ok, detail = cp.direction_ok(a, b, line, sc.ASPECTS['9:16'])
    assert not ok and not detail['action'] and not detail['court_x']


def test_flatten_keys_reproduce_each_shot_and_cut_cleanly():
    rig = lambda x, d: {'type': 'orbit', 'target': [x, 6, 0.6], 'dist': d, 'pitch': 56, 'yaw': 0, 'fov': 44}
    shots = [{'at': 0.0, 'camera': [{'at': 0, 'rig': rig(0, 18)}, {'at': 2.0, 'rig': rig(1, 19), 'ease': 'linear'}]},
             {'at': 2.0, 'camera': [{'at': 0, 'rig': rig(3, 9)}, {'at': 1.5, 'rig': rig(3.5, 9.5), 'ease': 'linear'}]}]
    keys = cp.flatten_keys(shots, 30)
    play = {'tracks': {}}
    for f in range(0, 105):
        t = f / 30
        s = shots[1] if t > 2.0 + 1e-9 else shots[0]
        exp = sc.cam_at(play, s['camera'], t - s['at'], 0)
        got = sc.cam_at(play, keys, t, 0)
        assert abs(exp['dist'] - got['dist']) < 1e-6 and abs(exp['target'][0] - got['target'][0]) < 1e-6, t


def test_episode_anchor_resolver():
    words = [{'text': 'Watch', 'start': 0.1, 'end': 0.4}, {'text': 'the', 'start': 0.4, 'end': 0.5}, {'text': 'screen.', 'start': 0.5, 'end': 0.9},
             {'text': 'the', 'start': 1.0, 'end': 1.1}, {'text': 'screen', 'start': 1.1, 'end': 1.5}]
    T = make_resolver(words)
    assert T('the screen') == 0.4 and T('the screen#2') == 1.0 and T('the screen>') == 0.9 and abs(T('Watch-0.1') - 0.0) < 1e-9
    assert abs(T('the screen#2>+0.25') - 1.75) < 1e-9


def test_resolve_real_episode_shot():
    s = next(x for x in resolve_episode(os.path.join(ROOT, 'template/tactical/episodes/stack-pick-and-roll.json')) if x['id'] == 'caseA')
    assert s['play_id'] == 'stack-a-three' and s['dur'] > 4 and all(isinstance(k['at'], float) for k in s['camera'])
    assert s['remap'][0][0] == 0 and s['camera'][-1]['at'] <= s['dur'] + 1e-6


# ------------------------------------------------------------------ real plays (engine dump)
@needs_node
@pytest.mark.parametrize('pid', list(PLAYS))
def test_plan_constraints(plans, pid):
    p = plans[pid]
    assert p['checks']['pass'], p['checks']
    shots = p['plan']
    assert len(shots) >= 2                                            # every test play has a pass then a shot: at least one cut
    assert all(s['dur'] >= 1.2 - 1e-6 for s in shots)
    for s in shots[1:]:
        assert not any(f['from'] < s['at'] < f['to'] + cp.CATCH_HOLD - 1e-6 for f in p['flights'])
        assert s['cut_on'].split()[0] in ('catch', 'screen', 'gather')
    assert {s['family'] for s in shots} <= {'elevated', 'player'}
    assert all(sc.FAMILIES[s['chosen']['family']]['approved'] for s in shots)
    assert all(r['pct_out_safe'] == 0 and r['pct_out_frame'] == 0 for r in p['reports'])
    assert all(d['ok'] for d in p['direction_checks'])
    # the tight shot is the one with the shooter and the rim
    last = shots[-1]
    assert last['family'] == 'player' and 'rim' in last['subjects']
    # episode outputs: Tactical3D shots chain in time and remap continuously; flattened keys are time-ordered
    eps = p['shots']
    assert eps[0]['at'] == 0 and all(abs(a['remap'][-1][1] - b['remap'][0][1]) < 1e-3 for a, b in zip(eps, eps[1:]))
    assert all(x['at'] <= y['at'] for x, y in zip(p['keys'], p['keys'][1:]))
    assert sum(1 for k in p['keys'] if k.get('ease') == 'hold') == len(shots) - 1


@needs_node
def test_narration_actors_are_on_screen(plans):
    p = plans['horns-rp-a-help']
    links = p['narration_links']
    assert {l['word'] for l in links} >= {'screen', 'kick', 'shoot'}
    for l in links:
        shot = next(s for s in p['plan'] if s['id'] == l['shot'])
        assert any(a in shot['subjects'] for a in l['actor'].split(','))
    assert p['checks']['narration_ok']


@needs_node
def test_plan_is_deterministic(plans):
    again = cp.plan('stack-a-three', 1.2, 5.0)
    assert json.dumps(again, sort_keys=True) == json.dumps(plans['stack-a-three'], sort_keys=True)


@needs_node
def test_shots_json_feeds_gen_brand3d_props(plans, tmp_path):
    import subprocess
    keys = tmp_path / 'keys.json'
    json.dump({'keys': plans['horns-rp-a-help']['keys']}, open(keys, 'w'))
    out = tmp_path / 'props.json'
    subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools/lab/gen_brand3d_props.py'), os.path.join(ROOT, 'template/src/lab/brands/DEMO_CLUB_01.json'),
                    'lab/brands/DEMO_CLUB_01_crest.png', str(out), '--camera-json', str(keys)], check=True, capture_output=True)
    shot = json.load(open(out))['episode']['shots'][0]
    assert shot['camera'] == plans['horns-rp-a-help']['keys'] and shot['remap'] == [[0, 2.2], [8.6, 10.3]]


# ------------------------------------------------------------------ v2 size-aware + 16:9
@needs_node
def test_v2_core_strict_and_never_smaller_than_v1():
    kw = dict(dur=None, aspect='9:16', subjects='ball,handler,receiver,shooter,screener,rim', families=['elevated'], action_screens=True)
    v1 = sc.solve('stack-a-three', 1.2, 5.0, **kw)
    v2 = sc.solve('stack-a-three', 1.2, 5.0, size_target=0.12, **kw)
    assert v1['report']['pct_out_safe'] == 0
    assert v2['report']['pct_core_out_safe'] == 0 and v2['report']['pct_out_frame'] == 0
    assert v2['report']['player_h_pct_median'] >= v1['report']['player_h_pct_median'] - 0.05
    assert v2['chosen']['mode'] == 'v2' and not v2['report']['digital_zoom']


@needs_node
def test_169_mode_learn():
    r = sc.solve('stack-a-three', 1.2, 5.0, aspect='16:9', subjects='ball,handler,receiver,rim', families=['elevated'])
    rep = r['report']
    assert r['aspect'] == '16:9' and rep['pct_out_safe'] == 0 and rep['pct_out_frame'] == 0
    # player px measured on the 1080-px height of a 16:9 frame
    assert abs(rep['player_px_mean'] - 1080 * rep['player_h_pct_median'] / 100) < 0.35 * rep['player_px_mean']
    p = cp.plan('stack-a-three', 1.2, 5.0, aspect='16:9')
    assert p['checks']['pass'] and p['aspect'] == '16:9'


def test_169_safe_area_is_youtube():
    l, r, t, b = sc.SAFE['16:9']
    assert b >= 0.12 and t >= 0.08 and l == r      # controls + captions bottom, title overlay top, symmetric sides
    assert sc.FRAME_H['16:9'] == 1080 and sc.FRAME_H['9:16'] == 1920


@needs_node
def test_flattened_cut_matches_engine_camera(plans):
    """the ENGINE camera (camera3d.ts camera3At via lab-camera-parity.mts) on the flattened keys shows shot k-1 AT the cut frame
    and shot k one frame later (clean cut, no blend)"""
    import subprocess
    p = plans['horns-rp-a-help']
    s0, s1 = p['plan'][0], p['plan'][1]
    pts = [[0.0, 1.575, 3.05], [2.0, 6.0, 1.0]]
    for lt, shot in ((s1['at'], s0), (s1['at'] + 1 / 30, s1)):
        pt = cp.Clock([[0, p['t0']], [p['dur'], p['t1']]]).pt(lt)
        inp = {'keys': p['keys'], 'lt': lt, 'pt': pt, 'play': p['play'], 'aspect': sc.ASPECTS['9:16'], 'points': pts}
        r = subprocess.run(['node', '--experimental-strip-types', 'scripts/lab-camera-parity.mts'], input=json.dumps(inp), text=True,
                           capture_output=True, cwd=os.path.join(ROOT, 'template'), check=True)
        eng = json.loads(r.stdout)['ndc']
        o = sc.cam_at({}, shot['camera'], lt - shot['at'], pt)
        for e, q in zip(eng, pts):
            x, y, _ = sc.project(o, tuple(q), sc.ASPECTS['9:16'])
            assert abs(e[0] - x) < 1e-3 and abs(e[1] - y) < 1e-3, (lt, e, x, y)


# ------------------------------------------------------------------ Wave D integ2: rim optional in the tight player shot (opt-in)
def test_rim_optional_subjects_pure():
    fl = [(1.0, 1.6, 'shot', 'O2', 'rim')]
    bt_p = {'a': 0.5, 'b': 2.0, 'family': 'player'}
    bt_e = {'a': 0.5, 'b': 2.0, 'family': 'elevated'}
    assert 'rim' in cp.shot_subjects(bt_p, [], fl, [], {})[0]                       # default unchanged
    assert 'rim' not in cp.shot_subjects(bt_p, [], fl, [], {}, rim_optional=True)[0]
    assert 'rim' in cp.shot_subjects(bt_e, [], fl, [], {}, rim_optional=True)[0]     # only the tight family
    words = [{'text': 'rim', 'start': 1.1, 'end': 1.3}]                               # narration names the rim -> still required
    assert 'rim' in cp.shot_subjects(bt_p, [], fl, words, {}, rim_optional=True)[0]


@needs_node
def test_rim_optional_plan_passes_and_default_has_no_key(plans):
    assert 'rim_optional' not in plans['stack-a-three']
    t0, t1, dur = PLAYS['stack-a-three']
    p = cp.plan('stack-a-three', t0, t1, dur, rim_optional=True)
    assert p['rim_optional'] is True and p['checks']['pass']
    assert all('rim' not in s['subjects'] for s in p['plan'] if s['family'] == 'player')


# ------------------------------------------------------------------ Wave E integ3: VI-aware subjects (opt-in)
def test_vi_windows_pad_merge_and_specs_pure():
    w = cp.vi_windows({'X4': [[1.0, 2.0], [2.4, 3.0], [5.0, 5.2]], 'X2': [[0.1, 0.5]]}, pad=0.3, gap=0.3, t_max=5.3)
    assert w == {'X2': [[0.0, 0.8]], 'X4': [[0.7, 3.3], [4.7, 5.3]]}     # padded, clipped at 0 / t_max, close windows merged
    specs = cp.vi_subject_specs(w, 2.0, 4.8)
    assert specs == ['X4@2.000-3.300', 'X4@4.700-4.800']                  # clipped to the shot range, sorted, deterministic
    assert cp.vi_subject_specs(w, 3.4, 4.6) == []


def test_windowed_subject_spec_in_subject_points():
    class T:
        heights = {}
        def pos(self, pid, t):
            return (1.0, 2.0)
    pts = lambda pt: [n for n, _ in sc.subject_points(['X4@2.0-3.0'], T(), {}, pt, 0.0)]
    assert pts(1.9) == [] and pts(2.0) == ['X4@2.0-3.0'] and pts(3.0) == ['X4@2.0-3.0'] and pts(3.1) == []
    # dedup by player id: a windowed X4 next to a plain X4 is one subject
    assert [n for n, _ in sc.subject_points(['X4', 'X4@0-9'], T(), {}, 1.0, 0.0)] == ['X4']


@needs_node
def test_vi_refs_lm_right_v2_matches_vi_layers():
    _, path = sc.load_play('lab-lm-right-v2')
    r = cp.vi_refs(path, ['rotations', 'closeout', 'roles'], 2)
    assert set(r['any']) == {'X2', 'X3', 'X4'}                           # LOW MAN / SPLIT / closeout defenders, never offence
    assert 'X3' in r['refs']['closeout']
    assert r == cp.vi_refs(path, ['rotations', 'closeout', 'roles'], 2)  # deterministic (cached file or recomputed)


@needs_node
def test_vi_subjects_plan_frames_defenders_and_default_unchanged():
    base = cp.plan('lab-lm-right-v2', 1.9, 5.9, 4.0)
    assert 'vi_subjects' not in base and all('@' not in s for sh in base['plan'] for s in sh['subjects'])
    p = cp.plan('lab-lm-right-v2', 1.9, 5.9, 4.0, vi_subjects={'layers': ['rotations', 'closeout', 'roles'], 'budget': 2})
    assert p['checks']['pass'] and p['vi_subjects']['budget'] == 2
    subj = [s for sh in p['plan'] for s in sh['subjects']]
    assert {s.split('@')[0] for s in subj if '@' in s} == {'X2', 'X3', 'X4'}
    # verifier: the windowed defenders are never out of the strict safe area
    assert all(not any('@' in k for k in r['per_subject_out_safe_frames']) for r in p['reports'])
    assert all(r['pct_out_safe'] == 0 for r in p['reports'])
