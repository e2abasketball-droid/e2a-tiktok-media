#!/usr/bin/env python3
"""E2A COACHING LAB: the reel format for DRILLS (episode = plays + voice + one film file).

Other pieces explain a play to a player; this one tells a COACH how to run, watch and correct a drill. Few players, people who change team, two baskets, an error and its correction from the same
picture. An episode file (example: template/tactical/episodes/coachinglab/cl001v2/film.py) builds a `Lab` and writes its shots with the voice in hand:

    L = Lab('E2A-CL-001-V002', people, anim_dir, words, plays=['cl2-rep', ...])
    r = L.play('cl2-rep')
    L.shot('commit', 26.9, r, [('run', t1, .6), ('hold', None)], L.see(r, ['O1', 'X2'], [t0, t1], yaw=-62, pitch=74), 'social', 'why this shot exists')
    L.title(27.0, 28.2, ['Commit the', '*defender*'])
    json.dump(L.edit(end=51.0), ...)

RULES of the format: basketball in the first frame; every sentence is an instruction to the coach; a useful change of picture every 1 to 3 s; at most two graphics at a time; the attack goes up
the screen in every teaching view (the 2v1 to the other basket is written in its own turned frame); red = the mistake, gold = attack and solution, pale blue = defence; never a split screen:
error and correction follow each other from ONE camera; no ball bounce in the sound.
Time of a shot: the same parts as tactical21.clock (('run', play second, speed), ('hold', seconds or None = what is left)).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import tactical as T  # noqa: E402
from anim import Anim  # noqa: E402
from gev2.pieces.reads import BOARD, FLOOR, PLAYS, Branch, exact, srt  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = 30
KIT = {'O': 'white', 'X': 'navy'}
#: both baskets stand on the floor, the light reaches the whole court when a shot needs it
HALL = {'basket2': True}
WHOLE = {'light': {'pool': {'r0': 13, 'r1': 24, 'min': 0.62, 'follow': 0, 'c': [0, 14]}}}
#: free part of the picture (left, right, top, bottom): title above, subtitle below
SAFE = {'title': (0.05, 0.05, 0.27, 0.27), 'low': (0.06, 0.06, 0.2, 0.27), 'hero': (0.08, 0.08, 0.3, 0.2), 'full': (0.03, 0.03, 0.17, 0.2)}
STYLE = {'social': 'socialV21', 'tactical': 'tacticalV21'}


def cast():
    """the characters of the squad as data (template/src/gev2/cast.ts)"""
    s, out = open(f'{ROOT}/template/src/gev2/cast.ts').read(), {}
    for k, body in re.findall(r"^  (c\d+): (\{.*\}),$", s, re.M):
        js = re.sub(r"([{,]\s*)([A-Za-z_]\w*):", r'\1"\2":', body.replace("'", '"'))
        out[k] = {q: v for q, v in json.loads(js).items() if q != 'profile'}
    return out


class Drill(Branch):
    """a play with its bodies; unlike a `Branch` it may end without a shot (an error that is stopped)"""

    def __init__(self, name, anim_dir):
        if any(b['type'] in ('shot', 'layup', 'dunk') for b in json.load(open(f'{PLAYS}/{name}.json'))['ball']):
            return super().__init__(name, anim_dir)
        self.name = name
        self.play, self.intel = (json.load(open(f'{PLAYS}/{name}{e}')) for e in ('.json', '.intel.json'))
        self.anim = Anim.load(f'{anim_dir}/{name}.anim.json')
        self.J = {i: self.anim.joints(i) for i in self.anim.players}
        self.M, self.shot, self.make = self.play['marks'], None, None


class Lab:
    def __init__(self, id, people, anim_dir, words, tier=None):
        """people = {number: (character, 'O' | 'X')}: who he is and the shirt he wears all film long, whatever his team is in a phase"""
        self.id, self.people, self.dir, self.words, self.tier = id, people, anim_dir, words, tier
        self.C, self.shots, self.L, self.cues, self.at, self.plays = cast(), [], [], [], {}, {}

    # ---- what there is
    def play(self, name):
        self.plays[name] = b = Drill(name, self.dir)
        return b

    def say(self, first, last=None, a=0.0):
        """film second at which these words begin (or `last` ends)"""
        n = lambda s: re.sub(r"[^\w' -]", '', s.lower())
        w, f = self.words, n(first).split()
        i = next((i for i in range(len(w)) if w[i]['start'] >= a - 1e-6 and [n(x['word']) for x in w[i:i + len(f)]] == f), None)
        if i is None:
            raise SystemExit(f'the voice does not say "{first}" after {a}')
        return w[i]['start'] if last is None else next(x['end'] for x in w[i:] if n(x['word']) == n(last))

    def dress(self, play, over=None):
        """shirt, number and face of everybody in a play; `over` = other people in the same places ({'O1': 6})"""
        c = {**play['clCast'], **(over or {})}
        o = {i: {'num': str(n), 'kit': KIT[self.people[n][1]], 'character': self.C[self.people[n][0]]} for i, n in c.items() if n}
        return {**o, **{h: {'hide': True} for h in [*play['clHidden'], *[i for i, n in c.items() if not n]]}}

    # ---- cameras
    def see(self, b, ids, times, yaw, pitch, fov=30, safe='title', rest=0.2, rim=False, ball=False, extra=()):
        """nearest camera of this view that keeps these people (whole bodies) at these play seconds in the free part of the picture"""
        return T.fit(b.crowd(ids, times, rim=rim, ball=ball, extra=extra), yaw, pitch, fov, SAFE[safe] if isinstance(safe, str) else safe, rest=rest)

    # ---- one shot
    def shot(self, name, t, b, p0, parts, cam, style, why, role=None, legs=(), push=0.012, people=None, floor=(), fx=(), calm=(), labels=(), whole=False, essential=None, allow=(), again=None, run=None):
        """t = film second at which it begins; cam = a pose, `legs` = [(clip a, clip b, pose)]; run = arguments of `follow` instead of a pose"""
        self.at[name] = len(self.shots)
        self.shots.append(dict(name=name, t=t, b=b, p0=p0, parts=parts, cam=cam, style=style, why=why, role=role, legs=legs, push=push, people=people, floor=floor, fx=fx, calm=calm, labels=labels, whole=whole,
                               essential=essential, allow=allow, again=again, run=run))

    def _shot(self, s, d):
        b, K = s['b'], exact(round(s['p0'], 3), s['parts'], d)
        s['K'] = K
        if s['run']:
            r = dict(s['run'])
            cam = follow(b, K, d, r['need'], r['yaw'], r['pitch'], r['fov'], look=r.get('look', 0.3), calm=r.get('calm', 0.35), free=r.get('free', False))
        else:
            cam = T.moves(s['cam'], list(s['legs']), d, push=s['push'])
        over = {'kits': {'O': 'white', 'X': 'navy'}, 'court': {**(FLOOR if s['style'] == 'social' else BOARD), **({'reach': 29.6} if s['whole'] else {})}, 'arena': HALL, **(WHOLE if s['whole'] else {})}
        c = lambda g: {**g, 'clip': [round(max(0.0, g['clip'][0] - s['t']), 3), round(min(d, g['clip'][1] - s['t']), 3)]}          # graphics are written in film seconds
        out = {'anim': f'gev2/anim/{b.name}.anim.json', 'play': b.play, 'intel': b.intel, 'style': STYLE[s['style']], 'overrides': over, 'players': self.dress(b.play, s['people']), 'fps': FPS,
               'duration': round(d, 4), 'time': K, 'camera': cam, 'look': s['style'],
               'cam': {'role': s['role'] or ('hero' if s['style'] == 'social' else 'tactical'), 'beat': s['name'], 'why': s['why'], 'essential': s['essential'] or [],
                       **({'allow': list(s['allow'])} if s['allow'] else {})}}
        for k in ('floor', 'fx', 'calm', 'labels'):
            if s[k]:
                out[k] = [c(g) for g in s[k]]
        if s['again']:
            out['again'] = s['again']
        return out

    # ---- words
    def title(self, t0, t1, lines, size=168, y=0.137, at=None, rule=False, **a):
        self.L.append({'type': 'statement', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'lines': lines, 'size': size, 'y': y, 'rule': rule, **({'at': at} if at else {}), **a}})

    def _settle(self, ts):
        """a title that begins or ends beside a cut begins or ends ON it and its shade stands from the first frame: otherwise the picture gets darker a moment after every cut"""
        for q in self.L:
            if q['type'] == 'statement':
                (a, b), join = (min(ts, key=lambda f: abs(f / FPS - q[k])) for k in ('t0', 't1')), set(q['args'].pop('join', '').split())
                if abs(a / FPS - q['t0']) <= 0.16:
                    q['t0'] = round(a / FPS - 0.004, 4)
                    join.add('in')
                if abs(b / FPS - q['t1']) <= 0.27:
                    q['t1'] = round(b / FPS - 0.004, 4)
                    join.add('out')
                if join:
                    q['args']['join'] = ' '.join(sorted(join))

    def layer(self, type, t0, t1, shot=None, **args):
        self.L.append({'type': type, 't0': round(t0, 3), 't1': round(t1, 3), 'args': args, **({'shot': self.at[shot]} if shot else {})})

    def subtitles(self, texts):
        """the whole voice in order, one entry per picture of text ('\\n' = second line): the words file gives the seconds"""
        n = lambda s: re.sub(r"[^\w]", '', s.lower())
        i, cues = 0, []
        for x in texts:
            k = len(x.split())
            got = self.words[i:i + k]
            assert [n(g['word']) for g in got] == [n(q) for q in x.split()], (x, [g['word'] for g in got])
            cues.append({'t0': round(max(0, got[0]['start'] - 0.05), 3), 't1': round(got[-1]['end'] + 0.12, 3), 'text': x})
            i += k
        assert i == len(self.words), 'words of the voice without a subtitle'
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']) if q['t0'] - p['t1'] > 0.25 else q['t0'], 3)
        self.cues = cues

    def play_second(self, name, film_t):
        """play second that a shot shows at a film second"""
        from gev2.pieces.tactical21 import play_at
        s = self.shots[self.at[name]]
        return play_at(s['K'], film_t - s['t'])

    def film_second(self, name, play_t):
        s = self.shots[self.at[name]]
        return round(s['t'] + clip_at(s['K'], play_t), 3)

    def edit(self, end, card, cta, clean=False):
        """card = film second of the last card, cta = its texts"""
        ts = [round(s['t'] * FPS) for s in self.shots] + [round(card * FPS)]
        assert ts == sorted(ts) and ts[0] == 0, ts
        out = [self._shot(s, (b - a) / FPS) for s, a, b in zip(self.shots, ts, ts[1:])]
        layers = []
        self._settle(ts)
        if not clean:
            last = self.shots[-1]
            out.append({**{k: out[-1][k] for k in ('anim', 'play', 'intel', 'style', 'overrides', 'players', 'fps')}, 'duration': round(end - ts[-1] / FPS, 4), 'time': [[0, last['K'][-1][1]], [end - card, last['K'][-1][1] + 0.01]],
                        'camera': [{**out[-1]['camera'][-1], 'at': 0}], 'still': 'navy', 'judge': False, 'cam': {'role': 'aerial', 'beat': 'card', 'why': 'last card', 'essential': [], 'allow': ['flight', 'line', 'angle', 'replay', 'contact', 'speed']}})
            layers = [*self.L, {'type': 'subtitles', 't0': 0, 't1': end, 'args': {'cues': self.cues}}, {'type': 'cta', 't0': round(card - 0.12, 3), 't1': end, 'args': cta}]
        return {'format': 'reel', 'fps': FPS, 'id': self.id, **({'tier': self.tier} if self.tier else {}), 'shots': out, 'cuts': [], 'layers': layers}

    def srt(self):
        return srt(self.cues)
