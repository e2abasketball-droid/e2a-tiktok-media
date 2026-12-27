#!/usr/bin/env python3
"""E2A COACHING LAB, format V003 "GAME TO TRAINING": one film, two worlds.

A `TrainingLab` is a `Lab` (coaching_lab.py) whose shots say in which WORLD they are:
  game      premium arena, match kits: only the problem (first seconds)
  training  the performance centre (template/src/gev2/TrainingHall.ts), practice wear, a coach
and that can turn the first into the second in ONE moving shot (`world_shift`): same bodies, same frozen play second, same camera; the practice court grows as a circle on the floor out of the
player who made the mistake (transition `worldShift`). Everything an episode may want to change is in the four tables below or is an argument.

    L = TrainingLab('E2A-CL-002-V001', people, anim_dir, words)
    g = L.play('cl4-game')
    L.shot('problem', 0, g, ..., world='game')
    L.world_shift('shift', t0, t1, g, freeze, end, poses, centre='O1')      # t0 = the picture stops, t1 = the practice court is complete
    L.shot('setup', ...)                                                    # world='training' is the default
    L.panel(6.7, 9.2, 'Setup', '3 attackers', 'full court')
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, '..', '..')]
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.coaching_lab import FPS, HALL, WHOLE, Lab  # noqa: E402

#: DRILL CONFIGURATION: who wears what in each world, by the side he plays on (game) or by person (practice: a bib does not change when the roles do). 'C' = the coach (he does not exist in the game)
WORLDS = {
    'game': {'by': 'side', 'style': 'socialV21', 'kits': {'O': 'navy', 'X': 'white'}, 'numbers': True, 'arena': HALL},
    'training': {'by': 'person', 'style': 'trainingLab', 'kits': {'O': 'practice', 'X': 'practiceBib', 'C': 'coach'}, 'numbers': False, 'arena': {}},
}
COACH_FACE = {'nose': [0.08, 0, 0.5], 'skin': 'c7', 'tone': 3, 'face': {'f7': 1}, 'hair': False, 'ink': '#6B6762', 'wear': [], 'cut': 'crop', 'beard': 'full', 'iris': 'brown'}
#: TRANSITION SYSTEM: radius of the practice court (metres) over the time of the shift: it leaves the player slowly, everybody can see what changes, and then takes the room
FRONT = [(0.0, 0.0), (0.10, 0.45), (0.30, 1.5), (0.50, 3.6), (0.70, 8.0), (0.86, 15.0), (1.0, 34.0)]


class TrainingLab(Lab):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.C['coach'] = COACH_FACE

    def shot(self, name, *a, world='training', keys=None, front=None, overlap=0, **k):
        super().shot(name, *a, **k)
        self.shots[-1].update(world=world, keys=keys, front=front, overlap=overlap)

    def dress(self, play, over=None):
        w, c = WORLDS[self.world], {**play['clCast'], **(over or {})}
        o = {}
        for i, n in c.items():
            who = self.people.get(n)
            if not who or who[1] not in w['kits']:
                o[i] = {'hide': True}
                continue
            kit = w['kits'][i[0] if w['by'] == 'side' else who[1]]
            o[i] = {'num': str(n) if w['numbers'] and who[1] != 'C' else '', 'kit': kit, 'character': self.C[who[0]]}
        return {**o, **{h: {'hide': True} for h in play['clHidden']}}

    def _shot(self, s, d):
        self.world = s['world']
        out = super()._shot(s, d + s['overlap'] / FPS)
        w = WORLDS[s['world']]
        if s['world'] == 'training':
            a = {'training': {'flip': True}} if s['b'].play.get('clMirrored') else {}
            out['style'], out['overrides'] = w['style'], {'arena': a, **({'court': {'reach': 29.6}} if s['whole'] else {})}
        else:
            out['style'] = w['style']
            out['overrides']['kits'] = w['kits']
            out['overrides'].update(WHOLE)
        if s['keys']:
            out['camera'] = s['keys'](s['t'], out['duration'])
        if s['front']:
            out['front'] = s['front']
        return out

    def world_shift(self, name, t0, t1, end, b, freeze, resume, poses, centre, parts, why, floor=(), wave=FRONT, **k):
        """two shots that share one camera. t0 .. t1 = the practice court grows; poses = [(film second, pose)] (eased); the play stands at `freeze` until film second `resume`, then runs (`parts`)"""
        first = poses[0][0]

        def keys(t, length):
            whole = T.moves(poses[0][1], [(poses[0][0] - first, poses[-1][0] - first, poses[-1][1])] if len(poses) == 2 else
                            [(a[0] - first, z[0] - first, z[1]) for a, z in zip(poses, poses[1:])], max(end, poses[-1][0]) - first, push=0.0)
            i = round((t - first) * FPS)
            n = int(round(length * FPS)) + 1
            return [{**whole[max(0, min(len(whole) - 1, i + j))], 'at': round(j / FPS, 4)} for j in range(n)]
        n = round((t1 - t0) * FPS)
        at = b.anim.players[centre].hips[int(freeze * b.anim.fps)]
        front = {'at': [round(float(at[0]), 3), round(float(at[1]), 3)], 'r': [[round(q * (t1 - t0), 3), r] for q, r in wave]}
        self.shift = {'n': n, 'keys': keys}
        self.shot(name, t0, b, freeze, [('hold', resume - t0), *parts], poses[-1][1], 'social', why, front=front, keys=keys, floor=floor, **k)
        prev = self.shots[-2]
        prev.update(overlap=n, keys=keys)
        self.cuts = getattr(self, 'cuts', []) + [{'after': len(self.shots) - 2, 'type': 'worldShift', 'frames': n}]

    def panel(self, t0, t1, label, title, sub=None, tone=None, **a):
        self.L.append({'type': 'trainingPanel', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'label': label, 'title': title, **({'sub': sub} if sub else {}), **({'tone': tone, 'error': tone == 'error', 'why': label} if tone else {}), **a}})

    def drill_title(self, t0, t1, kicker, title, sub=None, **a):
        self.L.append({'type': 'drillTitle', 't0': round(t0, 3), 't1': round(t1, 3), 'args': {'kicker': kicker, 'title': title, **({'sub': sub} if sub else {}), **a}})

    def film(self, end):
        """the film without a last card: it ends on the practice court"""
        ts = [round(s['t'] * FPS) for s in self.shots] + [round(end * FPS)]
        assert ts == sorted(ts) and ts[0] == 0, ts
        out = [self._shot(s, (b - a) / FPS) for s, a, b in zip(self.shots, ts, ts[1:])]
        for s, o in zip(self.shots, out):
            for g in (g for k in ('floor', 'fx', 'calm', 'labels') for g in o.get(k, [])):
                g['clip'][1] = min(g['clip'][1], o['duration'])
        self._settle(ts)
        return {'format': 'reel', 'fps': FPS, 'id': self.id, **({'tier': self.tier} if self.tier else {}), 'shots': out, 'cuts': getattr(self, 'cuts', []),
                'layers': [*self.L, {'type': 'subtitles', 't0': 0, 't1': end, 'args': {'cues': self.cues}}]}
