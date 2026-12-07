#!/usr/bin/env python3
"""HOW THE 2-3 ZONE REALLY WORKS V2 - TRIAL REEL VARIANT (owner 2026-12-07 12:00Z: "una version muy distinta para reels de prueba").
Same ONE continuous Nathaniel take (never regenerated, never cut), same play, same timings as the V2 master; deliberately different look:
  - every camera rotated by yaw (default 90 = sideline view, court depth across the frame) instead of the baseline view
  - env 'game' (broadcast lighting) instead of 'cinema'
  - question hook (ONE MOVES OR FIVE?), different on-screen titles
  - 3-word sentence-case subtitles, bigger, higher
  - different original music bed (z23/v2/trial/_audio-z23v2-trial.sh, trap_b)
  python3 tactical/episodes/_gen-z23-reel-v2-trial.py --out props.json [--voice z23v2/trial/mix.final.wav] [--yaw 90] [--pitch 40]"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('z23v2', os.path.join(D, '_gen-z23-reel-v2.py'))
V2 = importlib.util.module_from_spec(_s); _s.loader.exec_module(V2)
V1 = V2.V1
TITLES = {('YOUR ZONE IS', 'IN TROUBLE.'): (['ONE MOVES', 'OR FIVE?'], [1]),
          ('FIVE DEFENDERS.', 'ONE CONNECTED DEFENCE.'): (['ONE ZONE.', 'FIVE PIECES.'], [1])}
LABELS = {'WRONG': 'ONLY ONE MOVES', 'MOVE AS ONE': 'ALL FIVE MOVE', 'EVERYONE ADJUSTS': 'THE OTHER FOUR ADJUST',
          'SAME RULES. OTHER SIDE.': 'SAME RULES, OTHER SIDE'}


def build(words, voice, yaw, pitch, fov):
    orig = V1.fit_orbit
    V1.fit_orbit = lambda P, _yaw, _pitch, *a, **k: orig(P, yaw, pitch, *a, **k)
    V2.CAMS['T'] = (pitch, fov)
    props, meta = V2.build(words, voice, cam='T')
    V1.fit_orbit = orig
    ep = props['episode']
    ep['id'] = 'e2a-z23-reel-v2-trial'
    ep['title'] = 'HOW THE 2-3 ZONE REALLY WORKS V2 TRIAL'
    ep['env'] = 'game'
    ep['subtitleCase'] = 'sentence'
    ep['subtitleSize'] = 58
    ep['subtitleY'] = int(os.environ.get('Z23T_SUBY', '1560'))
    n = len(words); groups = []
    for k, t in V2.LINES:
        m = sum(V2.GROUPS[k]); q = -(-m // 3); base, extra = divmod(m, q)
        groups += [base + (1 if i < extra else 0) for i in range(q)]
    assert sum(groups) == n
    ep['subtitleGroups'] = groups
    for s in ep['shots']:
        for it in s['screen']:
            if it.get('type') == 'title':
                nl = TITLES.get(tuple(it['lines']))
                if nl:
                    it['lines'], it['gold'] = nl
            if it.get('type') == 'chip' and it.get('text') in LABELS:
                it['text'] = LABELS[it['text']]
    meta['trial'] = {'yaw': yaw, 'pitch': pitch, 'fov': fov}
    return props, meta


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='z23v2/trial/mix.final.wav')
    ap.add_argument('--yaw', type=float, default=90); ap.add_argument('--pitch', type=float, default=40)
    ap.add_argument('--fov', type=float, default=44)
    a = ap.parse_args()
    props, meta = build(json.load(open(V2.WORDS)), a.voice, a.yaw, a.pitch, a.fov)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta)[:600])
