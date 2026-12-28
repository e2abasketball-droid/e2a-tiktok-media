#!/usr/bin/env python3
"""E2A HOW TO BREAK A FULL-COURT PRESS (owner brief 26 Dec 2026, video 2): the master film (film seconds = seconds of the ONE Nathaniel take).

    python3 template/tactical/episodes/pressbreak/fcp/plays.py
    python3 tools/gev2/bodies.py fcp-trap fcp-escape fcp-center fcp-middle fcp-reverse fcp-rule --out DIR
    GEV2_ANIM=DIR python3 .../film.py --out master.json [--mix mix.wav] [--srt x.srt] [--clean]
    cd template && node scripts/gev2-export.mjs master.json out.mp4 --preset reel --serve <bundle>

HOOK 0-9.1 | CONTEXT 9.1-13.3 | 1 AVOID THE TRAPS 13.3-21.7 | 2 USE THE MIDDLE 21.7-30.2 | 3 REVERSE THE BALL 30.2-39.8 | 4 PROTECT AND PIVOT 39.8-55.3
| 5 ATTACK THE ADVANTAGE 55.3-63.2 | THE RULE 63.2-74.1 | RECAP 74.1-83.2 | CARD 83.2-END
Kits: attack navy, defence white (people tagged 'X' wear navy in the Coaching Lab). Red is kept for what goes wrong (a trap, a blocked pass, a violation).
New press-break graphics: template/src/gev2/vfx/pressbreak.ts (floor) + edit/pressbreak.tsx (rule clock, recap); guide docs/graphics-engine-v2/kit/PRESSBREAK.md.
The take ends with two alternative hooks (trial / hook tests): the master stops after "IQ." (CUT).
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
from gev2.pieces.coaching_lab import Lab  # noqa: E402
from gev2.pieces.upgrade import upgrade  # noqa: E402

# person number -> (character, shirt side): 1-5 attack (navy), 6-10 press (white)
PEOPLE = {1: ('c2', 'X'), 2: ('c6', 'X'), 3: ('c3', 'X'), 4: ('c10', 'X'), 5: ('c5', 'X'), 6: ('c9', 'O'), 7: ('c1', 'O'), 8: ('c11', 'O'), 9: ('c4', 'O'), 10: ('c7', 'O')}
CUT = 87.45                     # end of "IQ." (87.22) + its breath; the alt hooks follow in the take
END, CARD = 89.4, 83.2
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
COURT = [(-7.5, 0, 0), (7.5, 0, 0), (-7.5, 28, 0), (7.5, 28, 0)]
SUBS = ['Watch where he takes the ball.', 'Right there.', 'Trapped.', 'And he had a teammate\nwide open.', 'To break a full-court press,', 'you need to know\nthese five things.',
        "The ball's in.", 'Now you have to get it\npast half court', 'without losing it.',
        'One: stay away\nfrom the corners.', 'The sideline and\nthe half-court line', 'are like extra defenders.', 'Keep the ball in the middle,', 'away from the lines.',
        'Two: always have\nsomeone in the middle.', 'He flashes into the gap,', 'catches, and turns', 'to face up the floor.', 'From there,\nhe sees everything.',
        'Three: switch sides.', "If they take away one side,\ndon't force it.", 'Swing it back,\nthen across.', 'The defense shifts to the ball,', 'so the far side opens up.',
        'Four: if they trap you,\nstay calm.', 'Keep your dribble alive.', "If you've already picked it up,", 'protect it and pivot.', 'Then pass over\nor around the trap,', 'never through it.',
        'Two on you\nmeans someone is open.', 'In the first play,\nhe was right here.', 'In the middle.',
        'Five: once you break it,\nattack.', "Don't slow down.", "You'll often have\nthree on two,", 'or two on one.', 'Go straight at the rim.',
        'But know the rule.', 'In FIBA, you get eight seconds', 'to reach the frontcourt,', 'and the half-court line\nis still backcourt.', "Once you're over,\nyou can't bring it back.", "That's why that corner\nis a trap.",
        'Avoid the traps.', 'Use the middle.', 'Reverse the ball.', 'Protect and pivot.', 'Attack the advantage.',
        'Which one gives you\nthe most trouble?', 'Drop the number below.', 'Save this for your next game,', 'and follow E2A\nfor more basketball IQ.']
LESSONS = ['Avoid the traps', 'Use the middle', 'Reverse the ball', 'Protect and pivot', 'Attack the advantage']


def words():
    w = json.load(open(f'{HERE}/voice/words-tts.json'))
    return [x for x in w if x['start'] < CUT]


def F(painter, t0, t1, **args):
    """one floor graphic in film seconds"""
    return {"painter": painter, "args": args, "clip": [round(t0, 3), round(t1, 3)], "in": 0.12, "out": 0.2}


def ring(ids, state, a, z):
    return F('playerRing', a, z, ids=ids, state=state)


def build(anim, tier=None, ws=None, L=None):
    L = L or Lab('E2A-FULL-COURT-PRESS-BREAK-V001', PEOPLE, anim, ws or words(), tier)
    T, E, C, M, R, Q = (L.play(f'fcp-{k}') for k in ('trap', 'escape', 'center', 'middle', 'reverse', 'rule'))
    say = L.say
    chapter = lambda t0, t1, n, text, size=150, **k: L.title(t0, t1, [f'*{n}*  {text}'], size=size, **k)

    # ------------------------------------------------------------------ HOOK: he dribbles into the trap; a teammate was open
    t = T.M
    L.shot('hook', 0, T, t['dribble'] - 0.1, [('run', t['trap_set'] + 0.05, 1.0), ('hold', None)], None, 'social', 'he dribbles up the sideline into the corner of half court',
           run={'need': [(0, {'ids': ['O1', 'X2'], 'ball': True, 'safe': (0.1, 0.1, 0.3, 0.27), 'rest': 0.2}), (1.6, {'ids': ['O1', 'X2', 'X4'], 'ball': True, 'safe': (0.1, 0.1, 0.3, 0.27), 'rest': 0.2})],
                'yaw': [(0, -30), (2.2, -44)], 'pitch': [(0, 66), (2.2, 62)], 'fov': [(0, 38)], 'look': 0.35}, whole=True, allow=['line', 'angle', 'replay'],
           floor=[ring(['O1'], 'handler', 0.25, 1.55), F('pressureZone', 1.6, 2.36, ball='O1', d=['X2', 'X4'])])
    L.title(2.36, 3.36, ['*Trapped.*'], size=210)
    miss = L.see(T, ['O1', 'X2', 'X4', 'O3'], [t['trap_set']], 0, 30, 34, 'title', extra=[(0, 24.5, 0)])
    L.shot('miss', 2.38, T, t['trap_set'] + 0.05, [('run', t['trap_set'] + 0.9, 0.6), ('hold', None)], miss, 'tactical', 'from above: the trap, and the teammate alone in the middle', whole=True, push=0.006,
           floor=[F('pressureZone', 2.38, 5.24, ball='O1', d=['X2', 'X4']), F('passLine', say('teammate') - 0.1, 5.24, a='O1', b='O3', state='future')],
           again='the same second from above', allow=['replay', 'angle', 'line'])
    r = R.M
    open_ = L.see(R, ALL, [0.3, 1.6], 4, 58, 32, 'title')
    open2 = L.see(R, ALL, [1.0, 1.9], 10, 52, 32, 'title')
    L.shot('title', 5.24, R, 0.15, [('run', r['inbound'] - 0.05, 0.5), ('hold', None)], open_, 'social', 'the press is set before the throw-in: ten players, the whole back court', whole=True, legs=[(0, 3.9, open2)], allow=['line', 'angle'])
    L.title(5.3, 9.05, ['How to break a', '*full-court press*'], size=150, at=[0, 0.35])

    # ------------------------------------------------------------------ CONTEXT: the ball is in, get it past half court
    c = C.M
    top = L.see(C, ALL, [c['catch'], c['front']], 0, 20, 34, 'full', extra=[(0, 14, 0)])
    L.shot('context', 9.1, C, c['catch'] + 0.01, [('run', c['front'], 0.85)], top, 'tactical', 'the whole floor from above: the throw-in is caught, ten players, the half-court line ahead', role='aerial', whole=True, push=0.0,
           floor=[F('halfLine', say('past') - 0.1, 13.3, id='O1', dots=False)], allow=['line', 'angle'])

    # ------------------------------------------------------------------ 1 AVOID THE TRAPS: corner = sideline + half-court line + two defenders
    side = L.see(T, ['O1', 'X2', 'X4'], [t['dribble'], t['trap_set']], -20, 42, 34, 'title', extra=[(7.5, 14, 0), (7.5, 18.5, 0)])
    L.shot('corner', 13.33, T, t['dribble'] - 0.2, [('run', t['trap_set'] + 0.15, 0.72), ('hold', None)], side, 'tactical', 'the dribble toward the corner: the lines close him in like two more defenders', whole=True, push=0.006, again='the opening play again, now explained',
           floor=[F('ghostRoute', 13.45, 15.6, id='O1', **{'from': 'dribble', 'to': 'trap_set', 'solid': True, 'color': '#E5383B', 'why': 'the error of this chapter: he dribbles into the corner trap'}), F('pressureZone', say('sideline') - 0.1, 18.95, ball='O1', d=['X2', 'X4'])],
           allow=['line', 'angle'])
    chapter(13.36, 15.6, 1, 'Avoid the traps')
    mid = L.see(C, ['O1', 'X1', 'X2', 'X4'], [c['middle'], c['front']], 0, 40, 34, 'title', extra=[(0, 13, 0)])
    L.shot('middle1', 18.97, C, c['middle'] - 0.05, [('run', c['front'] + 0.4, 1.0)], mid, 'tactical', 'the same throw-in: he dribbles to the middle, away from both lines', whole=True, push=0.006,
           floor=[F('ghostRoute', 18.97, 21.74, id='O1', **{'from': 'middle', 'to': 'front', 'solid': True, 'color': '#3DDC84'}), ], allow=['line', 'angle'], again='a different play from the same throw-in: the right way')
    L.title(19.0, 21.7, ['Keep it in the', '*middle*'], size=160)

    # ------------------------------------------------------------------ 2 USE THE MIDDLE: flash, catch, face up
    m = M.M
    flash = L.see(M, ['O1', 'O3', 'X1', 'X2', 'X3'], [m['to_middle'] - 1.0, m['to_middle_c']], 0, 34, 34, 'title', extra=[(0, 24.5, 0)])
    L.shot('flash', 21.76, M, m['to_middle_c'] - 3.0, [('run', m['to_middle_c'], 0.78), ('run', m['turn'] + 0.3, 0.8)], flash, 'tactical', 'someone always in the middle: he flashes into the gap and catches', whole=True, push=0.006,
           floor=[F('openSpace', say('middle', a=22) - 0.2, say('flashes'), id='O3', r=1.5), F('passLine', say('catches') - 0.6, 26.3, a='O1', b='O3', state='done', **{'from': 'to_middle', 'to': 'to_middle_c'})],
           again='a new play from the same throw-in, not a replay', allow=['line', 'angle'])
    chapter(21.78, 24.3, 2, 'Use the middle')
    face = L.see(M, ['O3', 'O2', 'O5', 'O1'], [m['turn'], m['attack'] + 0.6], 12, 48, 36, 'title', extra=[(0, 11, 0)])
    L.shot('faceup', 26.3, M, m['turn'] + 0.3, [('run', m['attack'] + 1.9, 0.6)], face, 'social', 'behind him: he turns and sees the whole floor in front of him', whole=True,
           floor=[ring(['O3'], 'handler', 26.35, 27.9), F('passLine', say('sees') - 0.2, 30.22, a='O3', to=['O2', 'O5', 'O1'], state='future')], allow=['line', 'angle'])
    L.title(26.32, 27.95, ['Face *up*'], size=200)

    # ------------------------------------------------------------------ 3 REVERSE THE BALL
    load = L.see(R, ALL, [r['catch'], r['back']], 0, 22, 38, 'full', extra=COURT[2:] + [(0, 12, 0)])
    L.shot('loaded', 30.22, R, 1.3, [('run', r['back'] - 0.35, 0.7), ('hold', None)], load, 'tactical', 'one side is taken away: he does not force it', role='aerial', whole=True, push=0.0,
           floor=[F('sideLoad', 31.0, 34.66, y0=14.5, y1=27.5), F('passLine', say("don't", a=33) - 0.2, 34.66, a='O1', b='O5', state='blocked')], again='a new play from the same throw-in, not a replay', allow=['line', 'angle'])
    chapter(30.26, 32.1, 3, 'Reverse the ball')
    swing = L.see(R, ALL, [r['back'], r['across_c'], r['attack'] + 1.5], 0, 22, 38, 'full', extra=COURT[2:] + [(0, 12, 0)])
    L.shot('swing', 34.66, R, r['back'] - 0.05, [('run', r['attack'] + 2.2, 1.0)], swing, 'tactical', 'back, then across: the press slides to the ball and the far side opens', role='aerial', whole=True, push=0.0,
           floor=[F('passLine', 34.66, 36.2, a='O1', b='O4', state='done', **{'from': 'back', 'to': 'back_c'}), F('passLine', 36.2, 37.7, a='O4', b='O2', state='done', **{'from': 'across', 'to': 'across_c'}),
                  F('sideLoad', 37.4, 39.82, y0=12.0, y1=27.5)], allow=['line', 'angle'])
    L.title(34.7, 36.3, ['Back, then', '*across*'], size=170)

    # ------------------------------------------------------------------ 4 PROTECT AND PIVOT: the error, the answer, the first play again
    pick = L.see(T, ['O1', 'X2', 'X4'], [t['trap_set'], t['trap_set'] + 1.4], -34, 56, 30, 'hero')
    L.shot('trapped', 39.84, T, t['trap'] - 0.95, [('run', t['end'] - 0.1, 0.95)], pick, 'social', 'the error: he picks the ball up and turns his back to the floor', whole=True, push=0.01,
           floor=[F('pressureZone', 40.5, 42.45, ball='O1', d=['X2', 'X4'], walls=False), F('playerRing', 42.45, 43.9, ids=['O1'], state='error', why='he picks the ball up and turns his back: the error of this chapter')], again='a new play from the same throw-in, not a replay', allow=['line', 'angle', 'contact'])
    chapter(39.86, 41.5, 4, 'Protect and pivot')
    L.title(41.55, 43.88, ['Stay *calm*'], size=200)
    e = E.M
    piv = L.see(E, ['O1', 'X2', 'X4'], [e['trap_set'], e['pivot'], e['over']], -40, 60, 26, 'hero')
    piv2 = L.see(E, ['O1', 'X2', 'X4', 'O3'], [e['over'], e['over_c']], -16, 50, 32, 'title')
    L.shot('pivot', 43.9, E, e['trap_set'] - 0.85, [('run', e['trap_set'], 1.0), ('run', e['over'], 0.55), ('run', e['over_c'] + 0.2, 0.7), ('run', e['attack'] + 1.6, 1.0)], piv, 'social',
           'the answer: ball up and away from the hands, pivot on one foot, then the pass over the trap', whole=True, legs=[(2.6, 4.8, piv2)],
           floor=[F('pivotFoot', say('protect') - 0.1, 46.74, id='O1', **{'from': 'trap_set', 'to': 'over'}), F('passLine', 46.76, 48.9, a='O1', b='O3', state='done', **{'from': 'over', 'to': 'over_c'})],
           again='the same trap, played right', allow=['line', 'angle', 'contact'])
    L.title(44.9, 46.7, ['Ball up.', '*Pivot.*'], size=180)
    L.title(46.75, 49.6, ['Over or *around*'], size=170)
    rep = L.see(T, ['O1', 'X2', 'X4', 'O3'], [t['trap_set']], 26, 44, 34, 'title')
    L.shot('replay', 50.05, T, t['trap_set'] - 0.6, [('run', t['trap_set'] + 0.2, 0.55), ('hold', None)], rep, 'tactical', 'the first play again, slower: the man in the middle was there all the time', whole=True, push=0.005,
           floor=[F('doubleTeam', 50.1, 52.1, id='O1', d=['X2', 'X4']), F('openSpace', say('right', a=53) - 0.2, 55.26, id='O3', r=1.6), F('passLine', say('right', a=53) - 0.2, 55.26, a='O1', b='O3', state='open')],
           again='the first play again, now with the answer', allow=['replay', 'line', 'angle'])
    L.title(50.1, 52.1, ['Stay calm.', '*Find the outlet.*'], size=150)

    # ------------------------------------------------------------------ 5 ATTACK THE ADVANTAGE
    L.shot('attack', 55.28, E, e['broken'], [('run', e['three_two'] - 0.15, 1.0)], None, 'social', 'the press is broken: he attacks at once, the lanes fill',
           run={'need': [(0, {'ids': ['O3', 'O2', 'O5'], 'ball': True, 'safe': (0.1, 0.1, 0.3, 0.27), 'rest': 0.2})], 'yaw': [(0, 10), (2.4, 2)], 'pitch': [(0, 64), (2.4, 60)], 'fov': [(0, 42)], 'look': 0.35},
           whole=True, floor=[ring(['O3'], 'handler', 55.4, 57.9)], again='a new play from the same throw-in, not a replay', allow=['line', 'angle'])
    chapter(55.3, 57.9, 5, 'Attack the advantage', size=130)
    over = L.see(E, ['O2', 'O3', 'O5', 'X3', 'X5'], [e['three_two'], e['two_one'], e['two_one_c']], 0, 30, 36, 'title', rim=True)
    L.shot('numbers', 57.9, E, e['three_two'] - 0.15, [('run', e['two_one_c'] + 0.25, 1.0)], over, 'tactical', 'three against two, then two against one', whole=True, push=0.004,
           floor=[F('superiority', 58.1, 60.5, att=['O3', 'O2', 'O5'], **{'def': ['X3', 'X5']}), F('superiority', 60.55, 61.82, att=['O2', 'O5'], **{'def': ['X5']})], allow=['line', 'angle'])
    L.title(58.0, 60.5, ['*3* on *2*'], size=220)
    L.title(60.55, 61.8, ['*2* on *1*'], size=220)
    L.shot('rim', 61.82, E, e['two_one_c'] + 0.25, [('run', E.make + 0.6 if E.make else e['end'], 1.0)], None, 'social', 'straight at the rim: the lay-up',
           run={'need': [(0, {'ids': ['O5'], 'rim': True, 'safe': (0.1, 0.1, 0.22, 0.24), 'rest': 0.3})], 'yaw': [(0, -34), (1.2, -24)], 'pitch': [(0, 64)], 'fov': [(0, 34)]}, whole=True, allow=['angle', 'line'])

    # ------------------------------------------------------------------ THE RULE: 8 seconds, the line is backcourt, no way back
    q = Q.M
    rule = L.see(Q, ['O1', 'O4', 'X1', 'X2', 'X4'], [q['catch'], q['front'], q['violation']], 0, 34, 32, 'title', extra=[(-4, 14, 0), (4, 14, 0)])
    L.shot('rule', 63.2, Q, q['catch'] - 1.1, [('run', q['front'] - 0.5, 1.0), ('run', q['front'] + 0.2, 0.35), ('hold', None)], rule, 'tactical', 'the count starts with the catch; he crosses with the ball and both feet', whole=True, push=0.004,
           floor=[F('halfLine', say('half-court', a=67) - 0.2, 69.55, id='O1')], allow=['line', 'angle', 'speed'])
    L.title(63.25, 64.3, ['Know the *rule*'], size=180)
    back = L.see(Q, ['O1', 'O4', 'X1', 'X2'], [q['front'], q['violation']], 0, 36, 30, 'title', extra=[(-3, 14, 0), (3, 14, 0)])
    L.shot('back', 69.55, Q, q['front'] + 0.2, [('run', q['violation'] + 0.15, 1.0), ('hold', None)], back, 'tactical', 'over the line, then a pass back to the backcourt: violation', whole=True, push=0.004,
           floor=[F('halfLine', 69.55, 71.84, id='O1', back='violation'), F('passLine', 69.8, 70.84, a='O1', b='O4', state='done', color='#E5383B', why='illegal return to the backcourt (FIBA Art. 30)', **{'from': 'back_pass', 'to': 'back_pass_c'})],
           allow=['line', 'angle'])
    L.title(70.86, 71.82, ['*Violation*'], size=210)
    corner = L.see(T, ['O1', 'X2', 'X4'], [t['trap_set']], -22, 40, 34, 'title', extra=[(7.5, 14, 0), (7.5, 18, 0)])
    L.shot('corner2', 71.84, T, t['trap_set'] - 0.5, [('run', t['trap_set'] + 0.1, 0.6), ('hold', None)], corner, 'tactical', 'that corner: the sideline, the half-court line and two defenders', whole=True, push=0.006,
           floor=[F('pressureZone', 71.9, 74.06, ball='O1', d=['X2', 'X4'])], again='the corner of the first play', allow=['replay', 'line', 'angle'])

    # ------------------------------------------------------------------ RECAP: the whole break from above while the five lessons come
    wide = L.see(E, ['O1', 'O2', 'O3', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5'], [e['over'], e['attack'] + 1.5, e['two_one']], 0, 18, 40, 'full')
    L.shot('recap', 74.06, E, e['trap_set'], [('run', e['layup_in'], 0.95), ('hold', None)], wide, 'tactical', 'the whole break from above under the recap', role='aerial', whole=True, push=0.0, again='a new play from the same throw-in, not a replay', allow=['line', 'angle', 'replay'])
    L.layer('recap', 74.06, 83.0, items=[{'word': w, 'at': round(say(w.split()[0], a=74) - 74.06, 2)} for w in LESSONS], y=0.15)
    L.subtitles(SUBS)
    return L


CTA = {'lines': ['Save this for', 'your *next game*'], 'action': 'Follow E2A', 'sub': 'Basketball IQ'}


def clock(L, e):
    """the rule clock is tied to the play: count from the catch (FIBA 28.1.1), stop when ball and both feet are over (28.1.2), through the time map of the shot"""
    s = L.shots[L.at['rule']]
    t0 = round(L.say('In', a=64) - 0.1, 3)
    t1 = L.shots[L.at['back']]['t']
    keys = [[round(s['t'] + k[0] - t0, 3), k[1]] for k in s['K']]
    q = s['b'].M
    e['layers'].append({'type': 'ruleClock', 't0': t0, 't1': round(t1, 3), 'args': {'time': keys, 'from': q['eight_start'], 'stop': q['front'], 'limit': 8, 'label': '8 seconds',
                        'verdict': {'at': round(L.film_second('rule', q['front']) - t0 + 0.15, 2), 'text': f"In time · {q['front'] - q['eight_start']:.1f} s"}}})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True), ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/fcp/anim')), ap.add_argument('--mix'), ap.add_argument('--srt'), ap.add_argument('--clean', action='store_true'), ap.add_argument('--tier')
    a = ap.parse_args()
    L = build(a.anim, a.tier)
    e = L.edit(END, CARD, CTA, a.clean)
    if not a.clean:
        clock(L, e)
    e, _ = upgrade(e, 'v3', tier=a.tier)
    for s in e['shots']:
        s['overrides']['court']['banks']['k'] = 4
    if a.mix:
        e['audio'] = [{'src': a.mix, 'from': 0, 'at': 0, 'gainDb': 0}]
    json.dump(e, open(a.out, 'w'))
    if a.srt:
        open(a.srt, 'w').write(L.srt())
    print(a.out, round(sum(s['duration'] for s in e['shots']), 2), 's', len(e['shots']), 'shots', os.path.getsize(a.out) // 1000, 'KB')


if __name__ == '__main__':
    main()
