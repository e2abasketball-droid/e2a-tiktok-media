#!/usr/bin/env python3
"""PROJECT TRIPLE IMPACT - shared edit library (E2A_ZONE_COMPARISON_MASTER, 2026-12-10).

The three versions (A Transformation, B Coaching Challenge, C Basketball Experiment) are three INDEPENDENT edit generators
(_gen-ti-a.py / _gen-ti-b.py / _gen-ti-c.py) over the SAME validated plays (tactical/specs/_gen-ti.py, tools/ti_validate.py).
This module only holds what they share: the plays, the words, camera fitting, the visual grammar and the episode assembly.

Visual grammar (owner brief): cyan = defensive responsibility; gold = protagonist / numbers / structure; green = offensive
opportunity; red = threat / pressure; dashed white = passes; solid yellow = offensive moves.
Engine coordinates: +x = picture LEFT for yaw 0 (plays are emitted already flipped)."""
import json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..'))
sys.path.insert(0, os.path.join(T, 'scripts'))
from tactical_framing import fit_orbit, body_pts, master_keys  # noqa: E402

PLAYS = ['form23', 'form32', 'morph', 'reorg23', 'm2m', 'm2m2', 'drive23', 'drive32', 'wing23', 'wing32']
PL = {k: json.load(open(os.path.join(T, 'tactical', 'plays', f'ti-{k}.json'))) for k in PLAYS}
M = {k: PL[k].get('marks', {}) for k in PL}
STATES = json.load(open(os.path.join(D, 'states', 'TI_STATES.json')))
GOLD, WHITE, RED, GREEN, CYAN, YEL = '#C9A24D', '#FFFFFF', '#E5483A', '#3DDC84', '#6EC6F2', '#F2C94C'
ALL = ['O1', 'O2', 'O3', 'O4', 'O5', 'X1', 'X2', 'X3', 'X4', 'X5']
DEF = ['X1', 'X2', 'X3', 'X4', 'X5']
OFF = ['O1', 'O2', 'O3', 'O4', 'O5']
RIM = (0.0, 1.575)
RIM3 = [(0.0, 1.575, 3.05), (0.0, 1.2, 3.6), (0.9, 1.2, 3.6), (-0.9, 1.2, 3.6)]
CORNERS3 = [(6.9, 0.3, 0.0), (-6.9, 0.3, 0.0)]
ASPECT = 1080 / 1920
SAFE = (0.05, 0.12, 0.2, 0.22)          # left, right (IG/TikTok action rail), top (titles), bottom (subtitles)
SUB_Y = 1610
r3 = lambda x: round(float(x), 3)
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
CHAINS = {'2-3': {'chains': [['X1', 'X2'], ['X3', 'X5', 'X4']], 'links2': [['X1', 'X3'], ['X2', 'X4']],
                  'groups': [(['X1', 'X2'], '2'), (['X3', 'X5', 'X4'], '3')]},
          '3-2': {'chains': [['X1', 'X5', 'X2'], ['X3', 'X4']], 'links2': [['X1', 'X3'], ['X2', 'X4']],
                  'groups': [(['X1', 'X5', 'X2'], '3'), (['X3', 'X4'], '2')]}}


def words(v):
    return json.load(open(os.path.join(D, v, f'ti{v}.words.json')))


def pos(play, pid, t):
    w = PL[play]['tracks'][pid]
    t = max(0.0, min(PL[play]['duration'], t))
    if t <= w[0][0]:
        return w[0][1:3]
    for a, b in zip(w, w[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / max(1e-9, b[0] - a[0])
            return [a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])]
    return w[-1][1:3]


def dist(play, a, b, t):
    p, q = pos(play, a, t), pos(play, b, t)
    return ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5


def rim_dist(play, a, t):
    p = pos(play, a, t)
    return ((p[0] - RIM[0]) ** 2 + (p[1] - RIM[1]) ** 2) ** 0.5


def cam(plays_times, ids, yaw, pitch, fov=48, safe=SAFE, extra=(), aspect=ASPECT, dmax=40):
    """one fixed orbit framing the bodies of `ids` at every (play, [times])"""
    P = []
    for play, ts in plays_times:
        for t in ts:
            for i in ids:
                P += body_pts(pos(play, i, t))
    return {'type': 'orbit', **fit_orbit(P + list(extra), yaw, pitch, fov, aspect, safe=safe, dmin=6.0, dmax=dmax, z=0.6)}


def remap_at(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def inv(rm, pt):
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if pb > pa and pa - 1e-6 <= pt <= pb + 1e-6:
            return a + (b - a) * (pt - pa) / (pb - pa)
    raise ValueError(('play time not in remap', pt, rm))


def speeds(rm, tag, lo=0.25, hi=1.0, allow_rewind=False):
    out = []
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        assert b > a, ('remap not increasing', tag, a, b)
        sp = (pb - pa) / (b - a)
        if sp < 0 and allow_rewind:
            out.append(round(sp, 2)); continue
        assert sp == 0 or lo - 1e-6 <= sp <= hi + 1e-6, ('playback speed', tag, a, b, round(sp, 3))
        out.append(round(sp, 2))
    return out


def line_words(W, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = W[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(W), (i, len(W))
    return res


# ------------------------------------------------------------------------------------------------ graphics vocabulary
def title(lines, gold, fr, to, y=175, size=100, **kw):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size, **kw}


def chip(text, fr, to, size=56, tone='gold', y=330, look='editorial'):
    o = {'type': 'chip', 'text': text, 'tone': tone, 'align': 'center', 'size': size, 'from': r3(fr), 'to': r3(to), 'y': y}
    if look:
        o['look'] = look
    return o


def pin(p, text, fr, to, tone='gold', size=30, dy=-32):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


def ring(p, fr, to, color=GOLD, lite=True, size=1.0):
    return {'type': 'ring', 'player': p, 'lite': lite, 'size': size, 'color': color, 'from': r3(fr), 'to': r3(to)}


def links(z, fr, to, color=CYAN, op=0.9, width=0.08, hull=False):
    c = CHAINS[z]
    o = {'type': 'zoneLinks', 'chains': c['chains'], 'links2': c['links2'], 'color': color, 'width': width, 'gap': 0.5,
         'opacity': op, 'nodes': False, 'from': r3(fr), 'to': r3(to)}
    if hull:
        o.update({'hull': True, 'hullOpacity': 0.07})
    return o


def lines_ov(z, fr, to, labels=True, size=1.35, stagger=0.25, band=1.25, yaw=0):
    """E2A LIVE ZONE LINES: gold bands around each defensive line + a big floor number (2 / 3) at the line, live with the
    players (telestration `formation` overlay)."""
    gs = []
    for ids, lab_ in CHAINS[z]['groups']:
        top = len(ids) == (2 if z == '2-3' else 3)
        gs.append({'ids': ids, 'label': lab_ if labels else ' ', 'labelOffset': [0.0, 1.45] if top else [0.0, -1.3]})
    return {'type': 'formation', 'groups': gs, 'stagger': stagger, 'yaw': yaw, 'color': GOLD, 'band': band, 'labelSize': size,
            'from': r3(fr), 'to': r3(to)}


def protect(fr, to, ids=None, color=CYAN, r=1.2, rim_r=1.45, op=None):
    o = {'type': 'protect', 'ids': ids or DEF, 'r': r, 'rim': True, 'rimR': rim_r, 'color': color, 'from': r3(fr), 'to': r3(to)}
    if op is not None:
        o['opacity'] = op
    return o


def area(at, r, fr, to, color=CYAN, rx=None, angle=None):
    o = {'type': 'openSpace', 'at': [r3(at[0]), r3(at[1])], 'r': r, 'color': color, 'from': r3(fr), 'to': r3(to)}
    if rx:
        o['rx'] = rx
    if angle is not None:
        o['angle'] = angle
    return o


def sep(a, b, fr, to, color=None, meters=True):
    o = {'type': 'separation', 'a': a, 'b': b, 'meters': meters, 'from': r3(fr), 'to': r3(to)}
    if color:
        o['color'] = color
    return o


def pdash(src, dst, t0, t1, fr, to, hold=0.3):
    return {'type': 'passDash', 'src': src, 'dst': dst, 't0': r3(t0), 't1': r3(t1), 'hold': hold, 'color': WHITE, 'from': r3(fr), 'to': r3(to)}


def yroute(p, t0, t1, fr, to, width=0.13):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': YEL, 'dashed': False, 'trail': True, 'width': width,
            'from': r3(fr), 'to': r3(to)}


def droute(p, t0, t1, fr, to, color=CYAN, decay=0.9):
    return {'type': 'route', 'player': p, 't0': r3(t0), 't1': r3(t1), 'color': color, 'dashed': True, 'trail': True, 'width': 0.09,
            'decay': decay, 'from': r3(fr), 'to': r3(to)}


def ftext(text, at, fr, to, size=0.6, color=WHITE, player=None, offset=None, plate=True):
    o = {'type': 'floorText', 'text': text, 'yaw': 0, 'size': size, 'color': color, 'plate': plate, 'from': r3(fr), 'to': r3(to)}
    if player:
        o['player'] = player; o['offset'] = offset or [0, 0]
    else:
        o['at'] = [r3(at[0]), r3(at[1])]
    return o


def prev(ids, at, t1, fr, to, color=GOLD):
    return {'type': 'prevMarks', 'ids': ids, 'at': r3(at), 't1': r3(t1), 'color': color, 'arrows': True, 'minMove': 0.6, 'from': r3(fr), 'to': r3(to)}


def glow(fr, to, color=GREEN):
    return {'type': 'glow', 'at': [0, 1.575], 'hoop': True, 'r': 0.7, 'color': color, 'from': r3(fr), 'to': r3(to)}


def trail(fr, to):
    return {'type': 'ballTrail', 'len': 0.3, 'from': r3(fr), 'to': r3(to)}


def cta(fr, to, y=SUB_Y - 10):
    return chip('FOLLOW FOR MORE EUROPEAN BASKETBALL', fr, to, 44, 'white', y)


def logo(fr, to, y=SUB_Y + 85, width=120):
    return {'type': 'logo', 'y': y, 'width': width, 'from': r3(fr), 'to': r3(to)}


class Edit:
    """shot list builder: shots anchored at absolute reel times, remaps checked for human playback speed"""

    def __init__(self):
        self.shots, self.speeds, self.req = [], {}, {}

    def add(self, sid, name, at, play, rm, camera, ov3=(), scr=(), lo=0.25, hi=1.0, rewind=False, req=None, **extra):
        self.speeds[sid] = speeds(rm, sid, lo, hi, rewind)
        s = {'id': sid, 'name': name, 'at': r3(at), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': camera,
             'ov3': list(ov3), 'screen': list(scr), 'sfx': []}
        s.update(extra)
        self.shots.append(s)
        if req:
            self.req[sid] = req
        return s


def episode(eid, ttl, voice, W, groups, shots, t_end, hide, keywords, plays=None, **kw):
    assert sum(groups) == len(W), (sum(groups), len(W))
    disp = [dict(w, text=w['text'].replace('two-three', '2-3').replace('three-two', '3-2')) for w in W]
    pls = {k: json.loads(json.dumps(PL[k])) for k in (plays or PL)}
    for p in pls.values():
        p['courtLook'] = {**p.get('courtLook', {}), 'paint': 'rgba(11,28,61,0.45)'}
    ep = {'id': eid, 'title': ttl, 'fps': 30, 'voice': voice, 'tail': r3(t_end - W[-1]['end']), 'autoSfx': False, 'pinV2': True,
          'env': 'cinema', 'athleteRenderer': 'v33', 'words': disp, 'subtitleGroups': groups, 'subtitleBlock': True,
          'subtitleCommas': True, 'subtitlePlate': True, 'subtitleY': SUB_Y, 'subtitleSize': 46, 'subtitleHide': hide,
          'keywords': keywords, 'gradeBottom': 0.14, 'shots': shots, 'plays': pls}
    ep.update(kw)
    return {'episode': ep}
