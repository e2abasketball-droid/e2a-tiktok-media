#!/usr/bin/env python3
"""BSTS V3 TRIAL sound design (E2A Sound Design Standard): public/bsts/v3/trial/events.json. Different palette from the main reel.
  python3 tactical/episodes/bsts/v3/trial/_sfx-bsts-v3-trial.py /tmp/bsts3/trial/props.json   (run from template/)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..', '..', '..'))
props = json.load(open(sys.argv[1]))['episode']
S = {s['id']: s for s in props['shots']}
PLAY = json.load(open(os.path.join(T, 'tactical', 'plays', 'bsts-v3.json')))['marks']
W = json.load(open(os.path.join(D, 'bsts-v3-trial.words.json')))
cut = lambda sid: S[sid]['at']


def at_play(sid, pt):
    rm = S[sid]['remap']
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa <= pt <= pb:
            return round(S[sid]['at'] + a + (b - a) * (pt - pa) / (pb - pa), 3)
    raise ValueError((sid, pt))


ev = [
    {'id': 'hook', 'type': 'HOOK_IMPACT', 'sound': 'impact_hook_sub_b', 't': round(W[0]['start'] - 0.04, 3), 'voice_mode': 'feature', 'priority': 1,
     'gain_db': -4, 'visual': 'GUESS WHO SCORES? title'},
    {'id': 'qmarks', 'type': 'PLAYER_HIGHLIGHT', 'sound': 'click_tag_on', 't': round(cut('q') + 0.3, 3), 'priority': 4, 'gain_db': -8,
     'visual': '? pins pop on the five attackers'},
    {'id': 'nothim', 'type': 'THREAT_TAG', 'sound': 'click_double_select', 't': round(cut('n') + 0.1, 3), 'priority': 4, 'gain_db': -8,
     'visual': 'NOT HIM on the point guard'},
    {'id': 'watch', 'type': 'TACTICAL_TRANSITION', 'sound': 'whoosh_deep_rewind', 't': cut('w'), 'anchor': 'peak', 'priority': 3, 'gain_db': -7,
     'visual': 'back to the start, other sideline'},
    {'id': 'riser', 'type': 'PASS_REVEAL', 'sound': 'riser_3s_subtle', 't': cut('r'), 'anchor': 'end', 'priority': 2, 'gain_db': -7,
     'visual': 'build from the back screen to the reveal'},
    {'id': 'reveal', 'type': 'MUSICAL_RESOLUTION', 'sound': 'resolve_sting_final', 't': at_play('r', PLAY['make']), 'priority': 1,
     'visual': 'the make: THE SCREENER!'},
]
out = {'version': 'BSTS-V3-TRIAL', 'fps': 30, 'density': {'max_events': 10, 'max_impacts': 2},
       'design': 'Quiz palette: sub impact on the question, tag clicks on ? / NOT HIM, rewind whoosh on Watch, subtle riser into the reveal, final sting on the make. No bounces, no squeaks.',
       'voice': os.path.join(T, 'public/bsts/v3/trial/voice.proc.wav'), 'words': os.path.join(D, 'bsts-v3-trial.words.json'),
       'library': os.path.join(T, 'public/sfx/e2a/library.json'), 'duration': round(props['words'][-1]['end'] + props['tail'], 3),
       'events': sorted(ev, key=lambda e: e['t'])}
os.makedirs(os.path.join(T, 'public/bsts/v3/trial'), exist_ok=True)
json.dump(out, open(os.path.join(T, 'public/bsts/v3/trial/events.json'), 'w'), indent=1)
print([(e['id'], e['t']) for e in out['events']])
