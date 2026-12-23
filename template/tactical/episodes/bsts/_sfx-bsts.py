#!/usr/bin/env python3
"""BOX SCREEN THE SCREENER sound design (SOUND DESIGN SYSTEM v1, CLAUDE.md rule 12): public/bsts/main/events.json, every event
anchored to the EDIT (props: shot cuts, overlay items) or to a real spoken word. 8 events in 32.4 s, voice first.
  python3 tactical/episodes/bsts/_sfx-bsts.py /tmp/bsts/props.json   (run from template/)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..'))
props = json.load(open(sys.argv[1]))['episode']
S = {s['id']: s for s in props['shots']}
W = json.load(open(os.path.join(D, 'bsts-main.words.json')))
PLAY = json.load(open(os.path.join(T, 'tactical', 'plays', 'bsts.json')))['marks']
cut = lambda sid: S[sid]['at']


def item(sid, typ, key=None, val=None, src='screen', k=0):
    xs = [o for o in S[sid][src] if o['type'] == typ and (key is None or o.get(key) == val)]
    return round(S[sid]['at'] + xs[k]['from'], 3)


def at_play(sid, pt):
    """reel time of play time pt inside shot sid (inverse of its remap)"""
    rm = S[sid]['remap']
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa <= pt <= pb:
            return round(S[sid]['at'] + a + (b - a) * (pt - pa) / (pb - pa), 3)
    raise ValueError((sid, pt))


ev = [
    {'id': 'hook', 'type': 'HOOK_IMPACT', 'sound': 'impact_hook_sub_a', 't': round(W[0]['start'] - 0.02, 3), 'voice_mode': 'feature',
     'priority': 1, 'visual': 'SCREEN THE SCREENER! title / first frame'},
    {'id': 'matchcut', 'type': 'TACTICAL_TRANSITION', 'sound': 'whoosh_deep_a', 't': cut('s2'), 'anchor': 'peak', 'priority': 2,
     'gain_db': -3, 'visual': 'flash-forward -> match cut to the box'},
    {'id': 'screens', 'type': 'THREAT_TAG', 'sound': 'click_tag_on', 't': item('s2', 'screenTag', 'n', 1, 'ov3'), 'priority': 4,
     'gain_db': -3, 'visual': 'sequential screen reveal 1 / 2'},
    {'id': 'screener', 'type': 'PLAYER_HIGHLIGHT', 'sound': 'click_precise_a', 't': round(cut('s6') + 0.05, 3), 'priority': 3,
     'gain_db': -3, 'visual': 'second hook: the original screener (gold flash)'},
    {'id': 'backscreen', 'type': 'SCREEN_IMPACT', 'sound': 'impact_soft_screen', 't': at_play('s7', PLAY['bsHit']), 'priority': 2,
     'visual': 'O2 back screen meets X5'},
    {'id': 'lob', 'type': 'PASS_REVEAL', 'sound': 'riser_short_1s', 't': at_play('s8', PLAY['catch5']), 'anchor': 'end', 'priority': 2,
     'gain_db': -2, 'visual': 'lob flight resolves on the catch'},
    {'id': 'finish', 'type': 'MUSICAL_RESOLUTION', 'sound': 'resolve_hit_a', 't': item('s9', 'score'), 'priority': 1,
     'visual': '+2 after the make'},
    {'id': 'takeaway', 'type': 'DECISION_FREEZE', 'sound': 'shutter_soft_b', 't': cut('close'), 'priority': 4, 'gain_db': -4,
     'visual': 'takeaway title THE SCREENER BECOMES THE SCORER'},
]
out = {'version': 'BSTS-MAIN-HIDDEN-FINISHER', 'fps': 30, 'density': {'max_events': 10, 'max_impacts': 2},
       'design': 'Voice first. Sub impact on the hook, one deep whoosh on the flash-forward match cut, click on the screen reveal and on the '
                 'second hook, soft impact on the back screen, short riser into the lob catch, resolution on +2, soft shutter on the takeaway.',
       'voice': os.path.join(T, 'public/bsts/main/voice.proc.wav'), 'words': os.path.join(D, 'bsts-main.words.json'),
       'library': os.path.join(T, 'public/sfx/e2a/library.json'), 'duration': round(props['words'][-1]['end'] + props['tail'], 3),
       'events': sorted(ev, key=lambda e: e['t'])}
json.dump(out, open(os.path.join(T, 'public/bsts/main/events.json'), 'w'), indent=1)
print([(e['id'], e['t']) for e in out['events']])
