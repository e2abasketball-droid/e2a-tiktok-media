#!/usr/bin/env python3
"""BREAK THE ZONE FROM WITHIN - TRIAL REEL VARIANT (owner 2026-12-06 12:11Z: "una version bastante distinta para reels de prueba").
Same ONE Nathaniel take and fitted timings as the main reel (never regenerated), same validated play; deliberately different look:
  - every camera rotated -90 deg of yaw: E2A_HighMidcourt_TacticalCam family (basket at the TOP, seen from half court)
    instead of the sideline yaw-90 cams; master = HMC preset; slightly higher pitch
  - env 'game' (broadcast lighting) instead of 'cinema'
  - question hook titles (OUTSIDE OR INSIDE? / WHERE'S THE GAP?), 3-word sentence-case subtitles, bigger
  - different original music bed (trap_b, set in btz/trial/_audio-btz-trial.sh)
  python3 tactical/episodes/_gen-btz-reel-trial.py --words tactical/episodes/btz/btz.words.json --voice btz/voice.wav --music btz/trial/music.mp3 --out props.json"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('btzr', os.path.join(D, '_gen-btz-reel.py'))
r = importlib.util.module_from_spec(_s)
_s.loader.exec_module(r)
orb = r.orb
HMC = orb([0.0, 4.6, 0.6], 18.0, 44, 0, 70)          # E2A_HighMidcourt_TacticalCam preset
TITLES = {('STOP',): (['OUTSIDE', 'OR INSIDE?'], [1]),
          ('BREAK IT', 'FROM WITHIN'): (["WHERE'S", 'THE GAP?'], [1]),
          ('BREAK THE', 'FIRST LINE'): (['THROUGH', 'THE FIRST LINE'], [1]),
          ('BREAK THE ZONE', 'FROM WITHIN'): (['2 SCREENS.', '3 PASSES.'], [1])}


def rot(rig):
    rig = dict(rig)
    if rig.get('type') == 'orbit':
        if rig['dist'] >= 17.0:                       # tactical master
            return dict(HMC)
        rig['yaw'] = rig['yaw'] - 90
        rig['pitch'] = min(rig['pitch'] + 6, 56) if rig['pitch'] > 15 else rig['pitch']
        rig['dist'] = round(rig['dist'] * 1.05, 2)
    return rig


def build(words, voice, music):
    props, meta = r.build(words, voice, music)
    ep = props['episode']
    ep['id'] = 'e2a-btz-reel-trial'
    ep['env'] = 'game'
    ep['subtitleCase'] = 'sentence'
    ep['subtitleSize'] = 62
    groups = []
    for _, t in r.LINES:
        n = len(t.split()); k = -(-n // 3); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    ep['subtitleGroups'] = groups
    for s in ep['shots']:
        for k in s['camera']:
            k['rig'] = rot(k['rig'])
        for it in s['screen']:
            if it.get('type') == 'title':
                nl = TITLES.get(tuple(it['lines']))
                if nl:
                    it['lines'], it['gold'] = nl
                    if s['id'] == 'stop':
                        it['size'] = 150
                    if s['id'] == 'close':
                        it['sub'] = 'Follow for more European basketball.'
    return props, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True); ap.add_argument('--voice', default='btz/silence.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta))
