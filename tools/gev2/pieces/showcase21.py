#!/usr/bin/env python3
"""E2A Graphics Engine V2.1 · REALISM SHOWCASE V001, internal film. 9:16, 118 bpm, 96 beats = 48.8 s + 1.5 s of closing card. No voice.

  GEV2_ANIM=<bodies> python3 tools/gev2/pieces/showcase21.py <edit.json> [--seq <folder>] [--bench <folder>]      the ONE command: pictures of the comparison + edit
  GEV2_ANIM=<bodies> GEV2_SEQ=<folder> scripts/gev2-bundle.sh <bundle>        (in template/) the bundle takes the pictures of the comparison with it
  python3 tools/gev2/edit_frames.py <edit.json> sheet.jpg --every 15 --serve <bundle>

First it has to look real, then it has to teach. V2 had 38 shots of 1.4 s and people who stood still for half of the film; here 25 shots and a card, and four fifths of the game run at
real speed (tests: at least 60 %). Slow: the shoe that plants, the hit of the screen, the replay. One stop, under a second, on the help.

beats   picture                                                          play, moment                          camera
0-4     lob over his shoulder, dunk, landing: one take                   spain-dunk-b, the dunk on beat 2      from the court, he is alone in the picture
4-8     five men of one team; the title                                  lineup-five                           chest height, travels to the tallest
8-17    three faces: two turn and look into the lens, one dribbles       lineup-five; lab-ball                 close, long lens
17-29   jersey, shorts in a run, a shoe that plants (0.35x), leather     iso-b; lab-ball; lineup-five          close; the shoe from 30 cm above the floor
29-40   ball: low dribble, crossover, shield                             lab-ball; iso-b                       knee height and lower
40-49   bodies: slide, screen (0.35x at the hit, beat 44), skip pass     spain-dunk-b; hammer                  court level; over the defence with the ball
49-53   closeout and corner three                                        hammer                                behind the shooter
53-58   REPLAY of the dunk at 0.3x, through the ring on beat 56          spain-dunk-b                          from the floor under the basket: now his face
58-63   ten men move with the pass                                       zone23                                from above, the length of the court along the picture
63-67   one possession, profile Cinematic Social                         rotation-b, the drive                 low, beside him
67-75   the same second goes on as Tactical Professional: beaten, help,  rotation-b                            elevated, the basket in the picture; turns with
        the free man, the closeout, the extra pass                                                             the ball
75-80   the open shot, the net on beat 78                                rotation-b                            behind the shooter
80-96   V2 and V2.1: same camera, same second, four pairs                pictures of the benchmark (bench21)   the cameras of the benchmark
96-end  card on the last stroke, 1.5 s                                   -                                     -

Everything hangs on marks and events of the plays and on the drawn bodies ($GEV2_ANIM): when bodies are rebuilt, run the command again. Only the still poses of lineup-five and the
first dribble of lab-ball are found by a mark plus a time, because nothing happens there that has a name.
Music: cinematic/cine-09, its bars in the order 1-8, 3-16, 19-20, so that the climax of the track falls on beat 80 (the comparison) and its last stroke on beat 96 (the card)."""
import argparse
import json
import math
import os
import pathlib
import re
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from beatfilm import R, Film, Look, Stage, axes, blend, look_from, project, ride  # noqa: E402

BPM, END, CARD = 118, 96, 1.5
FORM = [(0, 32), (8, 64), (72, 80)]
SOCIAL = {'style': 'socialV21', 'look': 'social', 'shotClock': 14}
TACTICAL = {'style': 'tacticalV21', 'look': 'tactical', 'shotClock': 14}
B = 60 / BPM                     # seconds of a beat
#: the portraits: who, first beat
FACES = [('O4', 8), ('O3', 11)]
#: the comparison: scene of the benchmark, beats, first frame inside of the scene, who must be in the picture (the window follows them), form of the split (the words stand on the left; right where players stand on the left)
PAIRS = [('iso', 80, 84, 1, ['O2', 'X2:core'], 'rows'), ('spain', 84, 88, 12, ['O1:core', 'O5:core', 'X1:core'], 'rows, words right'), ('shot', 88, 92, 10, ['O3', 'X4:core'], 'rows'), ('dunk', 92, 96, 14, ['O5:core', 'ball'], 'columns')]

F = Film(bpm=BPM, music=('music/cinematic/cine-09.mp3', FORM), tail=CARD)


def note(role, why, ids='', *allow):
    """for the camera checker: what the shot is for, who must be complete in it, which rules it breaks on purpose"""
    return {'role': role, 'why': why, 'essential': [{'ids': ids.split()}] if ids else [], 'allow': list(allow)}


def close(why, *allow):
    return note('detail', why, '', 'line', 'angle', 'flight', 'contact', 'replay', *allow)


def event(play, kind, *players):
    """id of an event of a play by what happens and to whom: a number in an id may change when the play is computed again"""
    L = [e for e in Stage.get(play).intel['events'] if e['type'] == kind and list(e['players'][:len(players)]) == list(players)]
    if not L:
        raise KeyError(f'{play}: no {kind} of {players}')
    return L[0]['id']


def real(b0, b1, mark, at=None):
    """time map at real speed: the mark falls on beat `at` (default b0)"""
    at = b0 if at is None else at
    m = re.fullmatch(r'(.+?)([+-]\d*\.?\d+)?', mark)
    plus = lambda s: f'{m[1]}{float(m[2] or 0) + s:+.4f}'  # noqa: E731
    return [(b0, plus((b0 - at) * B)), (b1, plus((b1 - at) * B))]


def paced(b0, b1, t, at, keys):
    """time map from a curve of speeds [(beat, speed), ...], straight between them: play second `t` falls on beat `at`. A curve through a few times would run too fast before and after a slow part"""
    b = np.linspace(b0, b1, 1 + 4 * int(round((b1 - b0) * B * 30)))
    v = np.interp(b, *zip(*keys))
    s = np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(b) * B)])
    s += t - np.interp(at, b, s)
    return [(float(x), round(float(y), 5)) for x, y in zip(b[::8], s[::8])] + ([(float(b[-1]), round(float(s[-1]), 5))] if (len(b) - 1) % 8 else [])


def stop(b0, b1, t0, hold, t1, soft=0.5):
    """time map: real speed from t0, one stop at `hold`, real speed to t1; `soft` beats to brake and to start. The length of the stop follows from the times"""
    x, y = (hold - t0) / B - soft / 2, (t1 - hold) / B - soft / 2
    return paced(b0, b1, t0, b0, [(b0, 1), (b0 + x, 1), (b0 + x + soft, 0), (b1 - y - soft, 0), (b1 - y, 1), (b1, 1)]), (b0 + x + soft, b1 - y - soft)


# ------------------------------------------------------------------------------------------------------------------ first it looks real
def over(to, high=0.75, **k):
    """beatfilm.ride (the camera flies with a pass), but it starts `high` metres higher, over the heads of the defenders, and sinks to the ball on the way"""
    fly = ride(to, **k)

    def cam(S, sec, t_of):
        out = []
        for u, o in zip(np.linspace(0, 1, len(sec)), fly(S, sec, t_of)):
            _, _, d = axes(np.float64(o['yaw']), np.float64(o['pitch']))
            tgt = np.array(o['target'])
            out.append(look_from(tgt + o['dist'] * d + np.array([0, 0, high * (1 - u) ** 3]), tgt, o['fov']))
        return out
    return cam


def opening():
    """a lob comes down over his shoulder, he catches it in the air, lands, goes up again and dunks: one take, real speed, the ball goes through the ring one second into the film"""
    F.shot('open', 0, 4, play='gev2-spain-dunk-b', time=real(0, 4, 'finish.make', 2), cam=Look(['O5', 'ball', 'rim'], yaw=(-56, -42), pitch=88, fov=40, tall=0.70, wide=0.80, at=(0.5, 0.455), calm=0.8, low=0.4), **SOCIAL,
           judge=note('action', 'catch in the air, dunk, landing: one take', 'O5', 'flight', 'contact', 'line', 'angle'))


def players():
    five = 'gev2-lineup-five'
    F.shot('five', 4, 8, play=five, time=[(4, 'group-0.6'), (8, 'group+1.434')], cam=Look(['O1:core', 'O1:elR', 'O2:core', 'O3:core', 'O4:core', 'O5:core', 'O5:elL', 'O5:elR', 'ball'], yaw=(16, 35), pitch=88, fov=30, tall=0.62, wide=0.90, at=(0.5, 0.475), low=0.5), **SOCIAL,
           judge=note('intro', 'five different bodies of one team; the camera travels to the tallest', 'O1 O2 O3 O4 O5', 'size', 'line', 'angle'))
    F.layer('chapter', 4.4, 7.8, n='V2.1', title='Realism showcase')
    media = Stage.get(five).play['gev2']['media']['yaw']
    for who, b in FACES:
        y = media[who]
        others = {q: {'hide': True} for q in ('O1', 'O2', 'O3', 'O4', 'O5', 'ball') if q != who}
        F.shot(f'face{who[1]}', b, b + 3, play=five, time=[(b, 'portrait+0.1'), (b + 3, 'portrait+1.6254')], cam=Look([f'{who}:bust'], yaw=(y - 7, y + 4), pitch=88, fov=24, tall=0.54, wide=0.9, at=(0.5, 0.47), calm=0.6, push=(1.05, 0.96)), players=others, **SOCIAL,
               again='two men of the line-up, one after the other', judge=close('a face that turns and looks into the lens'))
    F.shot('face1', 14, 17, play='gev2-lab-ball', time=[(14, 0.12), (17, 1.6454)], cam=Look(['O1:bust', 'O1:shR', 'O1:elL'], yaw=(-122, -112), pitch=88, fov=26, tall=0.50, wide=0.86, at=(0.5, 0.44), calm=0.8), **SOCIAL,
           judge=close('a face while he dribbles: his eyes are up, not on the ball'))


def materials():
    lab = 'gev2-lab-ball'
    F.shot('jersey', 17, 20, play='gev2-iso-b', time=real(17, 20, 'size.start'), cam=Look(['O2:chest', 'O2:neck', 'O2:pelvis', 'X2:top'], yaw=(42, 54), pitch=85, fov=32, tall=0.42, wide=0.66, at=(0.5, 0.45), calm=1.0, hold=0.35), **SOCIAL, judge=close('number and cloth of the man with the ball, the face of the man in front of him'))
    F.shot('shorts', 20, 23, play=lab, time=real(20, 23, 'run.start+0.18'), cam=Look(['O1:hips', 'O1:knL', 'O1:knR', 'O1:anL', 'O1:anR'], yaw=(-14, 0), pitch=87, fov=30, tall=0.52, wide=0.76, at=(0.5, 0.43), calm=0.6, low=0.3), **SOCIAL, judge=close('the hem stays behind the thigh, swings and falls', 'speed'))
    S = Stage.get(lab)
    foot = [q.tolist() for q in S.points(['O1:anR', 'O1:toeR', 'O1:heelR'], [S.t('run.end-0.3')])[0]]            # the place on the floor where the right foot stands; the foot flies into the picture
    F.shot('shoes', 23, 26, play=lab, time=[(23, 'run.end-0.56'), (26, 'run.end-0.026')], cam=Look(foot, yaw=(-46, -34), pitch=83, fov=26, tall=0.42, wide=0.46, at=(0.56, 0.54), low=0.14, push=(1.06, 0.97)), **SOCIAL, judge=close('he brakes, 0.35x: one shoe plants, the other one lands beside it'))
    F.shot('leather', 26, 29, play='gev2-lineup-five', time=[(26, 'portrait+1.9'), (29, 'portrait+3.4254')], cam=Look(['ball'], yaw=(32, 48), pitch=84, fov=22, tall=0.34, wide=0.60, at=(0.54, 0.43), calm=0.6, push=(1.05, 0.98)), players={q: {'hide': True} for q in ('O2', 'O3', 'O4', 'O5')}, **SOCIAL,
           judge=close('a hand on the ball: fingers, seams, leather'))


def ball():
    lab = 'gev2-lab-ball'
    F.shot('low', 29, 33, play=lab, time=real(29, 33, 'walk.start+0.02'), cam=Look(['O1', 'ball'], yaw=(-84, -74), pitch=93, fov=36, tall=0.58, wide=0.78, at=(0.5, 0.415), calm=0.8, low=0.16), **SOCIAL, judge=note('detail', 'he walks the ball up, the lens stands on the floor', 'O1', 'line', 'angle'))
    F.shot('cross', 33, 37, play='gev2-iso-b', time=real(33, 37, 'CROSSOVER', 34.4), cam=Look(['O2', 'X2:core', 'ball'], yaw=(122, 104), pitch=86, fov=44, tall=0.62, wide=0.76, at=(0.5, 0.41), calm=0.7, low=0.3), **SOCIAL,
           judge=note('action', 'the ball changes the hand, the defender is beaten', 'O2', 'line', 'angle'))
    F.shot('shield', 37, 40, play=lab, time=real(37, 40, 'SHIELD+0.55'), cam=Look(['O1', 'X1:core', 'ball'], yaw=(74, 90), pitch=86, fov=34, tall=0.62, wide=0.82, at=(0.5, 0.42), calm=0.8, low=0.3), **SOCIAL, judge=note('action', 'ball, body, defender: the body stands between them', 'O1 X1', 'line', 'angle'))


def bodies():
    spain, ham = 'gev2-spain-dunk-b', 'gev2-hammer'
    F.shot('slide', 40, 43, play=spain, time=real(40, 43, 'pnr.start+0.10'), cam=Look(['X1', 'O1', 'ball'], yaw=(-108, -94), pitch=86, fov=36, tall=0.62, wide=0.84, at=(0.5, 0.42), calm=0.8, low=0.3), **SOCIAL,
           judge=note('action', 'the defender slides with him: low hips, an arm away', 'X1 O1', 'line', 'angle'))
    F.shot('screen', 43, 47, play=spain, time=paced(43, 47, Stage.get(spain).t('contact.pnr'), 44, [(43.6, 1), (43.9, 0.35), (45.6, 0.35), (46, 1)]), cam=Look(['O5', 'X1'], yaw=(-88, -74), pitch=85, fov=36, tall=0.62, wide=0.80, at=(0.5, 0.42), calm=0.8), **SOCIAL,
           judge=note('detail', 'the screener stands, the defender runs into him and fights over it', 'O5 X1', 'contact', 'line', 'angle'))
    F.shot('skip', 47, 49, play=ham, time=real(47, 49, 'skip.catch+0.14', 49), cam=over('O2', high=0.6, back=2.3, side=0.62, up=0.28, fov=48), **SOCIAL, judge=note('detail', 'the camera flies with the pass over the defence', '', 'line', 'flight', 'speed', 'angle', 'free'))
    F.shot('corner', 49, 53, play=ham, time=real(49, 53, 'skip.catch+0.14'), cam=Look(['O2', 'rim', 'ball'], yaw=(-64, -70), pitch=89, fov=58, tall=0.74, wide=0.80, at=(0.5, 0.45), low=0.4, calm=0.9, hold=0.6), **SOCIAL,
           judge=note('action', 'closeout, shot with one hand, net: over his shoulder', 'O2', 'flight', 'line', 'angle'))


def replay():
    F.shot('replay', 53, 58, play='gev2-spain-dunk-b', time=[(53, 'finish.make-0.46'), (56, 'finish.make'), (58, 'finish.make+0.306')], cam=Look(['O5', 'rim', 'ball'], yaw=(153, 140), pitch=95, fov=46, tall=0.72, wide=0.70, at=(0.57, 0.46), calm=0.8, low=0.25), **SOCIAL,
           judge=note('hero', 'the same dunk from under the basket, 0.3x, the ball goes in on the first beat of a bar', 'O5', 'flight', 'contact', 'line', 'angle', 'replay'))
    F.layer('replay', 53.15, 57.9)
    F.shot('above', 58, 63, play='gev2-zone23', time=real(58, 63, 'wing.release-0.55'), cam=Look(['O1:core', 'O2:core', 'O3:core', 'O4:core', 'O5', 'X1', 'X2', 'X4', 'X5', 'ball'], yaw=(-96, -82), pitch=(24, 34), fov=38, tall=0.78, wide=0.92, at=(0.5, 0.415), calm=1.0), **SOCIAL,
           judge=note('aerial', 'one pass and the whole zone moves', '', 'flight', 'line', 'angle', 'size', 'refs'))


# ------------------------------------------------------------------------------------------------------------------ then it teaches
def one_possession():
    """drive, help, kick-out, extra pass, shot: one possession without a hole. Social until he is past his man, then the same second goes on in the tactical profile"""
    rot = 'gev2-rotation-b'
    t, net = Stage.get(rot).t, 78                             # the net moves on beat 78; the tactical shot ends in the moment in which the last one starts
    clock, (halt, on) = stop(67, 75, t('ADVANTAGE+0.08'), t('help.set+0.06'), t('shot.make') - (net - 75) * B)
    F.shot('social', 63, 67, play=rot, time=real(63, 67, 'ADVANTAGE+0.08', 67), cam=Look(['O2', 'X2:core', 'ball'], yaw=(-36, -30), pitch=86, fov=38, tall=0.62, wide=0.73, at=(0.5, 0.46), calm=0.7, low=0.35), **SOCIAL,
           judge=note('action', 'the drive: he turns the hip of his man', 'O2 X2', 'line', 'angle'))
    drive = Look(['O2:core', 'X2:core', 'X4:core', 'O4:core', 'ball', 'rim'], yaw=(50, 56), pitch=62, fov=32, tall=0.60, wide=0.92, at=(0.5, 0.45), calm=1.0, hold=0.5)          # the drive, the help, the free man and the basket
    turn = Look(['O4:core', 'X3:core', 'O3:core', 'X4:core', 'ball'], yaw=(70, 76), pitch=62, fov=32, tall=0.60, wide=0.90, at=(0.5, 0.45), calm=1.0, hold=0.4)                    # two passes against the rotation
    F.shot('tactical', 67, 75, play=rot, cut={'type': 'goldSweep', 'frames': 14}, time=clock, cam=blend(drive, turn, on - 0.3, 74.9, BPM), **TACTICAL,
           effects=[{'effect': 'advantagePulse', 'event': event(rot, 'advantage', 'O2', 'X2'), 'beats': [0.0, halt - 67 - 0.05]},
                    {'effect': 'helpCommit', 'event': event(rot, 'help_commit', 'X4', 'O2'), 'beats': [halt - 67, on - 67 + 0.2], 'frozen': True},
                    {'effect': 'passWindow', 'event': event(rot, 'passing_window', 'O2', 'O4'), 'beats': [halt - 67 + 0.1, on - 67 + 0.5], 'frozen': True},
                    {'effect': 'closeoutDistance', 'event': event(rot, 'closeout', 'X3', 'O4'), 'beats': [on - 67 + 0.55, 6.9]}],
           judge=note('tactical', 'beaten, help, the corner is free, the rotation comes late', 'O2 X4 O4', 'flight', 'line', 'angle'))
    F.shot('payoff', 75, 80, play=rot, time=real(75, 80, 'shot.make', net), cam=Look(['O3', 'rim', 'ball'], yaw=(-34, -40), pitch=88, fov=48, tall=0.74, wide=0.82, at=(0.5, 0.45), calm=0.9, hold=0.5, low=0.4), **SOCIAL,
           judge=note('action', 'the open shot, over his shoulder', 'O3', 'flight', 'line', 'angle'))


def labels():
    """one quiet system: one or two words on the left, one for every shot between the title and the possession: at the bottom, at the top only where feet would stand behind them"""
    L = [(FACES[0][0], 8, 'Face'), (FACES[1][0], 11, 'Skin'), ('O1', 14, 'Eyes up'), ('O1', 17, 'Jersey'), ('O1', 20, 'Shorts'), ('O1', 23, 'Shoes'), ('O1', 26, 'Leather'), ('O2', 33, 'Crossover'), ('O1', 37, 'Shield'),
         ('X1', 40, 'Slide'), ('O5', 43, 'Screen'), ('O2', 47, 'Skip pass')]
    for a, z in ((8.1, 28.95), (33.1, 48.95)):
        F.layer('lineup', a, z, num=False, px=66, y=0.73, scrim=False, items=[{'id': i, 'role': w, 'at': round(max(0.0, F.s(b - a)), 4)} for i, b, w in L if a - 1 < b < z])
    F.layer('lineup', 29.1, 32.95, num=False, px=66, y=0.765, scrim=False, items=[{'id': 'O1', 'role': 'Low dribble', 'at': 0}])          # under the foot of the defender
    F.layer('lineup', 49.1, 52.9, num=False, px=66, y=0.135, scrim=False, items=[{'id': 'O2', 'role': 'Corner three', 'at': 0}])          # at the top where feet stand at the bottom left
    F.layer('lineup', 58.2, 62.8, num=False, px=66, y=0.762, scrim=False, items=[{'id': 'O1', 'role': 'From above', 'at': 0}])
    F.layer('lineup', 63.2, 69.0, num=False, px=66, y=0.135, scrim=False, items=[{'id': 'O2', 'role': 'Cinematic social', 'at': 0}, {'id': 'O2', 'role': 'Tactical professional', 'at': round(F.s(67 - 63.2), 4)}])


# ------------------------------------------------------------------------------------------------------------------ V2 above, V2.1 below
def letters(text, h, scale=4):
    """a word in Anton capitals as a mask, from the outlines the engine uses (edit/anton-outlines.json): no font file is needed. h = height of the capitals in px"""
    from PIL import Image, ImageChops, ImageDraw
    O = json.loads((R / 'template/src/gev2/edit/anton-outlines.json').read_text())
    k, x, contours = h * scale / O['cap'], 0.0, []
    for ch in text:
        adv, path = O['g'][ch][:2]
        pts, cur = [], None
        for cmd, nums in re.findall(r'([MLQZ])([^MLQZ]*)', path):
            v = [float(q) for q in nums.split()]
            if cmd == 'M':
                pts = [tuple(v)]
            elif cmd == 'L':
                pts.append(tuple(v))
            elif cmd == 'Q':
                (x0, y0), (x1, y1, x2, y2) = pts[-1], v
                pts += [((1 - u) ** 2 * x0 + 2 * u * (1 - u) * x1 + u * u * x2, (1 - u) ** 2 * y0 + 2 * u * (1 - u) * y1 + u * u * y2) for u in np.linspace(0.125, 1, 8)]
            elif pts:
                contours.append([((x + px) * k, (O['cap'] - py) * k + 4 * scale) for px, py in pts])
        x += adv
    size = (int(x * k) + 2, int(h * scale) + 8 * scale)
    m = Image.new('1', size, 0)
    for c in contours:                  # holes: a contour inside another one takes its area away
        q = Image.new('1', size, 0)
        ImageDraw.Draw(q).polygon(c, fill=1)
        m = ImageChops.logical_xor(m, q)
    return m.convert('L').resize((size[0] // scale, size[1] // scale), Image.LANCZOS)


def comparison(bench, seq, draw=True):
    """pictures of the comparison: the same frame of the benchmark with V2 and with V2.1, the same window in both. Returns what is missing.
    draw: True, False, or the numbers of the pictures wanted.
    rows = V2 above, V2.1 below; columns = V2 left, V2.1 right, for a jump: from the floor to the ring no half of a picture is high enough"""
    from PIL import Image, ImageDraw, ImageFilter
    SIDE = ('before', 'after')
    edit = {q: json.loads((bench / f'{q}.json').read_text()) for q in SIDE}
    table = {q: {s['scene']: (i, s) for i, s in enumerate(json.loads((bench / f'{q}.scenes.json').read_text()))} for q in SIDE}
    words = [letters('V2', 74), letters('V2.1', 74)]
    ink, missing = ('#FAFAF7', '#EBCB83'), []
    for name, b0, b1, skip, who, form in PAIRS:
        n, W, H = F.f(b1) - F.f(b0), 1080, 1920
        sec = [table[q][name][1]['play_seconds'] for q in SIDE]
        if abs(sec[0][0] - sec[1][0]) > 0.02:
            print(f'comparison {name}: the two halves do not show the same second of the play ({sec[0][0]} and {sec[1][0]} s)')
        # the window follows the people who matter, in the mean of both versions, very calmly; it is the same for both
        mid = []
        for q, folder in zip(SIDE, (os.environ.get('GEV2_ANIM_V2', '/tmp/gev2/anim'), os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))):
            i, s = table[q][name]
            f = pathlib.Path(folder) / f"{s['play']}.anim.json"
            if not f.exists():
                continue
            S, K = Stage(s['play'], anim=f), edit[q]['shots'][i]['camera']
            P = S.points(who, s['play_seconds'][0] + np.arange(skip - 12, skip + n + 12) / 30)
            C = [np.array([project(K[min(max(0, skip - 12 + k), len(K) - 1)]['rig'], p)[:2] for p in P[k]]) for k in range(len(P))]
            mid.append([[(c[:, 0].min() + c[:, 0].max()) / 2 * W, (c[:, 1].min() + c[:, 1].max()) / 2 * H] for c in C])
        w = np.hanning(25) / np.hanning(25).sum()
        mid = np.mean(mid, 0)
        mid = np.stack([np.convolve(mid[:, k], w, 'valid') for k in (0, 1)], 1)
        rows, right = form.startswith('rows'), form.endswith('right')
        size = (W, 957) if rows else (537, H)
        x0, y0 = (np.clip(mid[:, k] - size[k] / 2, 0, (W, H)[k] - size[k]) for k in (0, 1))
        place = [(0, 0), (0, H - 957)] if rows else [(0, 0), (W - 537, 0)]
        spot = [(W - 130 - m.size[0] if right else 72, y) for m, y in zip(words, (846, 992))] if rows else [(537 - 40 - words[0].size[0], 300), (543 + 40, 300)]          # both beside the gold line, where the eye goes from one half to the other
        shade = Image.new('L', (W, H), 0)
        for m, xy in zip(words, spot):
            shade.paste(210, xy, m)
        shade = shade.filter(ImageFilter.GaussianBlur(13))
        out = seq / f'show21-{name}'
        out.mkdir(parents=True, exist_ok=True)
        for k in range(n):
            files = [bench / f'{q}.mp4.frames' / f"f{table[q][name][1]['frames'][0] + skip + k:05d}.jpg" for q in SIDE]
            missing += [f'{f.parent.name}/{f.name}' for f in files if not f.exists()]
            to = out / f'{k:04d}.jpg'
            if not draw or (draw is not True and k not in draw) or (to.exists() and all(f.exists() and f.stat().st_mtime < to.stat().st_mtime for f in files) and pathlib.Path(__file__).stat().st_mtime < to.stat().st_mtime):
                continue
            C = Image.new('RGB', (W, H), '#0B1C3D')
            for f, xy in zip(files, place):
                if f.exists():
                    im = Image.open(f).convert('RGB')
                    im = im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS)
                    C.paste(im.transform(size, Image.EXTENT, (x0[k], y0[k], x0[k] + size[0], y0[k] + size[1]), Image.BICUBIC), xy)
            ImageDraw.Draw(C).rectangle((0, 957, W, 962) if rows else (537, 0, 542, H), fill='#C9A24D')
            C.paste('#040A18', (0, 0), shade)
            for m, xy, c in zip(words, spot, ink):
                C.paste(c, xy, m)
            C.save(to, quality=93)
        T, shot = table['after'][name][1]['play_seconds'][0] + skip / 30, edit['after']['shots'][table['after'][name][0]]          # play, second and camera only tell the checks what is in the picture
        seg = F.shot(f'pair-{name}', b0, b1, still={'src': f'gev2/seq/{out.name}/####.jpg', 'stillN': n, 'stillStep': 1, 'stillFrom': 0}, anim=shot['anim'], 
               camera=[{**q, 'at': round(q['at'] - skip / 30, 5)} for q in shot['camera'][skip:skip + n + 1]],
               judge=note('detail', 'V2 and V2.1: the same second, the same camera', '', 'line', 'angle', 'flight', 'contact', 'replay', 'size'))
        seg['spec'].update(play=shot['play'], time=[[0, round(T, 4)], [round(n / 30, 4), round(T + n / 30, 4)]])
    return missing


def card():
    """the last stroke of the track draws the logo; the navy rises a quarter of a second before it, so there is never an empty frame"""
    F.shot('card', END, END, still='navy')
    F.layer('closing', END - 0.25 / B, None, cover=0.36, logoAt=0.05, pace=1.45, w=0.62)


def sound():
    """four quiet events, each with a reason; the music carries the rest. No ball, no shoes"""
    F.sound('04_deep_whooshes/whoosh_deep_rewind.flac', 53, -19)            # time turns back: the replay
    F.sound('04_deep_whooshes/whoosh_deep_a.flac', 67, -19)                 # social -> tactical
    F.sound('05_risers/riser_2s.flac', 80, -20, 'end')                      # before the comparison
    F.sound('01_impacts/impact_reveal_tail.flac', 80, -18)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('out', nargs='?', default='/tmp/gev2/w5/show21/edit.json')
    a.add_argument('--seq', default=os.environ.get('GEV2_SEQ', '/tmp/gev2/w5/show21/seq'), help='folder for the pictures of the comparison (give it to gev2-bundle.sh as GEV2_SEQ)')
    a.add_argument('--bench', default='/tmp/gev2/w5/bench', help='before.json, after.json, their .scenes.json and the drawn frames before.mp4.frames, after.mp4.frames')
    a.add_argument('--no-pictures', action='store_true', help='only the edit: the pictures of the comparison stay as they are')
    a.add_argument('--only', help='only these pictures of every pair, for a quick look: 0,30,60')
    a = a.parse_args()
    for part in (opening, players, materials, ball, bodies, replay, one_possession, labels, sound):
        part()
    missing = comparison(pathlib.Path(a.bench), pathlib.Path(a.seq), {int(k) for k in a.only.split(',')} if a.only else not a.no_pictures)
    card()
    F.write(a.out)
    if missing:
        print(f"comparison: {len(missing)} drawn frames of the benchmark are missing ({missing[0]} ... {missing[-1]}): draw them, then run this command and gev2-bundle.sh again")
    return 3 if missing else 0


if __name__ == '__main__':
    sys.exit(main())
