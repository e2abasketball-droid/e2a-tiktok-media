#!/usr/bin/env python3
"""THE HYBRID REEL, 3D half: a real play is shown first (real footage, cut elsewhere: tools/gev2/pieces/hybrid_real.py), then the same play
is explained again with Graphics Engine V3. Format made for the two Milan reels (owner brief 25 Dec 2026, IG reference DhYKYC7xBO4:
"first the play explained like in the video, then our 3D graphics explaining it too").

This file only writes the 3D film (an edit JSON for scripts/gev2-export.mjs). It is driven by a story whose scenes are written in the
words of the ONE voice take (global seconds of the take; the 3D film starts at `t0` of the story), so the same generator serves any play:

    python3 tools/gev2/pieces/hybrid.py tools/gev2/pieces/stories/milan-a.json --anim DIR --out edit.json [--srt subs.srt] [--check]

STORY   {"id", "play", "words", "t0", "end", "kits", "scenes": [...], "titles": [...], "labels": [...], "subs": [...], "mark": t}
SCENE   {"beat", "from": "<word>" | 0, "style": "tacticalV21" | "socialV21", "role", "why",
         "K": [[when, play second], ...]             when = seconds in the shot | "w:<word>" | "end"
         "cam": {"kind": "fit", "ids", "times", "yaw", "pitch", "fov", "rim", "push", "near": {...same, "at": when}}
              | {"kind": "follow", "ids", "yaw": [a, b], "pitch": [a, b], "fov", "rim", "ball"}
         "floor": [{"painter", "args", "clip": [when | "p:<play second or mark>", ...]}], "calm": [ids], "again": "why the play runs again"}
RULES   gold = the attacker who matters, red = only the defender who loses his place; dashed = what has not happened yet (the Spain
        back screen that never comes); never more than two floor graphics at once; titles are headline layers placed by placement.py.
"""
import argparse
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path[:0] = [os.path.join(ROOT, 'tools', 'gev2'), os.path.join(ROOT, 'tools')]
from gev2.pieces import reads as RD  # noqa: E402
from gev2.pieces import tactical as T  # noqa: E402
from gev2.pieces.tactical21 import clip_at, follow  # noqa: E402

FPS = 30
ALL = RD.ALL
SAFE = (0.04, 0.04, 0.215, 0.3)
ALLOW = ['line', 'angle', 'flight', 'replay', 'contact', 'speed']


class Film:
    def __init__(self, S, anim, words, clean=False):
        self.S, self.clean = S, clean
        self.t0 = float(S['t0'])
        self.words = [{**w, 'start': round(w['start'] - self.t0, 3), 'end': round(w['end'] - self.t0, 3)} for w in words if w['end'] > self.t0 - 0.05]
        self.b = RD.Branch(S['play'], anim)
        self.M = self.b.M
        self.look = {'kits': S.get('kits', {'O': 'white', 'X': 'navy'})}
        self.shots, self.cues = [], []
        self.end = round(float(S['end']) - self.t0, 3)
        # cuts: every scene starts 0.1 s before its first word (the first one at 0), the last one ends at `end`
        cuts = [0]
        for sc in S['scenes'][1:]:
            cuts.append(int(round((self.say(sc['from']) - 0.1) * FPS)))
        cuts.append(int(round(self.end * FPS)))
        assert all(b > a for a, b in zip(cuts, cuts[1:])), cuts
        self.cuts = cuts

    # ---- words
    def say(self, first, last=None, a=0.0):
        return RD.Film.say(self, first, last, a)

    def when(self, x, k, K=None):
        """a time inside shot k: seconds, 'w:<word>[@+0.2]' (its start), 'e:<word>' (its end), 'end', 'p:<play second or mark>' (through the shot's time map)"""
        d = (self.cuts[k + 1] - self.cuts[k]) / FPS
        if isinstance(x, (int, float)):
            return float(x) if x >= 0 else d + float(x)
        if x == 'end':
            return d
        m = re.fullmatch(r'([we]):(.+?)(?:@([+-][\d.]+))?', x)
        if m:
            w = m.group(2)
            t = self.say(w) if m.group(1) == 'w' else self.say(w, w.split()[-1])
            return t - self.cuts[k] / FPS + float(m.group(3) or 0)
        if x.startswith('p:'):
            v = x[2:]
            p = float(v) if v.replace('.', '').isdigit() else self.M[v]
            return clip_inv(K, p)
        raise ValueError(x)

    # ---- one shot
    def shot(self, k, sc):
        b = self.b
        d = (self.cuts[k + 1] - self.cuts[k]) / FPS
        K = [[round(self.when(w, k), 4), round(self.play_t(p), 4)] for w, p in sc['K']]
        K[0][0] = 0.0
        if K[-1][0] < d - 1e-6:
            # the last run goes on at the speed it had (or holds when it was a hold)
            if len(K) > 1 and K[-1][0] > K[-2][0]:
                rate = (K[-1][1] - K[-2][1]) / (K[-1][0] - K[-2][0])
            else:
                rate = 0.0
            K.append([round(d, 4), round(min(b.play['duration'] - 0.01, K[-1][1] + rate * (d - K[-1][0])), 4)])
        K = [q for i, q in enumerate(K) if i == 0 or q[0] > K[i - 1][0] + 1e-4]
        c = sc['cam']
        if c['kind'] == 'fit':
            P = b.crowd(c['ids'], [self.play_t(t) for t in c['times']], rim=c.get('rim', True), ball=c.get('ball', False))
            cam0 = T.fit(P, c['yaw'], c['pitch'], c['fov'], tuple(c.get('safe', SAFE)), rest=c.get('rest', 0.12))
            moves = []
            if 'near' in c:
                n = c['near']
                P2 = b.crowd(n['ids'], [self.play_t(t) for t in n['times']], rim=n.get('rim', True))
                moves.append((self.when(n['at'], k), d + 0.3, T.fit(P2, n.get('yaw', c['yaw']), n.get('pitch', c['pitch']), n.get('fov', c['fov']), tuple(n.get('safe', SAFE)), rest=n.get('rest', 0.12))))
            cam = T.moves(cam0, moves, d, push=c.get('push', 0.004))
        else:
            need = [(0, {'ids': c['ids'], 'ball': c.get('ball', True), 'rim': c.get('rim', False), 'safe': tuple(c.get('safe', (0.07, 0.07, 0.25, 0.27))), 'rest': c.get('rest', 0.25)})]
            if c.get('make'):
                need.append((clip_inv(K, b.shot['t0']), {'ids': [b.finisher], 'rim': True, 'extra': b.arc(b.shot['t0'], b.make), 'safe': (0.07, 0.07, 0.22, 0.24), 'rest': 0.3}))
            cam = follow(b, K, d, need, [(0, c['yaw'][0]), (d, c['yaw'][1])], [(0, c['pitch'][0]), (d, c['pitch'][1])], [(0, c['fov'])], look=c.get('look', 0.3), calm=c.get('calm', 0.45))
        fl = []
        for f in sc.get('floor', []):
            z0, z1 = (self.when(x, k, K) for x in f['clip'])
            args = {q: (self.play_t(v) if q in ('t', 'from', 'to') and isinstance(v, str) else v) for q, v in f.get('args', {}).items()}
            if f['painter'] == 'line':
                fl.append(line(args, z0, z1))
                continue
            fl.append({'painter': f['painter'], 'args': args, 'clip': [round(max(0.0, z0), 3), round(min(d, z1), 3)], 'in': f.get('in', 0.25), 'out': f.get('out', 0.25),
                       **({'beat': f['beat']} if 'beat' in f else {})})
        style = sc.get('style', 'tacticalV21')
        over = {**self.look, 'court': RD.FLOOR if style == 'socialV21' else RD.BOARD}
        ess = sc.get('ess', ALL)
        s = {'anim': f'gev2/anim/{b.name}.anim.json', 'play': b.play, 'intel': b.intel, 'style': style, 'overrides': over, 'fps': FPS, 'shotClock': b.play.get('shotClock', 14),
             'duration': round(d, 4), 'time': K, 'camera': cam,
             'cam': {'role': sc.get('role', 'tactical'), 'beat': sc['beat'], 'why': sc.get('why', ''), 'essential': [{'ids': ess, 't0': K[0][1], 't1': K[-1][1]}], 'allow': sc.get('allow', ALLOW)}}
        if fl and not self.clean:
            s['floor'] = fl
        if sc.get('calm') and not self.clean:
            s['calm'] = [{'clip': [0.0, round(d + 0.3, 3)], 'players': sc['calm'], 'k': sc.get('calm_k', 0.55), 'in': 0.5, 'out': 0.4}]
        if style == 'tacticalV21':
            s['look'] = 'tactical'
        for q in ('again', 'judge', 'tier', 'fx'):
            if q in sc:
                s[q] = sc[q]
        self.shots.append(s)

    def play_t(self, p):
        if isinstance(p, (int, float)):
            return float(p)
        if '+' in p:
            m, o = p.split('+')
            return self.M[m] + float(o)
        if '-' in p and p.rsplit('-', 1)[1].replace('.', '').isdigit():
            m, o = p.rsplit('-', 1)
            return self.M[m] - float(o)
        return self.b.make if p == 'make' else self.M[p]

    # ---- words over the picture
    def layers(self):
        S, L = self.S, []
        gs = lambda w: self.say(w) if isinstance(w, str) else float(w) - self.t0
        for t in S.get('titles', []):
            a = gs(t['from']) - 0.1
            z = gs(t['to']) - 0.05 if t.get('to') is not None else self.end - 0.05
            L.append({'type': 'headline', 't0': round(max(0.05, a), 3), 't1': round(z, 3),
                      'args': {'lines': t['lines'], 'at': [0.0] * len(t['lines']), 'plate': False,
                               'auto': {'size': t.get('size', 66), 'min': t.get('min', 46), 'prefer': 'top', 'align': ['left', 'right', 'center'], 'min_dur': 0.6}}})
        H = [x for x in L if x['type'] == 'headline']
        for p, q in zip(H, H[1:]):                      # one headline at a time: the next one starts where this one ends
            p['t1'] = round(min(p['t1'], q['t0'] - 0.02), 3)
        for who, text, w0, w1 in S.get('labels', []):
            L.append({'type': 'callout', 't0': round(gs(w0) - 0.1, 3), 't1': round(gs(w1) - 0.1, 3), 'args': {'on': who, 'text': text, 'dx': 0.06, 'dy': -0.07}})
        if S.get('mark') is not None:
            L.append({'type': 'mark', 't0': round(float(S['mark']) - self.t0, 3), 't1': round(self.end, 3), 'args': {}})
        cues, a = [], 0.0
        for first, last, text in S['subs']:
            x = self.say(first, a=a)
            y = self.say(first, last, a=a)
            cues.append({'t0': round(max(0.0, x - 0.05), 3), 't1': round(min(self.end, y + 0.15), 3), 'text': text})
            a = y - 0.01
        for p, q in zip(cues, cues[1:]):
            p['t1'] = round(min(p['t1'], q['t0']), 3)
        self.cues = cues
        L.append({'type': 'subtitles', 't0': 0, 't1': round(self.end, 3), 'args': {'cues': cues, **S.get('sub_args', {})}})
        return L

    def edit(self):
        for k, sc in enumerate(self.S['scenes']):
            self.shot(k, sc)
        got = sum(round(s['duration'] * FPS) for s in self.shots)
        assert got == self.cuts[-1], (got, self.cuts[-1])
        L = [] if self.clean else self.layers()
        if self.clean:
            self.layers()
        return {'format': 'reel', 'fps': FPS, 'id': self.S['id'], 'shots': self.shots, 'cuts': [], 'layers': L}

    def check(self):
        out, b = [], self.b
        for p, q in zip(self.cues, self.cues[1:]):
            if q['t0'] - p['t1'] > 2.9:
                out.append(f"nobody speaks from {p['t1']:.1f} to {q['t0']:.1f} s")
        out += [f"subtitle line too long: {q['text']!r}" for q in self.cues if max(map(len, q['text'].split('\n'))) > 32]
        for s in self.shots:
            if max(y for _, y in s['time']) > b.play['duration'] + 1e-6:
                out.append(f"{s['cam']['beat']}: play time beyond the end of the play")
            if any(q[1] < p[1] - 1e-6 for p, q in zip(s['time'], s['time'][1:])) and not s.get('again'):
                out.append(f"{s['cam']['beat']}: play time runs backwards without `again`")
        return out

    def facts(self):
        b, M = self.b, self.M
        sh = b.shot['player']
        nd = lambda t: round(min(math.dist(b.at(x, t)[:2], b.at(sh, t)[:2]) for x in ALL if x[0] == 'X'), 2)
        catch = next((v for k, v in M.items() if k.endswith('.catch') and k.startswith('skip')), None)
        return {'shooter': sh, 'nearest_defender_at_catch_m': nd(catch) if catch else None, 'nearest_defender_at_release_m': nd(b.shot['t0']),
                'shot_distance_m': round(math.dist(b.at(sh, b.shot['t0'])[:2], T.HOOP[:2]), 2), 'make_s': round(b.make, 2)}


def clip_inv(K, p):
    """the shot second at which the play reaches second p (first time)"""
    for (a, x), (b, y) in zip(K, K[1:]):
        if (x - p) * (y - p) <= 0 and y != x:
            return a + (b - a) * (p - x) / (y - x)
        if y == x == p:
            return a
    return K[-1][0] if p >= K[-1][1] else K[0][0]


def line(a, z0, z1):
    args = {'a': a['a'], 'b': a['b'], 'color': a.get('color', '#FFFFFF'), 'width': a.get('width', 0.045), 'draw': a.get('draw', 0.35)}
    if 'dash' in a:
        args['dash'] = a['dash']
    if a.get('why'):
        args.update({'why': a['why'], 'error': True})
    return {'painter': 'pass', 'args': args, 'clip': [round(z0, 3), round(z1, 3)], 'in': 0.15, 'out': 0.25}


def load(path):
    here = os.path.dirname(os.path.abspath(path))
    s = json.load(open(path))
    w = json.load(open(s['words'] if os.path.isabs(s['words']) else os.path.join(here, s['words'])))
    w = w['words'] if isinstance(w, dict) else w
    return s, [{'word': x.get('word', x.get('text')), 'start': x['start'], 'end': x['end']} for x in w]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('story')
    ap.add_argument('--anim', default=os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))
    ap.add_argument('--out', default='/tmp/gev2/hybrid.json')
    ap.add_argument('--clean', action='store_true')
    ap.add_argument('--srt')
    ap.add_argument('--check', action='store_true')
    ap.add_argument('--plays', help='folder whose plays win over the ones of template/tactical/plays (mirrored plays of a trial version)')
    a = ap.parse_args()
    RD.FIRST = a.plays
    S, words = load(a.story)
    f = Film(S, a.anim, words, a.clean)
    e = f.edit()
    bad = f.check()
    print('\n'.join('CHECK ' + x for x in bad) or 'CHECK nothing found')
    print('FACTS', json.dumps(f.facts()))
    print('CUTS', [round(c / FPS, 2) for c in f.cuts])
    if a.check:
        sys.exit(1 if bad else 0)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(e, open(a.out, 'w'))
    if a.srt:
        open(a.srt, 'w').write(RD.srt(f.cues))
    print(f"{a.out}: {sum(s['duration'] for s in e['shots']):.2f} s, {len(e['shots'])} shots")


if __name__ == '__main__':
    main()
