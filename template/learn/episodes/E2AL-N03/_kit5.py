#!/usr/bin/env python3
"""E2A Learn V005 wave 2 (lessons2, 21 Dec 2026): shared helpers for the new lessons E2AL-N03 / N05 / N06.

* reg()      writes a learn/lib/helpkit.py play exactly like E2AL-016 V3 does (learn/episodes/E2AL-016/plays.py `reg`,
             same smoothing + shared ball rules of playkit.ball_rules) into tactical/plays/<id>.json and records it in
             the episode registry (plays-index.json).
* copy5()    makes a NEW "-v005" copy of an existing play with a documented patch. The original JSON (used by published /
             candidate masters) is never written.
* track ops  small, smooth edits of a copy's tracks (blend an offset in over a window) used by the patches.

Coach frame for new plays (helpkit/playkit): sx metres right of the basket line seen from half court, y from the
baseline, rim (0, 1.575). The engine JSON stores x = -sx.
"""
import copy, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
PLAYS = os.path.join(TPL, 'tactical', 'plays')
sys.path.insert(0, os.path.join(TPL, 'learn', 'lib'))
from playkit import r3, ball_rules  # noqa: E402
from helpkit import smooth_tracks  # noqa: E402


class Registry:
    def __init__(self):
        self.ALL = {}

    def add(self, d, **meta):
        self.ALL[d['id']] = {'title': d['title'], 'duration': d['duration'], 'marks': d.get('marks', {}), **meta}

    def dump(self, path):
        json.dump(self.ALL, open(path, 'w'), indent=1)


def reg(R, p, end=None, still=None, lesson='', post=None, **meta):
    """E2AL-016 `reg` pattern for a helpkit play (smooth tracks, ball rules, v33still), then registry"""
    p.finish(end=end)
    d = p.to_dict()
    d['learnMeta']['closeouts'] = getattr(p, 'closeouts', [])
    d['learnMeta']['lesson'] = lesson
    if still:
        d['v33still'] = still
    keep = [e['player'] for e in d['ball'] if e['type'] == 'layup'] + [c['x'] for c in getattr(p, 'closeouts', [])]
    smooth_tracks(d, keep=keep)
    ball_rules(d)
    if post:
        post(d)
    d['source'] = ('E2A Learn V005 original teaching play (lessons2 branch; learn/lib/helpkit.py + closeout.py on playkit.py, '
                   'the E2AL-016 V3 pattern). REVIEW_REQUIRED (coach).')
    json.dump(d, open(os.path.join(PLAYS, d['id'] + '.json'), 'w'), indent=1)
    R.add(d, **meta)
    return d


def load(pid):
    return json.load(open(os.path.join(PLAYS, pid + '.json')))


def copy5(R, src, new_id, title, patch, why):
    """NEW play new_id = src + patch(d). The source file is only read."""
    d = copy.deepcopy(load(src))
    d['id'] = new_id
    d['title'] = title
    patch(d)
    notes = d.get('notes') or []
    if isinstance(notes, str):
        notes = [notes]
    d['notes'] = notes + [f'V005 copy of {src} (original untouched, still used by its master): {why}']
    d['v005'] = {'copy_of': src, 'fix': why}
    json.dump(d, open(os.path.join(PLAYS, new_id + '.json'), 'w'), indent=1)
    R.add(d, copy_of=src, fix=why)
    return d


def smooth01(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def blend_offset(d, pid, t0, t1, dx, dy):
    """ENGINE-frame offset (dx, dy) blended in smoothly over [t0, t1] and kept after t1 (track samples only)"""
    tr = d['tracks'][pid]
    for w in tr:
        u = smooth01((w[0] - t0) / max(1e-6, t1 - t0)) if w[0] > t0 else 0.0
        w[1] = round(w[1] + dx * u, 4)
        w[2] = round(w[2] + dy * u, 4)
    if len(tr) <= 2:      # a static track has too few samples to blend: densify
        x, y = tr[0][1], tr[0][2]
        n = 40
        d['tracks'][pid] = [[round(d['duration'] * i / n, 4), round(x + dx * smooth01((d['duration'] * i / n - t0) / max(1e-6, t1 - t0)), 4),
                             round(y + dy * smooth01((d['duration'] * i / n - t0) / max(1e-6, t1 - t0)), 4)] for i in range(n + 1)]
