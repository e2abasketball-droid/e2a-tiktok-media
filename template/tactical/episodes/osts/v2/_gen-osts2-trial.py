#!/usr/bin/env python3
"""ONE SCREEN. TWO WAYS TO SCORE. V002 TRIAL REEL - E2ACinematic props (owner rule 20 Dec 2026: trial reels MUCH more different
from the original). Same voice take A (never regenerated) and the same rendered 3D plates, but a different EDIT:
  * opens cold on READ 02 ("But what if both defenders jump to three?") + its payoff (4 free, extra pass, layup), THEN the hook
    line, the setup and READ 01; recap on other shots (side-on shot = SHOOT, read 02 suspension = PASS, player-height screen);
  * hard cuts only (no wipes), labels as low navy chips (no big display titles), subtitles at the top, typo C;
  * own mix (music from bar 2, no dips, mix B) and, at encode, 6 % punch-in + grade + vignette (final step in final-osts2-trial.sh).
  OSTS2_TRIAL=1 python3 tactical/episodes/osts/v2/_gen-osts2-trial.py --out /tmp/os2/props-trial.json
"""
import argparse, json, os, sys

os.environ['OSTS2_TRIAL'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import osts2_edit as ED  # noqa: E402
import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location('cine', os.path.join(HERE, '_gen-osts2-cinematic.py'))
CINE = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CINE)

r3 = lambda x: round(x, 3)
# (trial_from, trial_to, plates_from): every segment is a hard cut into the master plates (same renders, new order)
SEGS = [(0.00, 4.59, 21.50),   # READ 02 tactical master: both commit, suspension, extra pass
        (4.59, 7.35, 26.09),   # READ 02 finish, player height, layup
        (7.35, 10.60, 0.00),   # the three player-height flashes (screen / shot / pass) under "One screen. Two ways to score."
        (10.60, 24.39, 3.25),  # key + setup (tactical master)
        (24.39, 28.85, 17.04), # READ 01 side-on: the 2 m window, catch and shoot
        (28.85, 30.30, 18.10), # recap SHOOT: the release again, side-on
        (30.30, 32.40, 24.40), # recap PASS: suspension + extra pass
        (32.40, 33.45, 0.00),  # question: the screen at player height
        (33.45, 34.90, 14.20), # question: the screen in the master
        (34.90, 36.20, 15.65)] # CTA: 1 finds 3


def build(plates, nosubs=False):
    DUR = r3(ED.DUR)
    assert abs(SEGS[-1][1] - DUR) < 1e-6
    segs = [{'type': 'plate', 'from': a, 'to': b, 'src': plates, 'srcFrom': s, 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02} for a, b, s in SEGS]
    for (a, b, _), (a2, _, _) in zip(SEGS, SEGS[1:]):
        assert abs(b - a2) < 1e-6
    chips = []
    def chip(a, b, lines):
        for i, l in enumerate(lines):
            chips.append({'from': r3(a + 0.08 * i), 'to': r3(b), 'text': l, 'y': 1120 + i * 96, 'size': 50, 'plate': True})
    W = ED.wt
    chip(0.10, W('Four', 1) - 0.1, ['TWO ON THREE?'])
    chip(W('Four', 1) - 0.1, 7.30, ['4 IS FREE'])
    chip(7.40, 10.55, ['ONE SCREEN.', 'TWO WAYS TO SCORE.'])
    chip(W('Now') - 0.05, W('He') - 0.1, ['WATCH 4'])
    chip(24.45, 28.80, ['READ 01', 'SHOOT'])
    chip(28.90, 30.30, ['SAME ACTION:', 'SHOOT'])
    chip(30.30, 32.40, ['OR PASS'])
    chip(W('How') - 0.1, 34.85, ['HOW WOULD YOU', 'GUARD IT?'])
    chips.append({'from': 34.95, 'to': r3(DUR - 0.05), 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1430, 'size': 36, 'plate': True})
    S = [] if nosubs else CINE.groups(ED.edit_words(), maxw=6)
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': [], 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': [], 'badges': [], 'theme': CINE.THEME, 'previewTag': None,
            'previewAll': True, 'subY': 300, 'typo': 'C'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--plates', default='osts2/plates.mp4')
    a = ap.parse_args()
    p = build(a.plates)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['chips']), 'chips')
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
