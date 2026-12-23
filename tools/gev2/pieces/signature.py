#!/usr/bin/env python3
"""E2A SIGNATURE V2: the daily teaching reel, 9:16, 17-18 s, one play, no voice. One command for any play with an intelligence file.

  python3 tools/gev2/pieces/signature.py gev2-spain-dunk [--out dir] [--figures 36] [--clip] [--sheet [--every 15] --serve bundle]
writes the plan and the finished edit (cameras, effects, words, sound) and prints what the camera validator thinks of it.

THE NEXT PLAY, in four steps
 1. The play needs its files in `template/tactical/plays/` (play + `.intel.json`) and its bodies (`template/public/gev2/anim/<play>.anim.json`): a finish, a pass or a shot that somebody decides, and
    two events before it (screen, advantage, help, closeout, double team, overload). The generator says which one is missing.
 2. `signature.py <play> --figures 40`: a sheet of simple figures with every word in its place, 1 s, no render lock. `--clip` = the same as a moving clip with the finished sound, 20 s.
 3. Write one row in PIECE: the name for the cover, six short lines, and only where the sheet asks for it the camera of a beat (`'cam': {'read': {'yaw': -5}}`, parameters in docs/graphics-engine-v2/CAMERA.md).
    Without a row the reel is a draft with the default lines of a coach. A version of a play (`gev2-spain-dunk`) uses the row of the play it comes from.
 4. `--sheet` = real frames (one hold of the lock); then `gev2-export.mjs` makes the film.

| shot      | seconds | what the viewer gets                           | why                                                      | camera                                    | text                       |
|-----------|---------|------------------------------------------------|----------------------------------------------------------|-------------------------------------------|----------------------------|
| hook      | 2.0     | the name of the play stands in the hall        | the cover: everything is there in the first frame        | low, close, behind the ball handler       | World Type, one short line |
| cause 1   | 2.0     | the first contact or advantage                 | where it starts, near real time, contact in the middle   | first rows, basket over the play          | event word, line           |
| cause 2   | 2.0     | the contact (or the help) that opens it        | who hits whom: the hit in the middle, at a third of speed | close and low, the two bodies only       | event word, line           |
| read      | 3.7     | frozen: his real options, one locks in gold    | the decision is the lesson; the arc is the real pass     | first rows, both ends of the pass         | option name, two lines     |
| payoff    | 3.2     | the pass and the finish, only the ball draws   | the reward; the make falls on the climax of the music    | low, runs with the finisher               | none                       |
| second    | 1.0     | a dunk once more: his face, his hands, the net | only when the finish is a dunk                           | on the floor under the basket             | none                       |
| replay    | 2.5     | the screen again, from the other side          | why he was free                                          | close, reverse angle, slow                | line                       |
| closing   | 2.0     | navy, logo, one line of a coach                | rises over the last picture: never an empty frame        | -                                         | line                       |

What comes from the play: contacts, who is beaten, who helps, the decision and its options, ball flights, the players of every shot, the closing line (`gev2.target`). Nothing here is a second of
the play or a place on the floor: when the play changes, the reel follows.
Music cine-02, 120 beats per minute: one beat = 0.5 s; every cut, contact, lock and make sits on a beat. The make is second 16.0 of the track (its climax) in every reel, so the read locks on
12.0 and the second contact is cut in on 8.0 (the drop) when the pass takes the usual 2.5 s.
"""
import sys
import argparse
import json
import math
import pathlib
import subprocess

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))      # tools/: `common` and `states` by their full names, the Lab has them too
from gev2.pieces.common import R, Play, clock_whole, keys, node, sound, write, writes_at  # noqa: E402

BEAT = 0.5
FPS = 30
SWEEP = 0    # frames of the gold sweep (read -> payoff). V2.1 cuts hard on the release (the sweep hid the ball leaving the hands), so no frame is shared and every later cut is on its beat again
PACE = 2.0   # the closing card is drawn twice as fast as in a long film
COVER = 0.45  # seconds the navy card needs to rise over the last picture; the logo draws itself during that time, so there is never an empty frame

# one row per play: lines, and camera parameters of a beat (see docs/graphics-engine-v2/CAMERA.md). Everything has a default.
PIECE = {
    'gev2-spain': {
        'word': 'Spain', 'hook': 'Two screens. One lob.',
        'cause1': 'Screen one: on the ball.', 'cause2': 'Screen two: on the big.',
        'read': 'The big is stuck.\nThe roller is free.', 'replay': 'The big never sees it.', 'closing': 'Screen the big, too.',
        # the read of this play is one pass. The corner has a chance too (0.29 against 0.43), but with him in the picture everybody is small (14 % of the height instead of 22 %)
        'options': ['pass O5'],
        # V2.1: the camera of the read goes to the side of the run (every body in its own column), the finish is seen from the side of the jump, the second angle shows face and ring (camera line, round 1)
        'cam': {'cause1': {'yaw': [10, 18]}, 'cause2': {'yaw': -80}, 'read': {'yaw': [-38, -32], 'pitch': [58, 66], 'fov': [32, 36], 'rim': False, 'points': [], 'read': 1.5}, 'payoff': {'yaw': [-74, -58], 'pitch': [82, 88], 'read': 1.6}, 'second': {'yaw': [100, 118], 'read': 1.6}, 'replay': {'yaw': 84}},
    },
}
# default lines: what a coach says about this kind of event
SAY = {('screen_impact', 'ball'): 'First, a ball screen.', ('screen_impact', 'back'): 'Then a back screen.', ('screen_impact', 'hammer'): 'The weak side screen.', ('screen_impact', None): 'A screen frees him.',
       ('advantage', None): 'He beats his man.', ('help_commit', None): 'The help has to come.', ('superiority', 'overload'): 'Overload one side.', ('closeout', None): 'A long way to close out.', ('double_team', None): 'Two on the ball.'}
# default line of the read: what the defence has just given, and what is open because of it
GAVE = {'screen_impact': 'The screen lands.', 'advantage': 'He has a step.', 'help_commit': 'The help has come.', 'superiority': 'They are one short.', 'closeout': 'They come late.', 'double_team': 'Two on the ball.'}
OPEN = {'LOB': 'The lob', 'CORNER': 'The corner', 'WING': 'The wing', 'TOP': 'The top', 'INSIDE': 'Inside', 'SHOT': 'The shot', 'DRIVE': 'The lane', 'FINISH': 'The rim'}
EFFECT = {'screen_impact': 'screenImpact', 'advantage': 'advantagePulse', 'help_commit': 'helpCommit', 'superiority': 'superiority', 'closeout': 'closeoutDistance', 'double_team': 'doubleTeam'}


NUMBER = ['none', 'one', 'two', 'three', 'four', 'five']


def row_of(pid):
    """the row of a play; a version of it (gev2-spain-dunk) uses the row of the play it comes from"""
    return next((PIECE[k] for k in sorted(PIECE, key=len, reverse=True) if pid == k or pid.startswith(k + '-')), {})


def say(e):
    if e['type'] == 'superiority' and (e['type'], e.get('kind')) not in SAY:
        n = e['geometry']['numbers']
        return f'{NUMBER[n[0]].title()} against {NUMBER[n[1]]}.'
    return SAY.get((e['type'], e.get('kind'))) or SAY[(e['type'], None)]


def over_heads(word):
    """metres above the floor at which the word behind the baseline stands in the cover camera, so that the two players in front hide its lower third and no more: a long word has lower letters,
    so it stands higher"""
    F, s = json.loads((R / 'template/src/gev2/edit/anton-outlines.json').read_text()), word.upper()
    wide = (sum(F['g'].get(c, [500])[0] for c in s) + sum(F['k'].get(s[i:i + 2], 0) for i in range(len(s) - 1)) + 0.012 * F['em'] * (len(s) - 1)) / F['cap']      # width in cap heights
    return round(1.87 - 4.6 / wide / 3, 2)


def word_behind(E, p, gap=1.0):
    """the word of the hall faces the cover camera, so one end of it reaches into the court, where a man in the corner would stand inside a letter: the word moves away from the camera until it
    stands `gap` metres behind everybody who can meet it. Its size in the picture stays the same (`fit`)"""
    s = E['shots'][0]
    w = next(x['args'] for x in s['fx'] if x['fx'] == 'worldType')
    k1 = next((k for k in s['camera'] if k['at'] >= w['fitAt']), s['camera'][-1])
    k0 = [k for k in s['camera'] if k['at'] <= w['fitAt']][-1]
    f = (w['fitAt'] - k0['at']) / max(1e-6, k1['at'] - k0['at'])
    r = {n: k0['rig'][n] + (k1['rig'][n] - k0['rig'][n]) * f for n in ('dist', 'pitch', 'yaw', 'fov')}
    aim, yaw, flat = [u + (v - u) * f for u, v in zip(k0['rig']['target'], k1['rig']['target'])], math.radians(r['yaw']), r['dist'] * math.sin(math.radians(r['pitch']))
    view = (math.sin(yaw), -math.cos(yaw))
    eye = (aim[0] - flat * view[0], aim[1] - flat * view[1])
    deep = lambda q: (q[0] - eye[0]) * view[0] + (q[1] - eye[1]) * view[1]
    side = lambda q: abs((q[0] - eye[0]) * view[1] - (q[1] - eye[1]) * view[0]) / max(0.1, deep(q)) / (math.tan(math.radians(r['fov'] / 2)) * 9 / 16)      # 1 = edge of the picture
    t0, t1, wall = s['time'][0][1], s['time'][-1][1], deep(w['at'])
    met = [deep(q) for i in range(9) for q in (p.at(x, t0 + (t1 - t0) * i / 8) for x in p.raw['tracks']) if deep(q) > 0 and side(q) < 1]
    back = max(0.0, max(met, default=0.0) + gap - wall)
    w['at'] = [round(w['at'][0] + back * view[0], 2), round(w['at'][1] + back * view[1], 2)]
    return round(wall + back - max(met, default=0.0), 2)


def tree(p, d, options, ps):
    """arguments of the decision tree for the option he takes: its ring lies where the ball is caught, its arc is the way the ball really flies. Same order as `optionsOf` in vfx/catalogue.ts: the
    one he takes comes last"""
    taken = d['geometry']['taken']
    out = []
    for o in sorted(options, key=lambda o: (o['option'] == taken, -o['value'])):
        to = o['option'][5:] if o['option'].startswith('pass ') else None
        real = to and o['option'] == taken and ps and ps['to'] == to
        out.append({'to': [round(v, 2) for v in p.at(to, ps['t1'])] if real else to or 'rim', 'value': o['value'], 'kind': 'pass' if to else o['option'], 'over': bool(to) and 'overhead' in o.get('why', '')})
    return out


def build(pid):
    p = Play(pid)
    d, end = p.read(), p.finish
    if not (d and end):
        raise SystemExit(f'{pid}: this reel needs a finish in the play and, when nobody passes before it, a decision of the finisher in its intelligence file')
    ps = p.last_pass or end
    freeze = round(min(d['t1'], ps['t0']) - 0.06, 3)         # the last moment he can still choose
    led = p.causes(freeze)                                   # what led to it
    if len(led) < 2:
        raise SystemExit(f'{pid}: fewer than two contacts, advantages or helps before the read at {freeze} s')
    a, b = led
    key = p.special()                                        # the contact the play is named after, if there is one
    make = p.made                                            # the ball in the net, as baked
    ball, hero = d['players'][0], end['from']                # who reads, who finishes
    row = {'word': p.raw['concept'].split('-')[0].title(), 'hook': None, 'cause1': say(a), 'cause2': say(b), 'read': f"{GAVE[b['type']]}\n{OPEN[p.option_name(d)]} is open.", 'replay': say(key) if key else 'Again: the finish.', 'closing': target if len(target := p.gev2.get('target', '')) in range(1, 45) else 'Read it. Then play it.', 'cam': {}, **row_of(pid)}
    pair = lambda e: [e['players'][1], e['players'][0]] if e['type'] == 'screen_impact' else [e['players'][0], e['players'][1]]
    options, receivers = p.options(d)                        # what he can really do, and who has to be in the picture for it
    if row.get('options'):                                   # chosen by a person
        options = [o for o in d['geometry']['options'] if o['option'] in row['options']]
        receivers = [o['option'][5:] for o in options if o['option'].startswith('pass ')]
    LOW = {'b': 0.27}                                        # room for a line under the feet
    screen = lambda e: e['type'] == 'screen_impact'

    # ---------------------------------------------------------------- seconds of the reel -> seconds of the play
    a0 = max(0.6, a['t0'] - 0.78)
    b0 = b['t0'] - 0.34 if screen(b) else b['t0'] + 0.1
    b0 = max(b0, a['t0'] + 0.47) if screen(a) and b['t0'] - a['t0'] > 0.6 else b0      # the first contact is over when the second one begins
    a1 = min(a['t0'] + 0.60, b0 + 0.14)
    b1 = p.grounded(max(b['t0'] + 0.34, min(freeze - 0.36, b['t0'] + (0.36 if screen(b) else 1.2))))
    slow_b = keys((0, b0), (1.0, b['t0'] + 0.02), (1.4, b['t0'] + 0.12), (2.0, b1)) if screen(b) else keys((0, b0), (2.0, b1))    # the hit in the middle of the shot, a third of real speed around it
    r0 = min(b1, freeze - 0.012) if b1 > freeze - 0.3 else p.grounded(freeze - 0.3)      # the clock never runs back at this cut: the same jump twice looks like a mistake
    run = 0.5 if freeze - r0 < 0.75 else 1.0                 # clip seconds until time stands still
    hold = 3.5 + SWEEP / 2 / FPS
    half = SWEEP / 2 / FPS
    pay = max(2.5, math.ceil((make - ps['t0']) / 1.1 / BEAT) * BEAT)     # pass to make: slower than real when there is time, never more than a tenth faster
    after = pay + 0.5 + half
    S = []

    def shot(beat, seconds, time, preset, params, why, vfx=(), **more):
        S.append({'anim': p.anim, 'play': f'{R}/template/tactical/plays/{pid}.json', 'style': 'signatureV2', 'duration': round(seconds, 4), 'time': time, 'shotClock': 18, 'preset': preset,
                  'params': {**params, **row['cam'].get(beat, {})}, 'cam': {'beat': beat, 'why': why}, 'vfx': list(vfx), **more})
    def mark(e, clip, **more):
        word = {'label': {'clip': [0.93, clip[1]], **({'text': 'BALL SCREEN'} if e.get('kind') == 'ball' else {})}} if screen(e) else {}      # the name comes with the hit and stays long enough to be read
        return {'effect': EFFECT[e['type']], 'event': e['id'], 'clip': clip, **word, **more}
    ring = {'effect': 'playerRing', 'players': [p.holder(a['t0'])], 'geometry': {'state': 'handler'}}
    near = {'pitch': [72, 77], 'like': {'pitch': 75}, 'fov': [32, 38], 'goal': 0.34, 'max': 0.5}        # tactical, but from the first rows: the basket stands right over the players, who fill the width

    # 1 hook, the cover of the reel: the name of the play stands behind the baseline, over the boards and over the heads of the ball handler and his man (they hide its lower third); everything is there in the first frame
    who = p.holder(max(0.3, a0 - 0.5)) or ball
    shot('hook', 2.0, keys((0, max(0.05, a0 - 1.5)), (2.0, a0)), 'cover', {'ids': [who], 'key': a0 - 0.7, 'moves': [{'move': 'pushIn', 'k': 0.06}]}, 'the play begins',
         fx=[{'fx': 'worldType', 'args': {'lines': [row['word']], 'at': [0, -2.78], 'z': over_heads(row['word']), 'fit': 0.97, 'maxH': 3.0, 'look': 'signature', 'from': -0.9, 'fitAt': 1.0}}], focus=[{'at': 0, 'on': who, 'aperture': 0.03, 'range': 14}])
    # 2 first cause, near real time, contact on the beat
    shot('cause1', 2.0, keys((0, a0), (1.0, a['t0'] + 0.02), (2.0, a1)), 'elevated', {'ids': p.close([p.holder(a['t0']), *pair(a), pair(b)[0]], a['t0']), 'rim': True, 'yaw': [-60, 60], **near, 'safe': LOW, **writes_at(a)}, a['text'],
         [{**ring, 'clip': [0.1, 0.98]}, mark(a, [0.98, 2.0])], focus=[{'at': 0, 'on': 'target', 'aperture': 0.05, 'range': 9}])
    # 3 second cause: who hits whom. The hit is the middle of the shot, the light on the floor starts with it
    how = ('screenDetail', {'ids': pair(b), 'key': b['t0'], 'pitch': [79, 82], 'fov': [46, 50], 'goal': 0.64, 'max': 0.74, 'min': 0.5, 'push': 0.04, 'safe': {**LOW, 't': 0.185}, 'allow': ['contact']}) if screen(b) else ('elevated', {'ids': p.close([p.holder(b['t0']), *pair(b)], b['t0'] + 0.3), 'rim': True, 'yaw': [-60, 60], **near, 'safe': LOW, **writes_at(b)})
    shot('cause2', 2.0, slow_b, *how, b['text'], [mark(b, [1.0 if screen(b) else 0.5, 2.0])], focus=[{'at': 0, 'on': 'target', 'aperture': 0.07 if screen(b) else 0.05, 'range': 3 if screen(b) else 9}])
    # 4 the read: time stands still, his real options, one locks. The arc is the way the ball really flies, its ring lies where it is caught: both ends of it stay in the picture
    real = ps is not end and d['geometry']['taken'] == f"pass {ps['to']}"
    catch = p.at(ps['to'], ps['t1']) if real else None
    arc = p.real_arc(ps) if real else {}
    seen = list(dict.fromkeys([ball, *receivers, *(x for x in (pair(b) if screen(b) else []) if math.dist(p.at(x, freeze), p.at(ball, freeze)) < 5)]))      # and the two of the screen that opened it
    runs = real and math.dist(catch, p.at(ps['to'], freeze)) > 0.9
    shot('read', hold, keys((0, r0), (run, freeze), (hold - 0.36, freeze), (hold, ps['t0'] - 0.012)), 'elevated', {'ids': seen, 'rim': True, 'yaw': [-75, 75], **near, 'pitch': [70, 75], 'like': {'pitch': 72}, 'safe': {'b': 0.31}, **({'points': [*([round(catch[0] + 0.5 * i, 2), round(catch[1] + 0.5 * j, 2), 0.05] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))), *([arc['to']] if arc else [])]} if real else {}), 'moves': [{'move': 'pushIn', 'k': 0.05, 't0': run}], **({'allow': ['contact']} if screen(b) else {})}, d['text'],
         [{'effect': 'decisionTree', **({'event': d['id']} if d['id'] else {'players': d['players'], 't': [d['t0'], d['t1']]}), 'geometry': {'options': options, 'taken': d['geometry']['taken']}, 'clip': [run, hold - 0.12], 'frozen': True, 'calm': 0.72, 'beat': 'read', 'set': {'decisionTree': {'options': tree(p, d, options, ps if real else None), 'lock': 2.0 - run}, 'passArc': {'lock': 2.0 - run, **arc}}, 'light': pair(b) if screen(b) else pair(b)[:1]},
          *([{'effect': 'ghostRoute', 'players': [ps['to']], 't': [freeze, ps['t1']], 'clip': [run + 0.55, hold - 0.12], 'calm': False, 'beat': 'read'}] if runs else [])], focus=[{'at': 0, 'on': 'target', 'aperture': 0.04, 'range': 12}])
    # 5 the payoff: pass and finish, only the ball draws. The longest and the largest picture
    rim, dunk = math.dist(p.at(hero, end['t0']), (0, 1.575)) < 2.6, bool(end.get('dunk'))
    low = {'like': {'yaw': 0, 'pitch': 84, 'k': 0}, 'pitch': [81, 85], 'fov': [38, 42], 'goal': 0.52, 'max': 0.64, 'safe': {'t': 0.07, 'b': 0.17}} if rim else {'like': {'yaw': 0, 'k': 0}, 'pitch': [76, 82]}
    shot('payoff', after, keys((0, ps['t0'] - 0.05), *([(half + (ps['t1'] - ps['t0']) / (make - ps['t0']) * pay, ps['t1'])] if ps is not end else []), (half + pay, make), (after, make + 0.24)), 'sideline', {'ids': [hero], 'yaw': [-75, 75], 'calm': 0.9, **low, **({'allow': ['contact']} if screen(b) and ps['t0'] < b['t1'] + 0.1 else {})}, f'{hero} finishes',
         [{'effect': 'ballTrail', 'players': [], 'clip': [0, half + pay], 'calm': False, 'set': {'trail': {'seconds': 0.2}}}], focus=[{'at': 0, 'on': hero, 'aperture': 0.06, 'range': 5}])
    # 5b a dunk once more from the floor behind the basket: his face, his hands, the net; the ball goes through on the beat
    other = {'after': False, 'allow': ['line', 'flight', 'contact', 'angle']}
    if dunk:
        shot('second', 1.5, keys((0, make - 0.20), (0.5, make), (1.5, make + 0.40)), 'under', {'ids': [hero], 'key': make, **other}, 'the finish from under the basket', focus=[{'at': 0, 'on': hero, 'aperture': 0.05, 'range': 4}])
    # 6 again from the other side: the screen that made it, or the finish when the play has no screen
    back = {**other, 'safe': {**LOW, 't': 0.1}}
    if key:
        shot('replay', 2.5, keys((0, key['t0'] - 0.30), (1.0, key['t0'] + 0.02), (1.5, key['t0'] + 0.12), (2.5, key['t0'] + 0.30)), 'screenDetail', {'ids': pair(key), 'key': key['t0'], 'yaw': [95, 170], 'pitch': [76, 82], 'fov': [42, 48], 'goal': 0.6, 'max': 0.74, 'min': 0.46, **back}, 'the screen again from the other side',
             [mark(key, [1.0, 2.5], words=False)], focus=[{'at': 0, 'on': 'target', 'aperture': 0.08, 'range': 2.6}])
    elif math.dist(p.at(hero, end['t0']), (0, 1.575)) > 5:       # a shot from outside: the shooter from the front
        shot('replay', 2.5, keys((0, end['t0'] - 0.45), (1.0, end['t0'] + 0.02), (2.5, end['t0'] + 0.5)), 'sideline', {'ids': [hero], 'yaw': [110, 250], 'like': {'yaw': 180, 'k': 0}, 'pitch': [76, 82], **back}, 'the shot again, from the front', focus=[{'at': 0, 'on': hero, 'aperture': 0.08, 'range': 4}])
    else:
        shot('replay', 2.5, keys((0, end['t0'] - 0.3), (1.0, end['t0'] + 0.02), (2.5, make + 0.2)), 'baseline', {'ids': [hero], 'key': end['t0'], **back}, 'the finish again from behind the basket', focus=[{'at': 0, 'on': hero, 'aperture': 0.07, 'range': 4}])
    # 7 closing card: as long as its line needs, on a beat
    card = max(2.0, math.ceil(((1.2 + 0.42) / PACE - COVER + 0.45 + 0.055 * len(row['closing'])) / BEAT) * BEAT)
    S.append({'anim': p.anim, 'duration': card, 'still': 'navy', 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 5, 1], 'dist': 12, 'pitch': 60, 'yaw': 0, 'fov': 40}}]})

    # seconds of the piece
    at, start = 0.0, []
    for i, s in enumerate(S):
        start.append(at)
        at += s['duration']
    t_make, last = start[4] + half + pay, len(S) - 2
    cue = lambda i, t0, t1, text: {'t0': round(start[i] + t0, 3), 't1': round(start[i] + t1, 3), 'text': text}
    lines = [(0, 0.1, 1.95, 'hook'), (1, 0.1, 1.95, 'cause1'), (2, 0.1, 1.95, 'cause2'), (3, 0.7, 3.3, 'read'), (last, 0.05, 2.5 - COVER, 'replay')]
    return {
        'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'id': f'signature-{pid}', 'shots': S, 'cuts': [],                    # hard cut on the release: a sweep here hid the ball leaving the hands
        'layers': [*[{'type': 'replay', 't0': round(start[i] + 0.03, 3), 't1': round(start[i] + S[i]['duration'] - 0.1, 3), 'args': {}} for i in range(5, last + 1)], {'type': 'subtitles', 'args': {'cues': [cue(i, u, v, row[k]) for i, u, v, k in lines if row[k]]}}, {'type': 'closing', 't0': round(start[-1] - COVER, 3), 'args': {'line': row['closing'], 'pace': PACE, 'cover': COVER * PACE, 'logoAt': -0.7}}],
        # quiet weight under the picture: a screen lands (only when it is one), time starts again after the read, the finish from below
        'audio': [{'src': 'music/cinematic/cine-02.mp3', 'from': round(16.0 - t_make, 3), 'fadeIn': 0.03, 'fadeOut': 0.7},
                  *[sound('impact_soft_screen', start[i] + 1.0) for i, e in ((1, a), (2, b)) if screen(e)], sound('whoosh_deep_a', start[4] + half, -7.0), *([sound('impact_hook_sub_b', start[5] + 0.7, -7.0)] if dunk else [])],
    }, p


if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('play'), q.add_argument('--out', default='/tmp/gev2/out/sig'), q.add_argument('--serve', default='/tmp/gev2/bundle/v2'), q.add_argument('--sheet', action='store_true'), q.add_argument('--clip', action='store_true'), q.add_argument('--figures', type=int, default=0), q.add_argument('--every', type=int, default=15)
    o = q.parse_args()
    piece, play = build(o.play)
    out = write(piece, pathlib.Path(o.out) / f'signature-{o.play}.json')
    piece = json.loads(out.read_text())
    print(f'the word stands {word_behind(piece, play)} m behind the farthest player')
    print('\n'.join(clock_whole(piece)) or 'no shot cuts the shot clock')
    out.write_text(json.dumps(piece))
    print(node('check', out).rstrip())
    if o.figures:
        print(node('previs', out, out.with_suffix('.fig.jpg'), o.figures, 9))
    if o.clip:
        print(node('previs', out, out.with_suffix('.fig.mp4')))
    if o.sheet:
        subprocess.run(['python3', str(R / 'tools/gev2/edit_frames.py'), str(out), str(out.with_suffix('.jpg')), '--every', str(o.every), '--serve', o.serve], check=True)
