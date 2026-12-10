#!/usr/bin/env python3
"""ONE SCREEN. TWO READS. - TRIAL REEL VARIANT (owner 2026-12-06 10:41Z: "una version muy diferente para reels de prueba").
Same ONE Nathaniel take and timings as the main reel (never regenerated), same validated plays; deliberately different look:
  - camera: E2A_HighMidcourt_TacticalCam family (yaw 0, basket at the TOP, from behind half court) instead of the sideline yaw-90 cam
  - detail cams re-aimed from the half-court side; stacked comparison with the high-midcourt camera
  - env 'game' (broadcast lighting) instead of 'cinema'
  - question hook titles (SWITCH OR STAY? / WHAT'S YOUR READ?), punchier 2-word sentence-case subtitles
  - different original music bed (set in _audio-reel-trial.sh)
  python3 tactical/episodes/_gen-offball-reel-trial.py --words tactical/episodes/offball-reel/reel.words.json --voice offball-reel/voice.wav --music offball-reel/trial/music.mp3 --out props.json"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('obr', os.path.join(D, '_gen-offball-reel.py'))
r = importlib.util.module_from_spec(_s)
_s.loader.exec_module(r)
orb = r.orb
HMC = orb([0.0, 4.6, 0.6], 18.0, 44, 0, 70)          # E2A_HighMidcourt_TacticalCam preset
r.TAC = HMC
r.TAC2 = orb([0.1, 4.5, 0.6], 17.4, 43, 4, 70)
r.SCR = orb([3.0, 4.8, 0.6], 12.0, 40, 0, 62)       # engine mirrors x for yaw-0: +x is image left
r.SEAL = orb([1.0, 3.0, 1.0], 9.6, 50, 25, 60)       # from the half-court side, basket in the background
r.SEAL2 = orb([0.9, 2.6, 1.0], 8.8, 52, 35, 60)
r.CUT = orb([0.0, 3.2, 1.0], 10.5, 48, -20, 60)
r.SPLIT = orb([-0.4, 4.2, 0.6], 13.0, 38, 0, 62)
HOOK_T = {'ONE SCREEN.': "SWITCH OR STAY?", 'TWO READS.': "WHAT'S YOUR READ?"}


def build(words, voice, music):
    props, meta = r.build(words, voice, music)
    ep = props['episode']
    ep['id'] = 'e2a-offball-reel-trial'
    ep['env'] = 'game'
    ep['subtitleCase'] = 'sentence'
    ep['subtitleSize'] = 64
    groups = []
    for _, t in r.LINES:                       # per line, at most 3 words per block (main reel: 4)
        n = len(t.split()); k = -(-n // 3); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    groups[:3] = [2, 3, 2]                       # 'One screen.' / 'Two ways to' / 'punish the defence.'
    ep['subtitleGroups'] = groups
    for s in ep['shots']:
        if s['id'] in ('hookA', 'hookB'):
            for it in s['screen']:
                if it.get('type') == 'title':
                    it['lines'] = [HOOK_T.get(x, x) for x in it['lines']]
                    if s['id'] == 'hookA':
                        it['lines'] = ['ONE SCREEN.', 'SWITCH OR STAY?']; it['gold'] = [1]
                    else:
                        it['lines'] = ["WHAT'S", 'YOUR READ?']; it['gold'] = [1]
        # re-aim the hook option-2 end key from the half-court side
        if s['id'] in ('hookB', 'opt2'):
            s['camera'][-1]['rig'] = orb([0.0, 3.0, 1.0], 9.8, 50, -30, 60)
    return props, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True); ap.add_argument('--voice', default='offball-seal/silence.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True); ap.add_argument('--nosubs', action='store_true')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
