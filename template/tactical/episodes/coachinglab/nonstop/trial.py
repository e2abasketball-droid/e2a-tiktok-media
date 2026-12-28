#!/usr/bin/env python3
"""E2A NONSTOP 3v2 -> 2v1: the IG TRIAL version (owner rules 16 Nov + 20 Dec: same voice take, MUCH more different: new hook, cameras, edit, kits, music).

  - voice: the alternative hook recorded at the end of the SAME take ("You shoot it? Then you sprint back. Alone.") comes first, then the take from its start
    up to "practice." (one splice in a pause, nothing regenerated)
  - picture: payoff first (the lay-up, the shooter's sprint from above), the opening shows the start of the rep instead of the lay-up,
    every other camera turned by YAW degrees, the two teams swap shirts, music cine-09 instead of cine-10
    GEV2_ANIM=DIR python3 .../trial.py --out trial.json [--srt x.srt] [--audio /tmp/ns/taudio]
"""
import argparse, copy, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces.coaching_lab import Lab  # noqa: E402
from gev2.pieces.upgrade import upgrade  # noqa: E402
import film as F  # noqa: E402

ALT0, GAP, YAW = 34.86, 0.30, -14           # the alternative hook starts in the pause after "practice."
SWAP = {k: (c, 'X' if t == 'O' else 'O') for k, (c, t) in F.PEOPLE.items()}
ALT_SUBS = ['You shoot it?', 'Then you sprint back.', 'Alone.']


def take_len():
    import subprocess
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{ROOT}/template/public/nonstop/take-nathaniel.mp3'], capture_output=True, text=True).stdout)


D = round(take_len() - ALT0 + GAP, 3)       # the story of the master starts D seconds later


def words():
    w = json.load(open(f'{HERE}/voice/words-tts.json'))
    alt = [{**x, 'start': round(x['start'] - ALT0, 3), 'end': round(x['end'] - ALT0, 3)} for x in w if x['start'] >= ALT0]
    return alt + [{**x, 'start': round(x['start'] + D, 3), 'end': round(x['end'] + D, 3)} for x in F.words()]


class ShiftLab(Lab):
    """the master's story written D seconds later and seen from cameras turned by YAW"""
    shift = 0.0

    def see(self, b, ids, times, yaw, pitch, *a, **k):
        return super().see(b, ids, times, yaw + (YAW if self.shift else 0), pitch, *a, **k)

    def _mv(self, items):
        return [{**g, 'clip': [round(g['clip'][0] + self.shift, 3), round(g['clip'][1] + self.shift, 3)]} for g in items]

    def shot(self, name, t, b, p0, parts, cam, style, why, **k):
        for q in ('floor', 'fx', 'calm', 'labels'):
            if k.get(q):
                k[q] = self._mv(k[q])
        if k.get('run') and self.shift:
            k['run'] = {**k['run'], 'yaw': [(c, y + YAW) for c, y in k['run']['yaw']]}
        return super().shot(name, round(t + self.shift, 3), b, p0, parts, cam, style, why, **k)

    def title(self, t0, t1, *a, **k):
        return super().title(t0 + self.shift, t1 + self.shift, *a, **k)

    def layer(self, type, t0, t1, shot=None, **args):
        return super().layer(type, t0 + self.shift, t1 + self.shift, shot=shot, **args)

    def subtitles(self, texts):
        return super().subtitles(ALT_SUBS + list(texts))


def build(anim, tier=None):
    L = ShiftLab('E2A-NONSTOP-3V2-2V1-V001-TRIAL', SWAP, anim, words(), tier)
    R, C = L.play('cl2-rep'), L.play('ns-2v1')
    ring = lambda ids, state, a, z: {'painter': 'playerRing', 'args': {'ids': ids, 'state': state}, 'clip': [a, z], 'in': 0.2, 'out': 0.2}
    mk, c = R.make, C.M
    # payoff first: the lay-up, then the man who shot it running the whole floor, from above
    L.shot('t_lay', 0, R, mk - 0.9, [('run', mk + 0.15, 0.9)], None, 'social', 'the lay-up: whoever shoots...',
           run={'need': [(0, {'ids': ['O3'], 'rim': True, 'safe': (0.1, 0.1, 0.3, 0.22), 'rest': 0.3})], 'yaw': [(0, 62), (0.9, 50)], 'pitch': [(0, 68)], 'fov': [(0, 36)]}, allow=['replay', 'angle', 'line'], again='the payoff first')
    L.title(0.05, 0.86, ['You *shoot*'], size=220)
    top = L.see(C, ['X3', 'O2', 'O5'], [0.6, 2.6], 6, 34, 32, 'title', extra=[(0, 12, 0)])
    L.shot('t_run', 0.9, C, 0.3, [('run', 3.6, 1.35)], top, 'tactical', '...sprints back alone: the whole run from above', role='aerial', whole=True, push=0.0, people=F.HIDE_B,
           floor=[ring(['X3'], 'defender', 1.0, D)], allow=['replay', 'angle', 'line'], again='the payoff first')
    L.title(0.92, D - 0.05, ['You *sprint back*'], size=190)
    L.shift = D
    F.build(anim, tier, L=L, trial=True)
    return L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True), ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/ns/anim')), ap.add_argument('--srt'), ap.add_argument('--mix'), ap.add_argument('--tier')
    a = ap.parse_args()
    L = build(a.anim, a.tier)
    end, card = F.END + D, F.CARD + D
    e = L.edit(end, card, {'lines': ['Shoot it?', 'Then *run*.', 'Save this drill']})
    e, _ = upgrade(e, 'v3', tier=a.tier)
    for s in e['shots']:
        s['overrides']['court']['banks']['k'] = 4
    if a.mix:
        e['audio'] = [{'src': a.mix, 'from': 0, 'at': 0, 'gainDb': 0}]
    json.dump(e, open(a.out, 'w'))
    if a.srt:
        open(a.srt, 'w').write(L.srt())
    print(a.out, 'D', D, round(sum(s['duration'] for s in e['shots']), 2), 's', len(e['shots']), 'shots')


if __name__ == '__main__':
    main()
