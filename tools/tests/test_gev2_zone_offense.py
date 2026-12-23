"""E2A Graphics Engine V2.1: the 2-1-2 zone (coverage `zone212`), one play with three reads out of one base file, and the reel format made with them (pieces/reads.py + reads_audio.py,
one story file per reel).

    python3 -m pytest -q tools/tests/test_gev2_zone_offense.py"""
import json
import math
import os
import re
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path[:0] = [os.path.join(REPO, 'tools', 'gev2', 'tactics'), os.path.join(REPO, 'tools', 'gev2'), os.path.join(REPO, 'tools')]
import scenario as SC  # noqa: E402
import spacing as SP  # noqa: E402

READS = ('cut', 'three', 'inside')
ANIM = os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')
have = all(os.path.exists(f'{ANIM}/gev2-z212-{k}.anim.json') for k in READS)
_P = {}


def play(k):
    if k not in _P:
        p = json.load(open(f'{REPO}/template/tactical/plays/gev2-z212-{k}.json'))
        _P[k] = (p, SP.State(p), p['marks'])
    return _P[k]


def dist(k, a, b, t):
    _, S, m = play(k)
    i = S.k(m[t] if isinstance(t, str) else t)
    return abs(S.P[a][i] - S.P[b][i])


# ---- the base file
def test_a_branch_adds_to_the_base_and_changes_only_what_it_names():
    base = json.load(open(f'{SC.SCEN}/base/gev2-z212.json'))
    for k in READS:
        s = SC.load(f'{SC.SCEN}/gev2-z212-{k}.json')
        ids = [a['id'] for a in s['actions']]
        assert len(ids) == len(set(ids)) and ids[:len(base['actions'])] == [a['id'] for a in base['actions']]
        assert s['offence'] == base['offence'] and s['defence'] == base['defence'] and s['coverage']['scheme'] == 'zone212'
        assert len(s['expect']) > len(base['expect'])
    s = SC.load(f'{SC.SCEN}/gev2-z212-three.json')
    a, b = next(x for x in s['actions'] if x['id'] == 's2'), next(x for x in base['actions'] if x['id'] == 's2')
    assert {q for q in b if a[q] != b[q]} == {'leave'}


@pytest.mark.parametrize('k', READS)
def test_the_committed_play_is_what_the_engine_builds_and_every_expectation_holds(k):
    spec = SC.load(f'{SC.SCEN}/gev2-z212-{k}.json')
    p, _ = SC.build(spec)
    assert json.loads(json.dumps(p)) == play(k)[0]
    assert SC.validate(p, SC.load(f'{SC.SCEN}/gev2-z212-{k}.json'))['ok']


# ---- one moment, three answers
def test_until_the_decision_the_three_plays_are_one():
    (_, A, m), (_, B, _), (_, C, _) = (play(k) for k in READS)
    for t in [x / 10 for x in range(0, int(m['free'] * 10))]:
        i = A.k(t)
        for who in A.P:
            assert abs(A.P[who][i] - B.P[who][i]) < 0.03 and abs(A.P[who][i] - C.P[who][i]) < 0.03, (who, t)
    assert len({round(play(k)[2]['free'], 2) for k in READS}) == 1


def test_each_read_has_its_reason_in_the_defence():
    # cut: the low man leaves his place for the ball, the middle man does not
    _, S, m = play('cut')
    walk = lambda k, who, a, b: abs(play(k)[1].P[who][play(k)[1].k(play(k)[2][b])] - play(k)[1].P[who][play(k)[1].k(play(k)[2][a])])      # noqa: E731
    assert walk('cut', 'X3', 'free', 'feed.release') > 2.5 and walk('cut', 'X5', 'free', 'feed.release') < 1.2
    # three: both stay
    p, S, m = play('three')
    assert all(walk('three', x, 'free', 'shot.release') < 1.0 for x in ('X3', 'X5'))
    assert min(dist('three', x, 'O1', 'shot.release') for x in ('X1', 'X2', 'X3', 'X4', 'X5')) > 2.4
    # inside: the middle man leaves, the low man stays
    assert walk('inside', 'X5', 'free', 'feed.release') > 2.5 and walk('inside', 'X3', 'free', 'feed.release') < 0.8


def test_he_runs_straight_at_the_ball_and_stops_an_arm_away():
    for k, x in (('cut', 'X3'), ('inside', 'X5')):
        _, S, m = play(k)
        a, b = S.k(m['out']), S.k(m['out.set'])
        P, B = S.P[x], S.P['O1']
        way = P[b] - P[a]
        aim = B[b] - P[a]
        cos = (way * aim.conjugate()).real / abs(way) / abs(aim)
        assert cos > 0.97, (k, cos)                                                # never sideways to a place, always at the man with the ball
        assert 0.9 < abs(P[b] - B[b]) < 1.8


def test_nobody_is_near_the_man_who_finishes():
    assert min(dist('cut', x, 'O3', 'finish.release') for x in ('X1', 'X2', 'X3', 'X4', 'X5')) > 1.6
    assert min(dist('inside', x, 'O5', 'finish.release') for x in ('X1', 'X2', 'X3', 'X4', 'X5')) > 1.6


# ---- the reel (needs the drawn bodies, which live outside of the repository)
STORY = f'{REPO}/tools/gev2/pieces/stories/zone-212-two-screens.json'


def film(**k):
    from gev2.pieces import reads as R
    S, words = R.load(STORY)
    S.update(k.pop('story', {}))
    f = R.Film(S, ANIM, words, **k)
    return f, f.edit(), words


@pytest.mark.skipif(not have, reason='no baked bodies in $GEV2_ANIM')
def test_the_film_fits_its_voice():
    f, e, words = film()
    n = sum(round(s['duration'] * 30) for s in e['shots'])
    assert n == f.cut['end'] == 1122 and f.check() == []
    said = ' '.join(re.sub(r'[^a-z\- ]', '', w['word'].lower()) for w in words)
    for c in f.cues:                                                              # every subtitle is what the voice says, in the seconds in which it says it
        assert re.sub(r'[^a-z\- ]', '', c['text'].replace('\n', ' ').lower()) in said
        assert c['t1'] - c['t0'] > 0.5
    for s in e['shots']:
        K = s['time']
        back = s['cam']['beat'].startswith('back')
        assert all(q[0] > p[0] and ((q[1] <= p[1]) if back else (q[1] >= p[1])) for p, q in zip(K, K[1:]))
        assert s['overrides']['kits'] == {'O': 'white', 'X': 'navy'}
    a, b = (e['shots'][f.at[k]]['camera'][0]['rig'] for k in ('read2', 'read3'))
    assert all(a[k] == b[k] for k in ('target', 'pitch', 'yaw', 'fov')) and abs(a['dist'] / b['dist'] - 1) < 0.02      # one and the same place for the camera at the decision


@pytest.mark.skipif(not have, reason='no baked bodies in $GEV2_ANIM')
def test_the_clean_version_has_no_words_and_no_marks():
    f, e, _ = film(clean=True)
    assert not e['layers'] and not any(s.get('floor') or s.get('fx') or s.get('calm') for s in e['shots']) and sum(round(s['duration'] * 30) for s in e['shots']) == f.cut['card']


@pytest.mark.skipif(not have, reason='no baked bodies in $GEV2_ANIM')
def test_the_same_format_with_two_answers():
    """the story file is the whole difference between two reels: without the second answer the film gets shorter and nothing else has to be written"""
    S = json.load(open(STORY))
    cut = {k: v for k, v in S['cut'].items() if k not in ('back3', 'read3', 'finish3', 'recap3')}
    cut.update(back2=562, read2=575, finish2=680, recap1=749, recap2=777, card=804, end=925)
    subs = [s for s in S['subs'] if s[0] not in ('But', 'The ball-handler', 'a WIDE-OPEN')]
    inside = {**S['reads'][2], 'say': {'who': 'MIDDLE', 'room': ['steps', 25]}}
    f, e, words = film(story={'reads': [S['reads'][0], inside], 'cut': cut, 'subs': subs})
    assert [s['cam']['beat'] for s in e['shots']] == ['hook', 'glimpse', 'promise', 'setup', 'finish1', 'back2', 'read2', 'finish2', 'recap1', 'recap2', 'card']
    assert [i['word'] for i in next(x for x in e['layers'] if x['type'] == 'tracker')['args']['items']] == ['Cut', 'Inside']


def test_the_sounds_exist_and_none_is_banned():
    src = open(f'{REPO}/tools/gev2/pieces/reads_audio.py').read()
    lib = {s['id'] for s in json.load(open(f'{REPO}/template/public/sfx/e2a/library.json'))['sounds']}
    used = set(re.findall(r"sound='(\w+)'", src))
    assert used and used <= lib
    assert not any(b in s for s in used for b in ('bounce', 'squeak', 'crowd'))
    for s in ('net_swish_a', 'net_swish_b'):
        assert os.path.exists(f'{REPO}/template/public/sfx/e2a/11_court/{s}.flac')
