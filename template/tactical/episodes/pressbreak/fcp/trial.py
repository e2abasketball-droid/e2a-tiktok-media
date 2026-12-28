#!/usr/bin/env python3
"""E2A HOW TO BREAK A FULL-COURT PRESS: the IG TRIAL version (owner 27 Dec 00:49Z: "una versión muy distinta, más corta y con diferentes ángulos de cámara (más cerca)";
owner rule 20 Dec: trials MUCH more different: new hook, cameras, edit; same voice take, never regenerated).

  - voice: sentences of the SAME Nathaniel take, spliced only in its pauses (silence < -60 dB, 8 ms fades, natural 0.12 s gap, never sped up):
    the alternative hook recorded at the end of the take ("Trapped at half court? That's not bad luck. That's a bad decision.") first,
    then the five keys in short form, no context, no rule, no recap -> about 48 s instead of 89 s
  - picture: close follow cameras at ground level from other sides (no aerial wide shots), other titles, the five lessons as a list on the ending question
  - music: cine-10 instead of cine-09
    GEV2_ANIM=DIR python3 .../trial.py --out trial.json [--srt x.srt] [--clean] [--audio /tmp/fcp/taudio]
"""
import argparse, json, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
from gev2.pieces.coaching_lab import Lab  # noqa: E402
from gev2.pieces.upgrade import upgrade  # noqa: E402
import film as F  # noqa: E402

TAKE = f'{ROOT}/template/public/fcpress/take-nathaniel.mp3'
GAP, FADE = 0.12, 0.008
# (first words, last words) of each kept stretch of the take, in the order of the trial (TTS times bound them; the cut is snapped into the silence)
KEEP = [(87.76, 91.84, 'hook A'), (5.28, 9.04, 'five things'), (13.36, 15.60, 'one'), (21.76, 27.97, 'two'), (30.24, 32.11, 'three'),
        (36.37, 42.52, 'far side + four'), (43.92, 52.12, 'pivot, over or around, someone is open'), (55.28, 59.07, 'five'), (61.84, 63.17, 'rim'),
        (80.40, 87.40, 'question + save this')]
SUBS = ['Trapped at half court?', "That's not bad luck.", "That's a bad decision.", 'To break a full-court press,', 'you need to know\nthese five things.',
        'One: stay away\nfrom the corners.',
        'Two: always have\nsomeone in the middle.', 'He flashes into the gap,', 'catches, and turns', 'to face up the floor.',
        'Three: switch sides.', 'The defense shifts to the ball,', 'so the far side opens up.',
        'Four: if they trap you,\nstay calm.', "If you've already picked it up,", 'protect it and pivot.', 'Then pass over\nor around the trap,', 'never through it.', 'Two on you\nmeans someone is open.',
        'Five: once you break it,\nattack.', "Don't slow down.", 'Go straight at the rim.',
        'Which one gives you\nthe most trouble?', 'Drop the number below.', 'Save this for your next game,', 'and follow E2A\nfor more basketball IQ.']
TAIL = 1.95                                  # the card holds after "IQ." as in the master


def _mono():
    from gev2.pieces import reads_audio as A
    v = A.load(TAKE)
    return v, (v.mean(1) if v.ndim > 1 else v), A.SR


def _quiet(m, sr, a, b):
    """quietest 20 ms point between a and b (seconds)"""
    best = None
    for c in np.arange(a, b, 0.005):
        i = int(c * sr)
        r = 20 * np.log10(float(np.sqrt(np.mean(m[i - int(0.01 * sr):i + int(0.01 * sr)] ** 2))) + 1e-9)
        if best is None or r < best[1]:
            best = (float(c), r)
    return best


def plan():
    """[(cut in, cut out, trial position)] in seconds, every cut in silence"""
    _, m, sr = _mono()
    out, pos = [], 0.0
    for s0, s1, _ in KEEP:
        a, qa = _quiet(m, sr, s0 - 0.25, s0 + 0.06)
        b, qb = _quiet(m, sr, s1 - 0.12, s1 + 0.25)
        assert qa < -60 and qb < -60, (s0, s1, qa, qb)
        out.append((round(a, 3), round(b, 3), round(pos, 3)))
        pos += b - a + GAP
    return out


def words():
    w = json.load(open(f'{HERE}/voice/words-tts.json'))
    out = []
    for (a, b, p), (s0, s1, _) in zip(plan(), KEEP):
        out += [{**x, 'start': round(x['start'] - a + p, 3), 'end': round(x['end'] - a + p, 3)} for x in w if x['start'] >= s0 - 0.02 and x['start'] < s1]
    return out


def voice(path):
    from gev2.pieces import reads_audio as A
    v, _, sr = _mono()
    P = plan()
    end = P[-1][2] + P[-1][1] - P[-1][0]
    o = np.zeros((int((end + 0.05) * sr),) + v.shape[1:], np.float32)
    for k, (a, b, p) in enumerate(P):
        x = v[int(a * sr):int(b * sr)].copy()
        f, g = int(FADE * sr), int((0.03 if k == 0 else FADE) * sr)     # hook A: "decision." runs into the next line, a 30 ms fade at the dip
        r = np.linspace(0, 1, f, dtype=np.float32).reshape((-1,) + (1,) * (x.ndim - 1))
        x[:f] *= r
        x[-g:] *= np.linspace(1, 0, g, dtype=np.float32).reshape((-1,) + (1,) * (x.ndim - 1))
        i = int(p * sr)
        o[i:i + len(x)] += x
    A.save(o, path)
    return round(end, 3)


TRACK, UNDER = 'music/cinematic/cine-10-fcpt-ext.mp3', 16.5      # cine-10 (126 bpm) with its bars 8-16 played twice: 60 s; music as low as V002 (owner)


def audio(out, L, card, end):
    """the trial sound: spliced voice, cine-10 bed 16.5 dB under it, E2A library sounds on what the picture does (no ball, no shoes)"""
    from gev2.pieces import reads_audio as A
    os.makedirs(out, exist_ok=True)
    voice(f'{out}/take.trial.wav')
    told = f'{out}/words.json'
    json.dump(L.words, open(told, 'w'))
    lines, cur = [], []
    for x in L.words:
        cur.append(x['word'])
        if x['word'][-1:] in '.?!':
            lines.append(' '.join(cur)); cur = []
    en = [1.0 if i < 3 or i >= len(lines) - 2 else 0.6 for i in range(len(lines))]
    A.voice(f'{out}/take.trial.wav', out, told, {'curve': [[t, k, chr(65 + i)] for i, (t, k) in enumerate(zip(lines, en))]}, end)
    A.save(A.load(f'{ROOT}/{TRACK}', 2), f'{out}/track.wav')
    S = {s['name']: s['t'] for s in L.shots}
    hits = [S[k] for k in ('t_error', 't_one', 't_two', 't_three', 't_four', 't_five', 't_end')] + [card]
    A.run('python3', f'{ROOT}/template/scripts/tactical-music-bed.py', '--track', f'{out}/track.wav', '--voice', f'{out}/voice.wav', '--duration', end, '--events', ','.join(f'{h:.3f}' for h in hits), '--end-card', card, '--match', f'{out}/track.wav',
          '--out', f'{out}/bed.wav', '--report', f'{out}/music.report.json')
    V, B = A.load(f'{out}/voice.wav', 2), A.load(f'{out}/bed.wav', 2)
    n = min(len(V), len(B))
    sp = A.speech(L.words, n)
    trim = (A.loud(V[:n][sp]) - UNDER) - A.loud(B[:n][sp])
    E = L.plays['fcp-escape']
    ev = lambda id, type, t, db, visual, **k: dict(id=id, type=type, t=round(t, 3), rel_db=db, visual=visual, **k)
    EV = [ev('trapped', 'HOOK_IMPACT', 0.9, -12, 'the trap closes on him, close and low', sound='impact_hook_sub_b'),
          ev('one', 'TACTICAL_TRANSITION', S['t_one'], -16, 'chapter 1'),
          ev('two', 'TACTICAL_TRANSITION', S['t_two'], -16, 'chapter 2'),
          ev('four', 'TACTICAL_TRANSITION', S['t_four'], -16, 'chapter 4'),
          ev('open', 'DECISION_FREEZE', S['t_open'], -14, 'the first play again: the open man in the middle', sound='shutter_a'),
          ev('five', 'TACTICAL_TRANSITION', S['t_five'], -17, 'chapter 5: the press is broken'),
          ev('net', 'NET', L.film_second('t_rim', E.make), -10, 'the lay-up falls through the ring', sound='net_swish_b'),
          ev('card', 'FINAL_REVEAL', card, -9, 'the last card rises with the logo', sound='resolve_sting_final')]
    json.dump({'version': L.id, 'fps': 30, 'voice': f'{out}/voice.wav', 'words': told, 'duration': end, 'density': {'max_events': 12, 'max_impacts': 2, 'merge_window_s': 0.8}, 'events': EV}, open(f'{out}/events.json', 'w'), indent=1)
    tool = f'{ROOT}/tools/audio/e2a_sound_events.py'
    print(A.run('python3', tool, 'render', f'{out}/events.json', '--out', f'{out}/sfx').stdout[-600:])
    print(A.run('python3', tool, 'mix', '--voice', f'{out}/voice.wav', '--music', f'{out}/bed.wav', '--sfx', f'{out}/sfx/sfx_sum.wav', '--out', f'{out}/mix.wav', '--lufs', '-14', '--limit', '-2.2', '--music-db', f'{trim:.2f}').stdout[-400:])
    json.dump({'track': TRACK, 'music_trim_db': round(trim, 2), 'music_under_voice_db': UNDER, 'splices': plan(), 'events': EV}, open(f'{out}/sound.report.json', 'w'), indent=1)


def build(anim, tier=None):
    ws = words()
    L = Lab('E2A-FULL-COURT-PRESS-BREAK-V002-TRIAL', F.PEOPLE, anim, ws, tier)
    T, E, M, R = (L.play(f'fcp-{k}') for k in ('trap', 'escape', 'middle', 'reverse'))
    say, Fl, ring = L.say, F.F, F.ring
    t, e, m, r = T.M, E.M, M.M, R.M
    safe = (0.1, 0.1, 0.3, 0.27)
    chapter = lambda t0, t1, n, text, size=140: L.title(t0, t1, [f'*{n}*  {text}'], size=size, y=0.12)
    cl = lambda ids, **k: {'ids': ids, 'ball': True, 'safe': safe, 'rest': 0.2, **k}

    # HOOK A: low and close on the trap, then the pick-up from the other side
    L.shot('t_trap', 0, T, t['dribble'] + 0.2, [('run', t['trap_set'] + 0.1, 0.85), ('hold', None)], None, 'social', 'trapped at half court: close and low beside the sideline', allow=['line', 'angle', 'replay'],
           run={'need': [(0, cl(['O1', 'X2'])), (1.2, cl(['O1', 'X2', 'X4']))], 'yaw': [(0, 32), (1.6, 48)], 'pitch': [(0, 74), (1.6, 72)], 'fov': [(0, 30)], 'look': 0.4},
           floor=[Fl('pressureZone', 0.9, say("That's") - 0.05, ball='O1', d=['X2', 'X4'])])
    L.title(0.1, 1.3, ['*Trapped*'], size=220, y=0.12)
    t1 = say("That's")
    L.shot('t_error', t1, T, t['trap'] - 0.6, [('run', t['end'] - 0.1, 0.9)], None, 'social', 'the error up close: he picks it up and turns his back',
           run={'need': [(0, cl(['O1', 'X2', 'X4']))], 'yaw': [(0, -150), (2.0, -138)], 'pitch': [(0, 74)], 'fov': [(0, 28)], 'look': 0.4},
           floor=[Fl('playerRing', say('bad', a=t1 + 1) - 0.1, say('To') - 0.05, ids=['O1'], state='error', why='the bad decision: ball picked up, back to the floor')],
           again='the same trap, closer', allow=['line', 'angle', 'contact', 'replay'])
    L.title(say('bad', a=t1 + 1) - 0.05, say('To') - 0.1, ['Bad *decision*'], size=190, y=0.12)
    # five things: the press waits for the throw-in, close on the inbounder
    t2 = say('To')
    L.shot('t_press', t2, R, 0.15, [('run', r['inbound'] + 0.6, 0.55)], None, 'social', 'the press waits for the throw-in, close on the ball', allow=['line', 'angle'],
           run={'need': [(0, cl(['O1', 'X1', 'X2']))], 'yaw': [(0, 160), (3.5, 172)], 'pitch': [(0, 70)], 'fov': [(0, 36)], 'look': 0.35}, again='the press before the ball is in')
    L.title(t2 + 0.05, say('One') - 0.1, ['Break the', '*press*'], size=170, y=0.12)
    # 1: the corner, at ground level
    t3 = say('One')
    L.shot('t_one', t3, T, t['dribble'] - 0.2, [('run', t['trap_set'] + 0.2, 0.8)], None, 'social', 'the sideline and the half-court line close in, from the floor', allow=['line', 'angle', 'replay'],
           run={'need': [(0, cl(['O1', 'X2'])), (1.4, cl(['O1', 'X2', 'X4']))], 'yaw': [(0, 70), (2.0, 58)], 'pitch': [(0, 72)], 'fov': [(0, 34)], 'look': 0.35},
           floor=[Fl('pressureZone', t3 + 0.6, say('Two') - 0.05, ball='O1', d=['X2', 'X4'])], again='the corner again, from the floor')
    chapter(t3 + 0.03, say('Two') - 0.1, 1, 'Avoid the corners')
    # 2: the flash, close on the catch, then the turn
    t4 = say('Two')
    L.shot('t_two', t4, M, m['to_middle_c'] - 2.4, [('run', m['to_middle_c'], 0.8), ('run', m['turn'] + 0.5, 0.75)], None, 'social', 'he flashes into the gap, catches and turns: close on the catch',
           run={'need': [(0, cl(['O3', 'X3'], ball=False)), (2.5, cl(['O3', 'X1', 'X3']))], 'yaw': [(0, 84), (4.0, 70)], 'pitch': [(0, 72)], 'fov': [(0, 34)], 'look': 0.4},
           floor=[Fl('openSpace', t4 + 0.2, say('catches') - 0.1, id='O3', r=1.4), Fl('passLine', say('catches') - 0.6, say('Three') - 0.05, a='O1', b='O3', state='done', **{'from': 'to_middle', 'to': 'to_middle_c'})],
           again='a new play from the same throw-in, not a replay', allow=['line', 'angle'])
    chapter(t4 + 0.03, say('He', a=t4) - 0.1, 2, 'Use the middle')
    L.title(say('face', a=t4) - 0.1, say('Three') - 0.1, ['Face *up*'], size=200, y=0.12)
    # 3: reverse, close behind the ball
    t5 = say('Three')
    L.shot('t_three', t5, R, r['back'] - 0.9, [('run', r['attack'] + 1.6, 1.0)], None, 'social', 'back, then across: the camera stays with the ball, the far side opens', allow=['line', 'angle'],
           run={'need': [(0, cl(['O1', 'O4'])), (1.8, cl(['O4', 'O2'])), (3.4, cl(['O2']))], 'yaw': [(0, -96), (5.0, -80)], 'pitch': [(0, 68)], 'fov': [(0, 44)], 'look': 0.3},
           floor=[Fl('passLine', t5 + 0.3, t5 + 1.9, a='O1', b='O4', state='done', **{'from': 'back', 'to': 'back_c'}), Fl('passLine', t5 + 1.9, say('Four') - 0.05, a='O4', b='O2', state='done', **{'from': 'across', 'to': 'across_c'})],
           again='a new play from the same throw-in, not a replay')
    chapter(t5 + 0.03, say('The', a=t5) - 0.1, 3, 'Switch sides')
    # 4: the trap, the pivot and the pass over, close
    t6 = say('Four')
    L.shot('t_four', t6, E, e['trap_set'] - 1.4, [('run', e['trap_set'] + 0.1, 1.0), ('hold', None)], None, 'social', 'the trap closes on him again: stay calm', allow=['line', 'angle', 'contact'],
           run={'need': [(0, cl(['O1', 'X2', 'X4']))], 'yaw': [(0, 100), (2.4, 90)], 'pitch': [(0, 74)], 'fov': [(0, 28)], 'look': 0.4},
           floor=[Fl('pressureZone', t6 + 0.8, say("If you've", a=t6) - 0.05, ball='O1', d=['X2', 'X4'], walls=False)], again='the escape play, its trap first')
    chapter(t6 + 0.03, say('stay', a=t6) - 0.1, 4, 'Stay calm')
    t7 = say("If you've", a=t6)
    L.shot('t_pivot', t7, E, e['trap_set'], [('run', e['over'], 0.55), ('run', e['over_c'] + 0.2, 0.7), ('run', e['broken'], 1.0)], None, 'social', 'ball up, pivot, pass over the trap: right beside him',
           run={'need': [(0, cl(['O1', 'X2', 'X4'])), (3.0, cl(['O1', 'X2', 'X4', 'O3']))], 'yaw': [(0, -60), (5.0, -44)], 'pitch': [(0, 74), (5.0, 70)], 'fov': [(0, 26), (3.0, 32)], 'look': 0.4},
           floor=[Fl('pivotFoot', say('protect', a=t7) - 0.1, say('Then', a=t7) - 0.05, id='O1', **{'from': 'trap_set', 'to': 'over'}), Fl('passLine', say('Then', a=t7), say('Two', a=t7 + 3) - 0.05, a='O1', b='O3', state='done', **{'from': 'over', 'to': 'over_c'})],
           again='the same trap, played right', allow=['line', 'angle', 'contact'])
    L.title(say('protect', a=t7) - 0.05, say('Then', a=t7) - 0.1, ['Ball up.', '*Pivot.*'], size=180, y=0.12)
    L.title(say('Then', a=t7), say('Two', a=t7 + 3) - 0.1, ['Over or *around*'], size=170, y=0.12)
    t8 = say('Two', a=t7 + 3)
    L.shot('t_open', t8, T, t['trap_set'] - 0.4, [('run', t['trap_set'] + 0.2, 0.5), ('hold', None)], None, 'social', 'the first play again: two on him, the man in the middle alone',
           run={'need': [(0, cl(['O1', 'X2', 'X4', 'O3']))], 'yaw': [(0, 8)], 'pitch': [(0, 62)], 'fov': [(0, 40)], 'look': 0.3},
           floor=[Fl('doubleTeam', t8 + 0.05, t8 + 0.6, id='O1', d=['X2', 'X4']), Fl('openSpace', t8 + 0.6, say('Five', a=t8) - 0.05, id='O3', r=1.5), Fl('passLine', t8 + 0.6, say('Five', a=t8) - 0.05, a='O1', b='O3', state='open')],
           again='the opening trap again, now with the open man', allow=['replay', 'line', 'angle'])
    # 5: attack, close in the lane, then the rim
    t9 = say('Five', a=t8)
    L.shot('t_five', t9, E, e['broken'], [('run', e['two_one_c'], 1.0)], None, 'social', 'the press is broken: he attacks, close behind the ball',
           run={'need': [(0, cl(['O3', 'O2'])), (2.0, cl(['O2', 'O5', 'X5']))], 'yaw': [(0, -4), (3.6, 6)], 'pitch': [(0, 68)], 'fov': [(0, 38)], 'look': 0.35},
           again='a new play from the same throw-in, not a replay', allow=['line', 'angle'])
    chapter(t9 + 0.03, say("Don't", a=t9) - 0.1, 5, 'Attack', size=160)
    t10 = say('Go', a=t9)
    L.shot('t_rim', t10, E, (E.make or e['end']) - 1.25, [('run', (E.make or e['end']) + 0.5, 0.9)], None, 'social', 'straight at the rim: the lay-up, close',
           run={'need': [(0, {'ids': ['O5'], 'rim': True, 'safe': (0.1, 0.1, 0.22, 0.24), 'rest': 0.3})], 'yaw': [(0, 40), (1.4, 28)], 'pitch': [(0, 70)], 'fov': [(0, 30)]}, allow=['angle', 'line'])
    # question: the five lessons over the break, close on the ball
    t11 = say('Which')
    L.shot('t_end', t11, E, e['over'], [('run', e['attack'] + 1.0, 0.75)], None, 'social', 'the break again under the five lessons',
           run={'need': [(0, cl(['O1', 'O3'])), (1.5, cl(['O3', 'O2']))], 'yaw': [(0, 176), (3.0, 168)], 'pitch': [(0, 64)], 'fov': [(0, 42)], 'look': 0.3},
           again='the break again under the five lessons', allow=['replay', 'line', 'angle'])
    L.layer('recap', t11, say('Save') - 0.1, items=[{'word': w, 'at': round(0.15 + 0.32 * i, 2)} for i, w in enumerate(F.LESSONS)], y=0.15)
    L.subtitles(SUBS)
    return L


def times(ws):
    card = next(x['start'] for x in ws if x['word'].lower().startswith('save'))
    end = round(ws[-1]['end'] + TAIL, 2)
    return card, end


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out'), ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/fcp/anim')), ap.add_argument('--srt'), ap.add_argument('--clean', action='store_true'), ap.add_argument('--tier')
    ap.add_argument('--voice', help='write the spliced voice here and stop'), ap.add_argument('--audio', help='also build the trial sound in this folder')
    a = ap.parse_args()
    if a.voice:
        print('voice', voice(a.voice), 's', plan())
        json.dump(words(), open(os.path.splitext(a.voice)[0] + '.words.json', 'w'))
        return
    L = build(a.anim, a.tier)
    card, end = times(L.words)
    e = L.edit(end, card, F.CTA, a.clean)
    e, _ = upgrade(e, 'v3', tier=a.tier)
    for s in e['shots']:
        s['overrides']['court']['banks']['k'] = 4
    json.dump(e, open(a.out, 'w'))
    if a.audio:
        audio(a.audio, L, card, end)
    if a.srt:
        open(a.srt, 'w').write(L.srt())
    print(a.out, round(sum(s['duration'] for s in e['shots']), 2), 's', len(e['shots']), 'shots', 'card', card, 'end', end)


if __name__ == '__main__':
    main()
