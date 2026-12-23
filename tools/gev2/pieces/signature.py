#!/usr/bin/env python3
"""E2A SIGNATURE V2: the daily teaching reel, 9:16, 17 s, one play, no voice. One command for any play with an intelligence file.

  python3 tools/gev2/pieces/signature.py gev2-spain [--out dir] [--figures 36] [--clip] [--sheet [--every 15] --serve bundle]
writes the plan and the finished edit (cameras, effects, words, sound) and prints what the camera validator thinks of it. Look at a draft in this order:
--figures = sheet of simple figures with every word in its place (1 s), --clip = the same as a moving clip with the finished sound (20 s), both without the
render lock; --sheet = real frames (one hold of the lock). Then `gev2-export.mjs` makes the film.

| shot      | seconds | what the viewer gets                         | why                                                      | camera                                  | text                         |
|-----------|---------|----------------------------------------------|----------------------------------------------------------|-----------------------------------------|------------------------------|
| hook      | 2.0     | the name of the play stands in the hall      | 0.7 s: basketball, E2A, a play begins                    | low, behind the ball handler, travels   | World Type, one short line   |
| cause 1   | 2.0     | the first contact or advantage               | where it starts, near real time, contact on the beat     | elevated, basket in the picture         | event word, line             |
| cause 2   | 2.0     | the contact (or the help) that opens it      | who hits whom, slow after the contact                    | close and low, both bodies in profile   | event word, line             |
| read      | 3.5     | frozen: his real options, one locks in gold  | the decision is the lesson                               | elevated, every option in the picture   | option names, line           |
| payoff    | 3.0     | the pass and the finish, only the ball draws | the reward; the make falls on the climax of the music    | low, runs with the finisher             | none                         |
| replay    | 2.0     | the screen again, from the other side        | why he was free                                          | close, reverse angle, slow              | line                         |
| closing   | 2.0-2.5 | navy, logo, one line of a coach              | the same end every day                                   | -                                       | line                         |

What comes from the play: contacts, who is beaten, who helps, the decision and its options, ball flights, the players of every shot, the closing line (`gev2.target`).
What a person decides: one row of PIECE below (lines and, when the draft asks for it, camera parameters of a beat). Without a row the reel is a draft with default lines.
Music cine-02, 120 beats per minute: one beat = 0.5 s; every cut, contact, lock and make sits on a beat. The piece starts at second 4.0 of the track, so its drop (8.0) is
the cut to the second contact, its next hit (12.0) locks the read and its climax (16.0) is the ball in the net.
"""
import sys
import argparse
import json
import math
import pathlib
import subprocess

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))      # tools/: `common` and `states` by their full names, the Lab has them too
from gev2.pieces.common import R, Play, keys, node, sound, write, writes_at  # noqa: E402

BEAT = 0.5
FPS = 30
SWEEP = 12   # frames of the gold sweep (read -> payoff): the moment time starts again
PACE = 2.0   # the closing card is drawn twice as fast as in a long film: its line stands after 0.6 s
COVER = 0.2  # seconds the navy card needs to slide over the last picture

# one row per play: lines, and camera parameters of a beat (see docs/graphics-engine-v2/CAMERA.md). Everything has a default.
PIECE = {
    'gev2-spain': {
        'word': 'Spain', 'hook': 'Two screens. One lob.',
        'cause1': 'Screen one: on the ball.', 'cause2': 'Screen two: on the big.',
        'read': 'The big is stuck.\nThe roller is free.', 'replay': 'The big never sees it.', 'closing': 'Screen the big, too.',
        # the basket stays on the left from the second screen to the finish; the replay looks from the other side
        'cam': {'cause1': {'yaw': [10, 25]}, 'cause2': {'yaw': -72, 'pitch': 80}, 'read': {'yaw': -25, 'pitch': 56, 'fov': 48}, 'payoff': {'yaw': [-55, -40]}, 'replay': {'yaw': 136, 'pitch': 68, 'fov': 30}},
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


def build(pid):
    p = Play(pid)
    d, end = p.decision(), p.finish
    if not (d and end):
        raise SystemExit(f'{pid}: this reel needs a finish in the play and a decision of the passer (or finisher) in its intelligence file')
    ps = p.last_pass or end
    freeze = round(min(d['t1'], ps['t0']) - 0.06, 3)         # the last moment he can still choose
    led = p.causes(freeze)                                   # what led to it
    if len(led) < 2:
        raise SystemExit(f'{pid}: fewer than two contacts, advantages or helps before the read at {freeze} s')
    a, b = led
    key = p.special()                                        # the contact the play is named after, if there is one
    make = p.made                                            # the ball in the net, as baked
    ball, hero = d['players'][0], end['from']                # who reads, who finishes
    row = {'word': p.raw['concept'].split('-')[0].title(), 'hook': None, 'cause1': say(a), 'cause2': say(b), 'read': f"{GAVE[b['type']]}\n{OPEN[p.option_name(d)]} is open.", 'replay': say(key) if key else 'Again: the finish.', 'closing': p.gev2.get('target', 'Read it. Then play it.'), 'cam': {}, **row_of(pid)}
    pair = lambda e: [e['players'][1], e['players'][0]] if e['type'] == 'screen_impact' else [e['players'][0], e['players'][1]]
    options, receivers = p.options(d)                        # what he can really do, and who has to be in the picture for it
    LOW = {'b': 0.27}                                        # room for a line under the feet

    # ---------------------------------------------------------------- seconds of the reel -> seconds of the play
    a0 = max(0.6, a['t0'] - 0.78)
    b0 = b['t0'] - 0.28 if b['type'] == 'screen_impact' else b['t0'] + 0.1
    a1 = min(a['t0'] + 0.60, b0 + 0.14)
    b1 = p.grounded(max(b['t0'] + 0.47, min(freeze - 0.36, b['t0'] + (0.6 if b['type'] == 'screen_impact' else 1.2))))
    slow_b = keys((0, b0), (0.5, b['t0'] + 0.02), (2.0, b1)) if b['type'] == 'screen_impact' else keys((0, b0), (2.0, b1))
    r0 = p.grounded(min(b1, freeze - 0.3))
    run = 0.5 if freeze - r0 < 0.75 else 1.0                 # clip seconds until time stands still
    hold = 3.5 + SWEEP / 2 / FPS
    half = SWEEP / 2 / FPS
    pay = max(2.5, math.ceil((make - ps['t0']) / 1.1 / BEAT) * BEAT)     # pass to make: slower than real when there is time, never more than a tenth faster
    after = pay + 0.5 + half
    S = []

    def shot(beat, seconds, time, preset, params, why, vfx=(), **more):
        S.append({'anim': p.anim, 'play': f'{R}/template/tactical/plays/{pid}.json', 'style': 'signatureV2', 'duration': round(seconds, 4), 'time': time, 'preset': preset,
                  'params': {**params, **row['cam'].get(beat, {})}, 'cam': {'beat': beat, 'why': why}, 'vfx': list(vfx), **more})
    mark = lambda e, clip: {'effect': EFFECT[e['type']], 'event': e['id'], 'clip': clip}
    ring = {'effect': 'playerRing', 'players': [p.holder(a['t0'])], 'geometry': {'state': 'handler'}}

    # 1 hook: the name of the play stands in the hall behind the baseline, where the camera behind the ball handler looks; from the wing it turns a little toward us
    who = p.holder(max(0.3, a0 - 0.5)) or ball
    x, y = p.at(who, a0 - 0.5)
    view = math.degrees(math.atan2(-x, y - 1.575))
    place = {'at': [0, -1.1]} if abs(view) < 25 else {'at': [round(max(-3.6, min(3.6, 2.675 * math.tan(math.radians(view)))), 2), -1.1], 'yaw': math.copysign(20, view)}
    shot('hook', 2.0, keys((0, max(0.05, a0 - 1.5)), (2.0, a0)), 'behindAttacker', {'ids': [who], 'key': a0 - 0.5, 'pitch': [76, 80], 'fov': 40, 'safe': {'b': 0.3}, 'moves': [{'move': 'orbit', 'by': -8}, {'move': 'pushIn', 'k': 0.1}]}, 'the play begins',
         fx=[{'fx': 'worldType', 'args': {'lines': [row['word']], **place, 'fit': 0.8, 'look': 'signature', 'from': -0.45, 'fitAt': 1.0}}], focus=[{'at': 0, 'on': who, 'aperture': 0.05, 'range': 9}])
    # 2 first cause, near real time, contact on the beat
    shot('cause1', 2.0, keys((0, a0), (1.0, a['t0'] + 0.02), (2.0, a1)), 'elevated', {'ids': p.close([p.holder(a['t0']), *pair(a), pair(b)[0]], a['t0']), 'rim': True, 'yaw': [-60, 60], 'pitch': [56, 66], 'fov': [36, 42], 'safe': LOW, **writes_at(a)}, a['text'],
         [{**ring, 'clip': [0.1, 0.98]}, mark(a, [0.95, 2.0])], focus=[{'at': 0, 'on': 'target', 'aperture': 0.05, 'range': 9}])
    # 3 second cause: who hits whom
    hit = b['type'] == 'screen_impact'
    near = ('screenDetail', {'ids': pair(b), 'key': b['t0'], 'safe': {**LOW, 't': 0.19}}) if hit else ('elevated', {'ids': p.close([p.holder(b['t0']), *pair(b)], b['t0'] + 0.3), 'rim': True, 'yaw': [-60, 60], 'pitch': [60, 70], 'fov': [34, 40], 'safe': LOW, **writes_at(b)})
    shot('cause2', 2.0, slow_b, *near, b['text'], [mark(b, [0.5, 2.0])], focus=[{'at': 0, 'on': 'target', 'aperture': 0.08 if hit else 0.05, 'range': 3 if hit else 9}])
    # 4 the read: time stands still, his real options, one locks
    shot('read', hold, keys((0, r0), (run, freeze), (hold - 0.36, freeze), (hold, ps['t0'] - 0.012)), 'elevated', {'ids': [ball, *receivers], 'rim': True, 'yaw': [-75, 75], 'pitch': [58, 68], 'fov': [36, 42], 'safe': {'b': 0.32}}, d['text'],
         [{'effect': 'decisionTree', 'event': d['id'], 'geometry': {'options': options}, 'clip': [run, hold - 0.12], 'frozen': True, 'on': ['decisionTree', 'passArc'], 'args': {'lock': 2.0 - run, **p.arc(p.last_pass)}, 'light': pair(b) if hit else pair(b)[:1]}], focus=[{'at': 0, 'on': 'target', 'aperture': 0.04, 'range': 12}])
    # 5 the payoff: pass and finish, only the ball draws
    shot('payoff', after, keys((0, ps['t0'] - 0.05), *([(half + (ps['t1'] - ps['t0']) / (make - ps['t0']) * pay, ps['t1'])] if ps is not end else []), (half + pay, make), (after, make + 0.2)), 'sideline', {'ids': [hero], 'yaw': [-75, 75], 'like': {'yaw': 0, 'k': 0}, 'pitch': [76, 82], 'calm': 0.9}, f'{hero} finishes',
         [{'effect': 'ballTrail', 'players': [], 'clip': [0, half + pay], 'calm': False}], focus=[{'at': 0, 'on': hero, 'aperture': 0.07, 'range': 5}])
    # 6 again from the other side: the screen that made it, or the finish when the play has no screen
    back = {'after': False, 'allow': ['line', 'flight'], 'safe': LOW}
    if key:
        shot('replay', 2.0, keys((0, key['t0'] - 0.22), (0.7, key['t0'] + 0.03), (2.0, key['t0'] + 0.36)), 'screenDetail', {'ids': pair(key), 'key': key['t0'], 'yaw': [100, 170], **back}, 'the screen again from the other side',
             focus=[{'at': 0, 'on': 'target', 'aperture': 0.09, 'range': 2.6}])
    elif math.dist(p.at(hero, end['t0']), (0, 1.575)) > 5:       # a shot from outside: the shooter from the front
        shot('replay', 2.0, keys((0, end['t0'] - 0.45), (1.0, end['t0'] + 0.02), (2.0, end['t0'] + 0.4)), 'sideline', {'ids': [hero], 'yaw': [110, 250], 'like': {'yaw': 180, 'k': 0}, 'pitch': [76, 82], **back}, 'the shot again, from the front', focus=[{'at': 0, 'on': hero, 'aperture': 0.08, 'range': 4}])
    else:
        shot('replay', 2.0, keys((0, end['t0'] - 0.3), (0.7, end['t0'] + 0.02), (2.0, make + 0.12)), 'baseline', {'ids': [hero], 'key': end['t0'], **back}, 'the finish again from behind the basket', focus=[{'at': 0, 'on': hero, 'aperture': 0.07, 'range': 4}])
    # 7 closing card: as long as its line needs, on a beat
    card = max(2.0, math.ceil((1.2 / PACE + 0.45 + 0.055 * len(row['closing']) - COVER) / BEAT) * BEAT)
    S.append({'anim': p.anim, 'duration': card, 'still': 'navy', 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 5, 1], 'dist': 12, 'pitch': 60, 'yaw': 0, 'fov': 40}}]})

    # seconds of the piece
    at, start = 0.0, []
    for i, s in enumerate(S):
        start.append(at)
        at += s['duration'] - (SWEEP / FPS if i == 3 else 0)
    t_make = start[4] + half + pay
    cue = lambda i, t0, t1, text: {'t0': round(start[i] + t0, 3), 't1': round(start[i] + t1, 3), 'text': text}
    lines = [(0, 0.25, 1.95, 'hook'), (1, 0.1, 1.95, 'cause1'), (2, 0.1, 1.95, 'cause2'), (3, 0.7, 3.3, 'read'), (5, 0.0, 2.0 - COVER, 'replay')]
    return {
        'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'id': f'signature-{pid}', 'shots': S, 'cuts': [{'after': 3, 'type': 'goldSweep', 'frames': SWEEP}],
        'layers': [{'type': 'subtitles', 'args': {'cues': [cue(i, u, v, row[k]) for i, u, v, k in lines if row[k]]}}, {'type': 'closing', 't0': round(start[6] - COVER, 3), 'args': {'line': row['closing'], 'pace': PACE}}],
        # quiet weight under the picture: a screen lands (only when it is one), time starts again after the read
        'audio': [{'src': 'music/cinematic/cine-02.mp3', 'from': round(16.0 - t_make, 3), 'fadeIn': 0.03, 'fadeOut': 0.7},
                  *[sound('impact_soft_screen', start[i] + c) for i, c, e in ((1, 1.0, a), (2, 0.5, b)) if e['type'] == 'screen_impact'], sound('whoosh_deep_a', start[4] + half, -7.0)],
    }, p


if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('play'), q.add_argument('--out', default='/tmp/gev2/out/sig'), q.add_argument('--serve', default='/tmp/gev2/bundle/v2'), q.add_argument('--sheet', action='store_true'), q.add_argument('--clip', action='store_true'), q.add_argument('--figures', type=int, default=0), q.add_argument('--every', type=int, default=15)
    o = q.parse_args()
    piece, play = build(o.play)
    out = write(piece, pathlib.Path(o.out) / f'signature-{o.play}.json')
    print(node('check', out).rstrip())
    if o.figures:
        print(node('previs', out, out.with_suffix('.fig.jpg'), o.figures, 9))
    if o.clip:
        print(node('previs', out, out.with_suffix('.fig.mp4')))
    if o.sheet:
        subprocess.run(['python3', str(R / 'tools/gev2/edit_frames.py'), str(out), str(out.with_suffix('.jpg')), '--every', str(o.every), '--serve', o.serve], check=True)
