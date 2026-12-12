#!/usr/bin/env python3
"""Two Screens V01-V03 sound design (SOUND DESIGN SYSTEM v1): builds public/tsfw4/v{v}/events.json from the cue list the
edit generator writes in its meta (shot cuts, freezes, triggers, makes = real edit moments). One design per version:
  V01 OFFENSIVE ADVANTAGE (hype_a): sub impact, quick whoosh, screen hit, shutter on the poison freeze, threat tag, two option
      accents (they land on the rewind cuts: no separate rewind whoosh), final resolution. Forceful.
  V02 MAKE THE RIGHT READ (trap_b): quiz grammar: soft shutter on every question freeze, a different accent on every answer,
      no rewind whoosh (density). No riser.
  V03 DEFENSIVE DILEMMA (susp_b): cinematic, no boom: deep whoosh hook, soft screen hit, swell when the zone must choose,
      accent_threat on each consequence.
  python3 tactical/episodes/tsfw/v4/_sfx-tsfw4.py 01 meta.json   (run from template/)"""
import json, os, sys
D = os.path.dirname(os.path.abspath(__file__)); T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
v, meta = sys.argv[1], json.load(open(sys.argv[2]))
Q = {}
for k, t in meta['sfx']:
    Q.setdefault(k, []).append(t)
ev = []


def add(i, typ, snd, t, pr=3, g=None, **kw):
    e = {'id': i, 'type': typ, 'sound': snd, 't': round(t, 3), 'priority': pr, **kw}
    if g is not None:
        e['gain_db'] = g
    ev.append(e)


if v == '01':
    add('hook', 'HOOK_IMPACT', 'impact_hook_sub_a', 0.0, 1, voice_mode='feature', visual='flash-forward 1, frame 0')
    add('flash2', 'GRAPHIC_MOVE', 'whoosh_quick_a', Q['whoosh'][0], 4, -4, visual='cut to flash-forward 2')
    add('screens', 'SCREEN_IMPACT', 'impact_soft_screen', Q['screen'][0], 2, visual='both screens land together')
    add('poison', 'DECISION_FREEZE', 'shutter_a', Q['tick'][-1], 3, -2, visual='freeze + ? on X3 / X5')
    add('x3out', 'THREAT_TAG', 'click_tag_on', Q['threat'][0], 4, -3, visual='X3 jumps out (red)')
    add('read1', 'OPTION_ACCENT', 'accent_option_1', Q['hit'][1], 3, -2, visual='layup, tab 1')
    add('read2', 'OPTION_ACCENT', 'accent_option_2', Q['hit'][2], 3, -2, visual='three, tab 2')
    add('final', 'FINAL_REVEAL', 'resolve_hit_d', Q['final'][0], 2, visual='dive finish at the rim, tab 3')
    design = 'V01 aggressive: impact, quick whoosh, screen hit, shutter, threat tag, two accents, final hit'
elif v == '02':
    add('hook', 'HOOK_IMPACT', 'impact_hook_sub_b', 0.0, 1, -2, voice_mode='feature', visual='POV, YOU tag')
    add('screens', 'SCREEN_IMPACT', 'impact_soft_screen', Q['screen'][0], 3, -2, visual='both screens free O1')
    for n, (t, snd) in enumerate(zip(Q['freeze'], ['shutter_soft_b'] * 3)):
        add(f'q{n + 1}', 'DECISION_FREEZE', snd, t, 2, -1, visual=f'question {n + 1} freeze, YOUR READ?')
    for n, (t, snd) in enumerate(zip(Q['answer'], ['accent_option_1', 'accent_option_2', 'resolve_hit_a'])):
        add(f'a{n + 1}', 'OPTION_ACCENT' if n < 2 else 'MUSICAL_RESOLUTION', snd, t, 2, -2, visual=f'answer {n + 1}, counter {n + 1}/3')
    design = 'V02 quiz: soft shutter on every question, a different accent on every answer; no riser'
else:
    add('hook', 'SPACE_REVEAL', 'whoosh_deep_b', 0.0, 1, -2, visual="defence view, YOU'RE THE DEFENSE")
    add('pinned', 'SCREEN_IMPACT', 'impact_soft_screen', Q['screen'][0], 2, -1, visual='both top defenders pinned')
    add('choose', 'DEFENSIVE_SHIFT', 'transition_soft_swell', Q['tick'][1], 3, -3, visual='the back of the zone has to choose')
    for n, t in enumerate(Q['hit'][:3]):
        add(f'cost{n + 1}', 'OPTION_ACCENT', 'accent_threat', t, 3, -3, visual=f'consequence {n + 1}: the bucket it gives up')
    add('every', 'FINAL_REVEAL', 'reveal_bloom', Q['tick'][2], 3, -4, visual='every answer costs: replays')
    design = 'V03 cinematic, no boom: deep whoosh, soft screen hit, swell, accent_threat on each cost, bloom'
out = {'version': f'TSFW-V{v}', 'fps': 30, 'design': design, 'density': {'max_events': 12, 'max_impacts': 2},
       'voice': os.path.join(T, f'public/tsfw4/v{v}/voice.proc.wav'), 'words': os.path.join(D, f'v{v}.words.json'),
       'library': os.path.join(T, 'public/sfx/e2a/library.json'), 'duration': meta['duration'], 'events': sorted(ev, key=lambda e: e['t'])}
json.dump(out, open(os.path.join(T, f'public/tsfw4/v{v}/events.json'), 'w'), indent=1)
print(v, len(ev), [(e['id'], e['t']) for e in out['events']])
