#!/usr/bin/env python3
"""E2A SIGNATURE REALISM (Graphics Engine V2.1): one play in 16 s, 9:16, no voice. First the play as it happens, at real speed; then why it worked. One command for any play with an intelligence file.

  export GEV2_ANIM=<folder with the baked bodies>
  python3 tools/gev2/pieces/signature21.py gev2-spain-dunk-b --out <dir> [--figures 48] [--clip] [--sheet [--every 15 | --frames 0,45,90] --serve <bundle>]
writes <dir>/edit.json (cameras, effects, words, sound), then prints what the lint, the camera validator and the continuity judge think of it. No browser, about 15 s.

| shot   | film s      | speed                         | camera                                                                    | what the viewer learns                              | words                     |
|--------|-------------|-------------------------------|---------------------------------------------------------------------------|-----------------------------------------------------|---------------------------|
| hook   | 0.0 - 1.5   | 1.0                           | close and low beside the man with the ball: the ball, his man's face      | the name of the play and what to look for           | World Type, one line      |
| live   | 1.5 - 6.0   | 1.0                           | one take from the ball to the side of the run: both screens, pass, finish | the WHOLE play, cause and result                    | one word per screen       |
| again  | 6.0 - 11.5  | 1.0, 0.28 on the hit, 1.15 s  | one take: beside the hit; round to the front of the free man while time   | why: who gets hit, who is free, where the ball goes | REPLAY, two lines, one    |
|        |             | of stand, 1.0                 | stands still; with him and the ball to his last step                      |                                                     | gold line for the pass    |
| finish | 11.5 - 14.5 | 1.0, 0.28 to 0.4 from the     | the other side of the ring: face, hands, net, and down with him           | the reward                                          | REPLAY                    |
|        |             | take-off to the net, then 1.0 |                                                                           |                                                     |                           |
| card   | 14.5 - 16.0 | -                             | navy                                                                      | what to take home                                   | logo, one line            |

THE CLOCK. Real speed first: the play runs from 5.0 s before the make to 1.0 s after it without a stop. Music cine-02 (120 beats per minute, one beat = 0.5 s) starts at its second 3.0, so the first make falls on
its drop (8.0) and the second one on its climax (16.0), in every reel. Every cut is on a beat and never on a contact or while the ball is in the air.

THE NEXT PLAY. A row in PIECE: the name for the hall and six short lines, and only where the figures ask for it the angles of a shot (`'cam': {'live': {'yaw': (-20, -50)}, 'again0': {'pitch': 78}}`: a whole shot, or one of its looks). Without a row the reel is a draft with
the default words of a coach. Everything else (contacts, who is free, who throws, the way of the ball, the side of the camera) is read from the play, its intelligence file and the baked bodies.
"""
import argparse
import json
import math
import pathlib
import subprocess
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))      # tools/: `common` and `states` by their full names, the Lab has them too
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))      # tools/gev2: anim, for the camera solver
from gev2.pieces.beatfilm import Look, Stage, blend, pchip  # noqa: E402
from gev2.pieces.common import R, Play, clock_whole, keys, node, sound, write  # noqa: E402

FPS, BEAT = 30, 0.5
HOOK, LIVE, AGAIN, FINISH, CARD = 1.5, 4.5, 5.5, 3.0, 1.5      # seconds of the shots, all on beats
MAKE = HOOK + LIVE - 1.0                                       # film second of the first make: the drop of the music
MAKE2 = HOOK + LIVE + AGAIN + 1.5                              # film second of the second one: its climax
CLIMAX = 16.0                                                  # second of the track
SLOW, STAND = 0.28, 1.15                                       # speed on the hit; seconds the time stands still (1.2 at most)
PACE, COVER = 2.6, 0.4                                         # closing card: pace of its drawing, seconds in which the navy rises over the last picture
STYLE = 'socialV21'

# one row per play: words, and angles of a shot where the default is not good enough
PIECE = {
    'gev2-spain': {'word': 'Spain', 'hook': 'Two screens. One dunk.', 'one': 'Screen one.', 'two': 'Screen two.', 'why': 'The big never sees it.', 'read': 'The roller is free.', 'card': 'Screen the big.'},
}
# default words of a coach for a kind of event: while it happens, and what it did (for the replay)
SAY = {'screen_impact': ('Screen.', 'He never sees it.'), 'advantage': ('He is past him.', 'One man is beaten.'), 'help_commit': ('Help.', 'The help has to come.'), 'superiority': ('Overload.', 'They are one short.'),
       'closeout': ('Late.', 'A long way to run.'), 'double_team': ('Two on the ball.', 'Two on the ball.')}


def row_of(pid):
    """the row of a play; a version of it (gev2-spain-dunk-b) uses the row of the play it comes from"""
    return next((PIECE[k] for k in sorted(PIECE, key=len, reverse=True) if pid == k or pid.startswith(k + '-')), {})


def slope(time, c):
    """speed of the play at clip second c"""
    xs, ys = np.array(time, float).T
    return (pchip(xs, ys, c + 0.01) - pchip(xs, ys, c - 0.01)) / 0.02


def after(t0, t1):
    """film seconds from the end of the slow part to the stand: it gets faster and comes to rest"""
    return 0.2 + min(max(0.0, t1 - t0 - 0.05) / 0.45, t1 - t0 + 0.35)


def around(hit, freeze, tail=0.30):
    """play seconds of the slow part around a contact"""
    return hit - 0.10, max(hit + 0.05, min(hit + tail, freeze - 0.06))


def replay_plan(hit, freeze, fly):
    """seconds the time stands still, end of the slow part and seconds of the replay before it: as much as there is room for, less when a long time passes between the hit and the read"""
    for still, tail in ((STAND, 0.30), (STAND, 0.15), (0.9, 0.15), (0.7, 0.05)):
        s0, s1 = around(hit, freeze, tail)
        lead = AGAIN - fly - 0.14 - still - after(s1, freeze) - (s1 - s0) / SLOW - 0.16
        if lead >= 0.2:
            break
    return still, s0, s1, lead


def last_cut(ps, jump, hit, freeze):
    """play second of the cut to the finish: his last step, the ball in both hands, never while it is in the air; earlier when the replay has no room for all of it"""
    s0, s1 = around(hit, freeze)
    room = AGAIN - 0.14 - STAND - after(s1, freeze) - (s1 - s0) / SLOW - 0.5      # play seconds the replay has left after the pass begins
    return max(ps['t1'] + 0.06, min(max(ps['t1'] + 0.1, jump - 0.22), ps['t0'] + room, jump - 0.1))


def times(p, hit, freeze, throw, take, jump):
    """time maps of the four shots (clip second -> play second) and the clip seconds of what happens in the third one"""
    start = max(0.02, p.made - MAKE)                              # real speed: film second = play second minus this
    hook, live = keys((0, start), (HOOK, start + HOOK)), keys((0, start + HOOK), (LIVE, start + HOOK + LIVE))
    # the third shot is written backwards from its end: real speed from the pass to the last step, the stand, the hit, and before it as much of the play at real speed as there is room for
    go = AGAIN - (take - throw) - 0.14                            # time runs again here
    still, slow0, slow1, lead = replay_plan(hit, freeze, take - throw)
    if lead <= 0:
        raise SystemExit(f'the replay has no room for the hit at {hit} s and the read at {freeze} s')
    stand, c0 = go - still, lead + 0.16
    c1 = c0 + (slow1 - slow0) / SLOW                              # the hit is over
    again = [(0, slow0 - 0.1 - lead + 0.01), *([(lead - 0.12, slow0 - 0.21)] if lead > 0.3 else []), (lead, slow0 - 0.1), (c0, slow0), (c0 + (hit - slow0) / SLOW, hit), (c1, slow1), (stand, freeze), (go, freeze), (go + 0.12, throw), (go + 0.3, throw + 0.16), (AGAIN - 0.1, take - 0.1), (AGAIN, take)]
    up, make, fall = max(0.1, jump - 0.04 - take), MAKE2 - HOOK - LIVE - AGAIN, p.made + 0.1      # real speed to the jump, slow from the take-off until the ball is through the net, real speed again
    slow = (p.made - (take + up)) / (make - up)
    end = make + (fall - p.made) / slow
    finish = keys((0, take), (up, take + up), (make, p.made), (end, fall), (end + 0.16, fall + 0.1), (end + 0.36, fall + 0.28), (FINISH - 0.1, fall + 0.18 + FINISH - end - 0.36), (FINISH, fall + 0.28 + FINISH - end - 0.36))
    return {'hook': hook, 'live': live, 'again': keys(*again), 'finish': finish}, {'hit': c0 + (hit - slow0) / SLOW, 'stand': stand, 'go': go}


class Turn:
    """angle a until share u0 of the shot, angle b from share u1: a soft turn, its fastest moment is 1.5 times the average (`ease` of the engine: 2.5 times)"""

    def __init__(self, a, b, u0=0.0, u1=1.0):
        self.v = a, b, u0, u1

    def __call__(self, x):
        a, b, u0, u1 = self.v
        u = np.clip((np.asarray(x, float) - u0) / (u1 - u0), 0, 1)
        return a + (b - a) * u * u * (3 - 2 * u)


class View(Look):
    """a Look whose angles can be a Turn"""

    @staticmethod
    def _curve(v, x):
        return v(x) if isinstance(v, Turn) else Look._curve(v, x)


class Cam:
    """camera of one shot from Looks (who must be in the picture, from where), solved on the drawn bodies for every frame"""

    def __init__(self, pid, time, seconds):
        self.S, self.n = Stage.get(pid), int(round(seconds * FPS))
        xs, ys = np.array(time, float).T
        self.sec, self.t = np.arange(self.n + 1) / FPS, lambda s: np.array([pchip(xs, ys, v) for v in np.asarray(s, float)])

    def keys(self, look, *more):
        """more = (from, to, Look): hands the picture over to the next look between these clip seconds, in one move"""
        for b0, b1, nxt in more:
            look = blend(look, nxt, b0, b1, bpm=60)
        o = look.solve(self.S, self.sec, self.t) if isinstance(look, Look) else look(self.S, self.sec, self.t)
        return [{'at': round(i / FPS, 5), 'ease': 'linear', 'rig': r} for i, r in enumerate(o)]


def hang(p, S, rigs, time, ids, at=0.75):
    """the name of the play hangs behind the two men of the hook: 2 m behind them (nearer or farther if somebody would walk through it), so it turns with them and stays readable while the camera
    walks; its foot is a hand lower than the higher of the two heads"""
    rig = rigs[int(round(at * FPS))]['rig']
    yaw, pitch = math.radians(rig['yaw']), math.radians(rig['pitch'])
    view, flat = np.array([math.sin(yaw), -math.cos(yaw)]), rig['dist'] * math.sin(pitch)
    eye = np.array([*(np.array(rig['target'][:2]) - flat * view), rig['target'][2] + rig['dist'] * math.cos(pitch)])
    ts = [pchip(*np.array(time, float).T, c) for c in np.linspace(0, HOOK, 7)]
    mid = np.mean([p.at(x, ts[3]) for x in ids], 0)[:2]
    free = lambda g: all(np.linalg.norm(np.array(p.at(x, t)[:2]) - mid - g * view - np.clip((np.array(p.at(x, t)[:2]) - mid - g * view) @ (w := np.array([-view[1], view[0]])), -1.1, 1.1) * w) > 0.55 for x in p.raw['tracks'] for t in ts)
    gap = next((g for g in (2.0, 1.8, 2.3, 2.6, 3.0, 3.5, 4.0, 5.0) if free(g)), 2.0)
    spot = mid + gap * view
    heads = S.points([f'{x}:face' for x in ids], np.array([ts[3]]))[0]
    foot = max(eye[2] + (h[2] + 0.1 - eye[2]) * ((spot - eye[:2]) @ view) / max(0.5, (h[:2] - eye[:2]) @ view) for h in heads)
    return {'at': [round(float(v), 2) for v in spot], 'z': round(float(foot) - 0.1, 2), 'fit': 0.86, 'maxH': 1.3, 'fitAt': at}


def build(pid):
    p = Play(pid)
    d, end, ps = p.read(), p.finish, p.last_pass
    if not (d and end and ps):
        raise SystemExit(f'{pid}: this reel needs a finish and the pass before it in the play file')
    freeze = round(min(d['t1'], ps['t0']) - 0.06, 3)              # the last moment he can still choose: the ball goes up
    led = p.causes(freeze)
    if len(led) < 2:
        raise SystemExit(f'{pid}: fewer than two contacts, advantages or helps before the read at {freeze} s')
    one, two = led
    ball, hero = ps['from'], end['from']
    jump = p.marks.get('finish.takeoff', end['t0'] - 0.35)
    take = last_cut(ps, jump, two['t0'], freeze)
    row = {'word': p.raw['concept'].split('-')[0].title(), 'hook': 'See it once. Then why.', 'one': SAY[one['type']][0], 'two': SAY[two['type']][0], 'why': SAY[two['type']][1], 'read': 'Now he is free.', 'card': 'Read it. Play it.', 'cam': {}, **row_of(pid)}
    T, C = times(p, two['t0'], freeze, ps['t0'], take, jump)
    side = -1 if p.at(ball, ps['t0'])[0] < 0 else 1               # the camera stands on the other side of the man who throws, so the man who runs to the ring passes in front of everybody else
    at = np.array([p.at(hero, ps['t1'])[0], p.at(hero, ps['t1'])[1]])
    screener, victim = two['players'][:2]
    spot = lambda x, t: np.array(p.at(x, t)[:2], float)
    t0 = T['hook'][0][1] + HOOK / 2
    man = p.holder(t0) or ball                                    # who has the ball in the hook, and who guards him
    guard = min((x for x in p.raw['tracks'] if x[0] != man[0]), key=lambda x: np.linalg.norm(spot(x, t0) - spot(man, t0)))
    near = lambda who, t, ids, r=6.5: [x for x in dict.fromkeys(ids) if np.linalg.norm(spot(x, t) - spot(who, t)) < r]      # a man on the other side of the court would make everybody else small
    S = []

    def shot(beat, seconds, camera, why, essential, role, **more):
        allow = more.pop('allow', None)
        S.append({'anim': p.anim, 'play': f'{R}/template/tactical/plays/{pid}.json', 'style': STYLE, 'duration': seconds, 'time': T[beat], 'shotClock': p.raw.get('shotClock', 14), 'camera': camera,
                  'cam': {'role': role, 'beat': beat, 'why': why, 'essential': essential, **({'allow': allow} if allow else {})}, **more})

    def look(beat, **k):
        """a Look with the angles of the row, if it has some: for the whole shot (`again`) or for one of its looks (`again1`)"""
        return View(**{**k, **row['cam'].get(beat.rstrip('0123456789'), {}), **row['cam'].get(beat, {})})

    # 1 hook: he moves from the first frame; the ball beside him, the face of his man; the word stands on the boards behind them. The camera walks from the side of the ball to his back
    c = Cam(pid, T['hook'], HOOK)
    rigs = c.keys(look('hook', what=[f'{man}:core', f'{guard}:core', 'ball'], yaw=(-side * 38, -side * 17), pitch=82, fov=40, tall=0.44, wide=0.64, at=(0.49, 0.515), calm=0.8, push=(1.0, 0.95), low=0.7))
    shot('hook', HOOK, rigs, 'the play begins', [{'ids': [man, guard]}], 'hero',
         fx=[{'fx': 'worldType', 'args': {'lines': [row['word']], **hang(p, c.S, rigs, T['hook'], [man, guard]), 'look': 'signature', 'colors': {'glow': 0.5}, 'from': -0.9}}], focus=[{'at': 0, 'on': man, 'aperture': 0.03, 'range': 14}])
    # 2 the whole play once, one take, real speed
    c = Cam(pid, T['live'], LIVE)
    clip = lambda t: t - T['live'][0][1]
    turn = (side * 27, side * 66)                                 # the ball side first, the side of the run at the end: 44 degrees from the hook, 32 from the replay
    a = look('live0', what=[*(f'{x}:core' for x in near(p.holder(one['t0']) or man, one['t0'], [man, *one['players'][:2], victim])), 'ball'], yaw=turn, pitch=77, fov=38, tall=0.62, wide=0.82, at=(0.485, 0.5), calm=1.0, low=0.9)
    b = look('live1', what=[*(f'{x}:core' for x in near(ball, freeze, [ball, hero, victim])), *(f'{x}:chest' for x in near(ball, freeze, [screener])), 'ball'], yaw=turn, pitch=78, fov=38, tall=0.62, wide=0.86, at=(0.5, 0.5), calm=1.0, low=0.9)
    e = look('live2', what=[f'{hero}:core', 'ball', 'rim'], yaw=turn, pitch=81, fov=38, tall=0.64, wide=0.7, at=(0.5, 0.5), calm=1.5, low=0.9)
    shot('live', LIVE, c.keys(a, (clip(one['t0']) - 0.2, clip(ps['t0']) - 0.2, b), (clip(ps['t0']) - 0.3, clip(ps['t1']) + 0.45, e)), 'the whole play as it happens',
         [{'ids': [p.holder(one['t0']) or man, one['players'][0]], 't1': two['t0'] - 0.1}, {'ids': [hero, victim, screener], 't0': two['t0'] - 0.1, 't1': ps['t0']}, {'ids': [hero], 't0': ps['t0']}], 'action')
    # 3 why, one take from the side: the second contact close and slow, the picture opens while time stands still, then with the ball to the free man
    c = Cam(pid, T['again'], AGAIN)
    arc = p.real_arc(ps)
    turn = Turn(side * 98, side * 66, (C['hit'] + 0.2) / AGAIN, (C['stand'] + 0.4) / AGAIN)      # when the hit has been seen the camera goes round to the front of the free man; it is there while time still stands
    a = look('again0', what=[f'{victim}:core', f'{screener}:core'], yaw=turn, pitch=81, fov=36, tall=0.6, wide=0.68, at=(0.45, 0.5), calm=1.0, low=0.8)
    b = look('again1', what=[*(f'{x}:core' for x in near(hero, freeze, [screener, victim, hero])), *(f'{x}:upper' for x in near(hero, freeze, [ball])), 'ball'], yaw=turn, pitch=79, fov=36, tall=0.6, wide=0.8, at=(0.5, 0.52), calm=0.8, low=0.9)
    e = look('again2', what=[f'{hero}:core', 'ball'], yaw=turn, pitch=81, fov=36, tall=0.6, wide=0.7, at=(0.5, 0.5), calm=1.2, low=0.9)
    shot('again', AGAIN, c.keys(a, (C['hit'] + 0.2, C['stand'] + 0.45, b), (C['go'] - 0.1, AGAIN - 0.1, e)), two['text'],
         [{'ids': [screener, victim], 't1': freeze - 0.02}, {'ids': [hero], 't0': freeze - 0.05}], 'action', allow=['contact'],
         vfx=[{'effect': EFFECT.get(two['type'], 'playerRing'), 'event': two['id'], 'clip': [round(C['hit'], 3), round(C['stand'] + 0.1, 3)], 'words': False, 'calm': False}],
         fx=[{'fx': 'passArc', 'args': {'from': ball, 'to': arc.get('to', [*map(float, at), 2.6]), 'taken': True, **({'peak': arc['peak']} if arc else {})}, 'clip': [round(C['stand'] + 0.1, 3), round(AGAIN - 0.1, 3)], 'in': 0.1, 'out': 0.1, 'beat': 'read'}],
         calm=[{'clip': [round(C['stand'] - 0.3, 3), round(C['go'] + 0.3, 3)], 'players': [ball, hero, victim, screener], 'k': 0.6, 'r': 1.35}])
    # 4 the reward from the other side of the ring: his face, his hands, the net, and he lands
    c = Cam(pid, T['finish'], FINISH)
    ring = dict(yaw=Turn(-side * 106, -side * 130, 0.48, 0.9), pitch=(87, 85), fov=42, low=0.5)      # round him while he comes down: his hand would lie on the face of the man beside him
    a = look('finish', what=[[0.1, 1.9, 0.0], 'rim', [0.0, 1.575, 3.75]], tall=0.86, wide=0.7, at=(0.54, 0.48), calm=0.4, **ring)
    b = look('finish1', what=[f'{hero}:core', 'ball'], tall=0.6, wide=0.6, at=(0.5, 0.48), calm=0.8, **ring)
    far = spot(hero, end['t0']) - np.array([0.0, 1.575])
    if np.linalg.norm(far) > 3:                                   # a shot from outside: from the ring to the face of the man who shoots, then with the ball
        front = math.degrees(math.atan2(far[0], -far[1]))
        away = dict(yaw=(front + 26, front + 16), pitch=84, fov=40, low=0.9, calm=1.0)
        a = look('finish', what=[f'{hero}:core', 'ball'], tall=0.56, wide=0.6, at=(0.5, 0.48), **away)
        b = look('finish1', what=[f'{hero}:core', 'ball'], tall=0.7, wide=0.7, at=(0.5, 0.46), **away)
    shot('finish', FINISH, c.keys(a, (MAKE2 - HOOK - LIVE - AGAIN + 0.2, FINISH + 0.2, b)), f'{hero} finishes', [{'ids': [hero]}], 'hero', allow=['line', 'angle'], focus=[{'at': 0, 'on': hero, 'aperture': 0.05, 'range': 5}])
    # 5 the card
    S.append({'anim': p.anim, 'duration': CARD, 'still': 'navy', 'camera': [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 5, 1], 'dist': 12, 'pitch': 60, 'yaw': 0, 'fov': 40}}]})

    r0, f0 = HOOK + LIVE, HOOK + LIVE + AGAIN                      # film seconds of the two shots that show something again
    say = lambda t0, t1, k: {'t0': round(t0, 3), 't1': round(t1, 3), 'text': row[k]}
    n1, n2 = HOOK + clip(one['t0']) - 0.2, HOOK + clip(two['t0']) - 0.02
    cues = [say(0.0, HOOK - 0.04, 'hook'), say(max(HOOK + 0.06, n1), n2 - 0.06, 'one'), say(n2, n2 + 1.15, 'two'), say(r0 + C['hit'] - 0.35, r0 + C['stand'] - 0.02, 'why'), say(r0 + C['stand'] + 0.06, r0 + C['go'] + 0.36, 'read')]
    return {
        'format': 'reel', 'fps': FPS, 'tier': 'PRODUCTION', 'id': f'signature21-{pid}', 'shots': S, 'cuts': [],
        'layers': [{'type': 'replay', 't0': round(r0 + 0.03, 3), 't1': round(r0 + C['stand'] - 0.05, 3), 'args': {'text': 'Replay'}}, {'type': 'replay', 't0': round(f0 + 0.03, 3), 't1': round(f0 + MAKE2 - HOOK - LIVE - AGAIN + 0.3, 3), 'args': {'text': 'Replay'}},
                   {'type': 'subtitles', 'args': {'cues': [q for q in cues if q['text']]}}, {'type': 'closing', 't0': round(HOOK + LIVE + AGAIN + FINISH - COVER, 3), 'args': {'line': row['card'], 'pace': PACE, 'cover': COVER * PACE, 'logoAt': -0.7}}],
        'audio': [{'src': 'music/cinematic/cine-02.mp3', 'from': round(CLIMAX - MAKE2, 3), 'fadeIn': 0.03, 'fadeOut': 0.6},
                  sound('impact_soft_screen', r0 + C['hit']), sound('whoosh_deep_a', r0 + C['go'], -7.0), sound('impact_hook_sub_b', MAKE2, -7.0)],
    }, p


EFFECT = {'screen_impact': 'screenImpact', 'advantage': 'advantagePulse', 'help_commit': 'helpCommit', 'superiority': 'superiority', 'closeout': 'closeoutDistance', 'double_team': 'doubleTeam'}


def speeds(E):
    """seconds of the film at real speed, slow and standing still"""
    out = {'real': 0.0, 'slow': 0.0, 'still': 0.0, 'game': 0.0, 'longest still': 0.0, 'film': sum(s['duration'] for s in E['shots'])}
    for s in E['shots']:
        run = 0.0
        for i in range(0 if s.get('still') else int(round(s['duration'] * FPS))):
            v = slope(s['time'], (i + 0.5) / FPS)
            k = 'still' if v < 0.03 else 'real' if v > 0.9 else 'slow'
            run = run + 1 / FPS if k == 'still' else 0.0
            out[k] += 1 / FPS
            out['game'] += 1 / FPS
            out['longest still'] = max(out['longest still'], run)
    return {k: round(v, 2) for k, v in out.items()}


if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('play'), q.add_argument('--out', default='/tmp/gev2/out/sig21'), q.add_argument('--serve', default='/tmp/gev2/bundle/v21'), q.add_argument('--sheet', action='store_true'), q.add_argument('--clip', action='store_true')
    q.add_argument('--figures', type=int, default=0), q.add_argument('--every', type=int, default=15), q.add_argument('--frames')
    o = q.parse_args()
    piece, play = build(o.play)
    out = write(piece, pathlib.Path(o.out) / 'edit.json')
    piece = json.loads(out.read_text())
    print('\n'.join(clock_whole(piece)) or 'no shot cuts the shot clock')
    out.write_text(json.dumps(piece))
    v = speeds(piece)
    print(f"film {v['film']} s · game {v['game']} s: {v['real'] / v['game']:.0%} at real speed, {v['slow'] / v['game']:.0%} slow, still {v['still']} s ({v['still'] / v['film']:.0%} of the film, longest {v['longest still']} s)")
    print(subprocess.run(['node', 'scripts/gev2-export.mjs', str(out), str(out.with_suffix('.mp4')), '--lint'], cwd=R / 'template', capture_output=True, text=True).stdout.rstrip())
    print(node('check', out).rstrip())
    r = subprocess.run(['node', '--experimental-strip-types', '--no-warnings', '--import', '../tools/lab/ball/json_hook.mjs', 'scripts/gev2-cam.mts', 'continuity', str(out)], cwd=R / 'template', capture_output=True, text=True)
    print(r.stdout.rstrip() or r.stderr[-2000:])
    if o.figures:
        print(node('previs', out, out.with_suffix('.fig.jpg'), o.figures, 9))
    if o.clip:
        print(node('previs', out, out.with_suffix('.fig.mp4')))
    if o.sheet:
        subprocess.run(['python3', str(R / 'tools/gev2/edit_frames.py'), str(out), str(out.with_suffix('.jpg')), *(['--frames', o.frames] if o.frames else ['--every', str(o.every)]), '--serve', o.serve], check=True)
