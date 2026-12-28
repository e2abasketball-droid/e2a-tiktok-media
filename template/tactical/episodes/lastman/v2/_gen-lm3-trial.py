#!/usr/bin/env python3
"""THE LAST MAN V003 TRIAL REEL - E2ACinematic props (owner rule 20 Dec 2026: trial reels MUCH more different from the original;
owner order 20 Dec 22:54Z). Same voice take (gen s5B1JzpPkxGTahGByOSW, never regenerated) and the same V003 3D plates (no blink
fix lost), but a different EDIT:
  * cold open on the MISTAKE (coral, "Guess too early... and the wing is wide open."), THEN the challenge hook on the frozen
    state, the drive, the split defender, the right read; ending = "That's how five defenders move as one." on the final state,
    then a short real-speed replay (the master ends real speed -> final state);
  * no big display titles: low navy chips; subtitles at the TOP, typo C; hard cuts (no wipes);
  * other music (E2A library cine-09, no new generation), voice + music only; at encode 6 % punch-in + grade + vignette.
  LM2_TRIAL=1 python3 tactical/episodes/lastman/v2/_gen-lm3-trial.py --out /tmp/lm3/trial/props-trial.json
"""
import argparse, json, os, sys

os.environ['LM2_TRIAL'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lm2_edit as ED  # noqa: E402
import importlib.util  # noqa: E402
_s = importlib.util.spec_from_file_location('cine', os.path.join(HERE, '_gen-lm2-cinematic.py'))
CINE = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CINE)

r3 = lambda x: round(x, 3)
# (trial_from, trial_to, plates_from) - hard cuts into the V003 plates (plates time = master edit time)
SEGS = [(0.000, 5.050, 18.000),   # w1: the guess too early, the pass, the open wing three
        (5.050, 13.300, 0.000),   # h1: frozen state B under the challenge hook
        (13.300, 18.150, 8.250),  # s1: the drive, the low man helps
        (18.150, 23.050, 13.100), # s2: the split defender
        (23.050, 36.000, 23.050), # r1-r4: same situation, read the pass, closeout + recovery, both covered
        (36.000, 39.133, 42.667), # end: final state (both shooters covered)
        (39.133, 43.133, 36.600)] # real speed replay (the chain once)


def build(plates, nosubs=False, stage='all', graded='lm2/trial-graded.mp4'):
    """stage 'base' = the re-ordered plates only (graded in ffmpeg: 6 % punch-in, grade, vignette - so chips and subtitles stay sharp and uncropped);
    stage 'top' = that graded video + subtitles (top, on the band) + chips; 'all' = one pass (no band)."""
    DUR = r3(ED.DUR)
    assert abs(SEGS[-1][1] - DUR) < 1e-6
    for (a, b, _), (a2, _, _) in zip(SEGS, SEGS[1:]):
        assert abs(b - a2) < 1e-6
    segs = [{'type': 'plate', 'from': a, 'to': b, 'src': plates, 'srcFrom': s, 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02} for a, b, s in SEGS]
    W = ED.wt
    chips = []

    def chip(a, b, lines, y=1150):
        for i, l in enumerate(lines):
            chips.append({'from': r3(a + 0.08 * i), 'to': r3(b), 'text': l, 'y': y + i * 96, 'size': 50, 'plate': True})
    chip(0.10, 4.95, ['WRONG READ'])
    chip(5.15, 13.25, ['BASKETBALL IQ TEST'])   # the challenge itself is read in the top subtitles (no chip duplicate)
    chip(23.10, 27.30, ['RIGHT READ'])
    chip(W('Both') - 0.05, 35.95, ['BOTH COVERED'])
    chip(36.05, 39.10, ['HELP · READ · RECOVER'])
    chip(39.18, r3(DUR - 0.05), ['REAL SPEED'])
    chips.append({'from': 39.25, 'to': r3(DUR - 0.05), 'text': 'FOLLOW FOR MORE EUROPEAN BASKETBALL', 'y': 1430, 'size': 36, 'plate': True})
    if stage == 'base':
        chips, nosubs = [], True
    if stage == 'top':
        segs = [{'type': 'plate', 'from': 0.0, 'to': DUR, 'src': graded, 'srcFrom': 0.0, 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.0}]
    S = [] if nosubs else CINE.groups(ED.edit_words(), maxw=6)
    if S and S[0]['text'].startswith('Guess too early and'):   # semantic split of the cold open: the guess | its consequence
        ws = ED.edit_words()
        e = next(w for w in ws if w['text'].strip('.,') == 'early')
        n = next(w for w in ws if w['start'] > e['end'])
        S[0:2] = [{'from': S[0]['from'], 'to': r3(n['start'] - 0.05), 'text': 'Guess too early...'},
                  {'from': r3(n['start'] - 0.05), 'to': S[1]['to'], 'text': 'and the wing is wide open.'}]
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': [], 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': [], 'phases': [], 'clocks': [], 'badges': [], 'theme': CINE.THEME, 'previewTag': None,
            'previewAll': True, 'subY': 300, 'typo': 'C'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--plates', default='lm2/plates.mp4')
    ap.add_argument('--stage', default='all', choices=['all', 'base', 'top'])
    a = ap.parse_args()
    p = build(a.plates, stage=a.stage)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['chips']), 'chips')
    for s in p['subsV4']:
        print(f"  S {s['from']:6.2f}-{s['to']:6.2f} {s['text']}")
