"""Innovation Lab S2 wave 2 / bbfix: SCREEN_NOT_SET opt-in generator rule + fixer (tools/lab/motion)."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'motion'))

import feasible as F  # noqa: E402
import screen_set_fix as SF  # noqa: E402
import states as ST  # noqa: E402

PLAYS = os.path.join(REPO, 'template', 'tactical', 'plays')


def load(pid):
    return json.load(open(os.path.join(PLAYS, pid + '.json')))


def test_screen_rule_is_opt_in():
    class M:
        def __init__(self):
            self.pos, self.t, self.wp = (0.0, 0.0), 0.0, [[0.0, 0.0, 0.0]]
    a, b = M(), M()
    assert F.go_feasible(a, 3.0, [(3.0, 0.0)]) == 3.0                      # default: unchanged
    t = F.go_feasible(b, 3.0, [(3.0, 0.0)], screen_contact=3.0, screen_set_lead=0.15)
    assert abs(t - F.screen_arrival(3.0)) < 1e-9 and abs(b.wp[-1][0] - (3.0 - 0.2)) < 1e-6
    pl = F.plan_screen((0, 0), (3, 0), 3.0, t_start=0.5)
    assert pl.feasible and abs(pl.t_arrive - 2.8) < 1e-9


def _same_except_track(a, b, pid):
    for k in a:
        if k in ('id', 'notes', 'tracks'):
            continue
        assert a[k] == b[k], k
    for k in a['tracks']:
        if k != pid:
            assert a['tracks'][k] == b['tracks'][k], k


def test_fixer_clears_screen_not_set_and_touches_only_the_screener():
    for pid, scr, method in (('horns-rp-b-stay-v3', 'O5', 'shift'), ('spain-d-drop', 'O5', 'fly'), ('slip-b-pullup', 'O5', 'shift')):
        P = load(pid)
        assert SF.screen_findings(P)
        Q, log = SF.fix_play(P)
        assert not SF.screen_findings(Q), pid
        assert log and log[0]['ok'] and log[0]['method'].startswith(method), log
        _same_except_track(P, Q, scr)
        # same path: the arrival spot is the same, earlier
        assert ST.analyse(Q)['errors'] <= ST.analyse(P)['errors']


def test_installed_ss_plays_are_new_ids_and_clean():
    for pid in SF.DEFECT_PLAYS:
        p = os.path.join(PLAYS, pid + '-ss.json')
        if pid == 'hammer-b-rim':
            assert not os.path.exists(p)  # qc2 regression: not installed
            continue
        Q = json.load(open(p))
        assert Q['id'] == pid + '-ss'
        assert ST.analyse(Q)['counts']['SCREEN_NOT_SET'] == 0
        assert ST.analyse(load(pid))['counts']['SCREEN_NOT_SET'] == 1   # originals untouched
