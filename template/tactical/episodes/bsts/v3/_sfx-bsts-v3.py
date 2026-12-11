#!/usr/bin/env python3
"""BOX SCREEN THE SCREENER V3 sound design (E2A Sound Design Standard, owner brief V3): public/bsts/v3/main/events.json.
Purposeful events only, anchored to the EDIT or the PLAY (via the shot remaps). NO ball bounces, NO shoe squeaks. Voice > music > SFX.
  python3 tactical/episodes/bsts/v3/_sfx-bsts-v3.py /tmp/bsts3/props.json   (run from template/)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
props = json.load(open(sys.argv[1]))['episode']
S = {s['id']: s for s in props['shots']}
W = json.load(open(os.path.join(D, '..', 'v2', 'bsts-v2-main.words.json')))
PLAY = json.load(open(os.path.join(T, 'tactical', 'plays', 'bsts-v3.json')))['marks']
cut = lambda sid: S[sid]['at']


def item(sid, typ, key=None, val=None, src='ov3', k=0):
    xs = [o for o in S[sid][src] if o['type'] == typ and (key is None or o.get(key) == val)]
    return round(S[sid]['at'] + max(0.0, xs[k]['from']), 3)


def at_play(sid, pt):
    rm = S[sid]['remap']
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa <= pt <= pb:
            return round(S[sid]['at'] + a + (b - a) * (pt - pa) / (pb - pa), 3)
    raise ValueError((sid, pt))


ev = [
    {'id': 'hook', 'type': 'HOOK_IMPACT', 'sound': 'impact_hook_sub_a', 't': round(W[0]['start'] - 0.04, 3), 'voice_mode': 'feature',
     'priority': 1, 'gain_db': -3, 'visual': 'first frame: O5 (gold) sets the screen (controlled impact)'},
    {'id': 'matchcut', 'type': 'TACTICAL_TRANSITION', 'sound': 'whoosh_quick_a', 't': cut('h2'), 'anchor': 'peak', 'priority': 3,
     'gain_db': -8, 'visual': 'match cut: O5 sets -> O5 cuts'},
    {'id': 'screens', 'type': 'SCREEN_IMPACT', 'sound': 'click_soft_b', 't': at_play('s2b', PLAY['scr1Hit']), 'priority': 4,
     'gain_db': -6, 'visual': 'first screen contact (discreet)'},
    {'id': 'riser', 'type': 'PASS_REVEAL', 'sound': 'riser_2s', 't': cut('s5'), 'anchor': 'end', 'priority': 2, 'gain_db': -6,
     'visual': 'short riser into the decisive screen'},
    {'id': 'backscreen', 'type': 'SCREEN_IMPACT', 'sound': 'impact_soft_screen', 't': at_play('s5', PLAY['bsHit']) if PLAY['bsHit'] <= S['s5']['remap'][-1][1] else at_play('s6', PLAY['bsHit']),
     'priority': 2, 'gain_db': -3, 'visual': 'O2 back screen meets X5'},
    {'id': 'finish', 'type': 'MUSICAL_RESOLUTION', 'sound': 'resolve_hit_a', 't': at_play('s8', PLAY['make']), 'priority': 1,
     'visual': 'the make'},
]
out = {'version': 'BSTS-V3-MAIN', 'fps': 30, 'density': {'max_events': 10, 'max_impacts': 2},
       'design': 'Voice > music > SFX. Controlled hook impact, quiet whoosh on the first match cut, discreet click on the first screen, short riser into the '
                 'decisive back screen, soft screen impact, musical resolution on the make. No bounces, no squeaks.',
       'voice': os.path.join(T, 'public/bsts/v3/main/voice.proc.wav'), 'words': os.path.join(D, '..', 'v2', 'bsts-v2-main.words.json'),
       'library': os.path.join(T, 'public/sfx/e2a/library.json'), 'duration': round(props['words'][-1]['end'] + props['tail'], 3),
       'events': sorted(ev, key=lambda e: e['t'])}
os.makedirs(os.path.join(T, 'public/bsts/v3/main'), exist_ok=True)
json.dump(out, open(os.path.join(T, 'public/bsts/v3/main/events.json'), 'w'), indent=1)
print([(e['id'], e['t']) for e in out['events']])
