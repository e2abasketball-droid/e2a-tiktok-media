"""E2A Padel Studio V2 · PADEL 001, version 002: the two edits of the same play as data.

    python3 tools/padel/edit002.py social|edu [out_dir]

Writes <out>/<id>.film.json (shots, cameras, graphics, titles, subtitles -> template/src/padel) and <out>/<id>.audio.json
(where each sentence of the voice goes, and every sound the picture makes, at the video second in which it is seen).
Each format has its own cameras; nothing is cropped from the other one.
"""
import base64
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from body import mono_cubic  # noqa: E402

ROOT = os.path.join(HERE, '..', '..')
ANIM = os.path.join(ROOT, 'template', 'public', 'padel', 'padel002.anim.json')
WORDS = os.path.join(HERE, 'voice001.words.json')     # speech recognition of the recorded take (stt.py), spelled as in the script
A = json.load(open(ANIM))
X = A['extra']['padel']
HIT = {k: v[0] for k, v in X['hits'].items()}
PT = {k: v[1] for k, v in X['hits'].items()}
tS, tR, tV, tE = HIT['serve'], HIT['return'], HIT['volley'], HIT['error']
EV = X['events']
B_SERVE = next(e for e in EV if e['k'] == 'bounce' and e['t'] > tS)
GLASS = next(e for e in EV if e['k'] == 'wall')
B_VOLLEY = next(e for e in EV if e['k'] == 'bounce' and e['t'] > tV)
NET = next(e for e in EV if e['k'] == 'net')
MEET = 9.0      # the two rackets touch (qc002 measures it)


def floats(x):
    return np.frombuffer(base64.b64decode(x), np.float32).astype(float) if isinstance(x, str) else np.asarray(x, float)


def bounce(e, v0, v1, **k):
    return dict(k='bounce', at=e['t'], p=list(e['p']), t0=v0, t1=v1, **k)


def struck(name, v0, v1, **k):
    return dict(k='hit', at=HIT[name], p=list(PT[name]), t0=v0, t1=v1, **k)


def key(at, on, aperture=0.010, **k):
    return dict(at=at, on=on, aperture=aperture, **k)


def hips(pid, t):
    h = floats(A['players'][pid]['hips']).reshape(-1, 3)
    return h[int(round(t * A['fps']))]


# ------------------------------------------------------------------ the voice: one take, cut only between sentences
# block: (first raw second, last raw second); the raw take is never stretched
VOICE = {'hook': (0.05, 3.90), 'fijate': (4.24, 5.15), 'busca': (5.36, 7.78), 'cristal': (7.96, 13.38), 'ahora': (13.50, 15.24), 'espacio': (15.42, 19.94),
         'porque': (20.16, 21.08), 'razones': (21.29, 26.38), 'fuerte': (26.59, 28.28), 'punto': (28.42, 31.40)}
LINES = [('hook', 'Un punto de pádel puede'), ('hook', 'empezar a ganarse'), ('hook', 'mucho antes del golpe definitivo.'), ('fijate', 'Fíjate en el saque.'), ('busca', 'No busca potencia,'), ('busca', 'busca colocación.'),
         ('cristal', 'La pelota se dirige'), ('cristal', 'hacia el cristal lateral,'), ('cristal', 'obliga al rival a desplazarse'), ('cristal', 'y condiciona su devolución.'), ('ahora', 'Ahora aparece la oportunidad.'),
         ('espacio', 'El jugador identifica el espacio'), ('espacio', 'entre los dos rivales'), ('espacio', 'y juega una volea de revés al centro.'), ('porque', '¿Por qué funciona?'), ('razones', 'Porque puede reducir'), ('razones', 'los ángulos de respuesta,'),
         ('razones', 'generar dudas'), ('razones', 'y dificultar la decisión defensiva.'), ('fuerte', 'No se trata de golpear más fuerte.'), ('punto', 'Se trata de construir el punto,'), ('punto', 'golpe a golpe.')]


def subtitles(at):
    """phrases on the real words of the take, moved with their sentence"""
    W = json.load(open(WORDS))
    out, i = [], 0
    for blk, text in LINES:
        n = len(text.split())
        ws = W[i:i + n]
        assert ' '.join(w['text'] for w in ws) == text, (text, [w['text'] for w in ws])
        i += n
        d = at[blk] - VOICE[blk][0]
        out.append([blk, ws[0]['start'] + d, min(ws[-1]['end'], VOICE[blk][1]) + d, text])
    assert i == len(W), 'every word of the take has a subtitle'
    subs = []
    for k, (blk, a, b, text) in enumerate(out):
        nxt = out[k + 1][1] if k + 1 < len(out) else b + 1
        subs.append({'t0': round(a - 0.04, 3), 't1': round(min(nxt - 0.04, b + 0.35), 3), 'text': text})
    return subs


# ------------------------------------------------------------------ helpers
def cam(at, pos, tgt, fov, **k):
    return dict(at=at, pos=list(pos), tgt=list(tgt), fov=fov, **k)


def shot(sid, v0, v1, time, cams, **k):
    return dict(id=sid, **{'from': v0, 'to': v1}, time=[list(map(float, q)) for q in time], cam=cams, **k)


def curve(keys, v):
    """the renderer's play time curve (spec.ts: curve)"""
    K = np.asarray(keys, float)
    if len(K) == 1:
        return K[0, 1] + (v - K[0, 0])
    x, y = K[:, 0], K[:, 1]
    d = np.diff(y) / np.maximum(np.diff(x), 1e-6)
    n = len(x)
    m = np.array([d[0] if i == 0 else d[-1] if i == n - 1 else (0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])) for i in range(n)])
    v = np.clip(np.atleast_1d(v), x[0], x[-1])
    i = np.clip(np.searchsorted(x, v, side='right') - 1, 0, n - 2)
    h = x[i + 1] - x[i]
    u = (v - x[i]) / h
    return y[i] * (2 * u ** 3 - 3 * u ** 2 + 1) + m[i] * h * (u ** 3 - 2 * u ** 2 + u) + y[i + 1] * (3 * u ** 2 - 2 * u ** 3) + m[i + 1] * h * (u ** 3 - u ** 2)


def sounds(shots, near=None):
    """every contact and step that is seen, at its video second, with the speed at which it is shown"""
    ev = [(HIT['serve'], 'hit', 1.0, PT['serve']), (HIT['return'], 'hit', 0.9, PT['return']), (HIT['volley'], 'hit', 1.0, PT['volley']), (HIT['error'], 'hit', 0.8, PT['error']), (MEET, 'tap', 0.55, [0.0, 7.4, 1.4])]
    for e in EV:
        if e['k'] == 'bounce' and e.get('v', 3) > 0.6:
            ev.append((e['t'], 'bounce', min(1.0, 0.25 + e.get('v', 3) / 8), e['p']))
        elif e['k'] == 'wall':
            ev.append((e['t'], 'glass', 1.0, e['p']))
        elif e['k'] == 'net':
            ev.append((e['t'], 'net', 0.8, e['p']))
    for pid, p in A['players'].items():
        f = floats(p['feet']).reshape(-1, 2, 4)
        for j in range(2):
            up = f[:, j, 3] < 0.25
            for i in np.where(up[:-1] & ~up[1:])[0]:
                ev.append(((i + 1) / A['fps'], 'step', 0.5, [*f[i + 1, j, :2], 0.0]))
    out = []
    for s in shots:
        v = np.arange(s['from'], s['to'], 1 / 240)
        t = curve(s['time'], v)
        rate = np.gradient(t, 1 / 240)
        for te, kind, g, p in ev:
            k = np.where((t[:-1] < te) & (t[1:] >= te))[0]
            if len(k):
                i = k[0]
                c = s['cam'][0]
                dist = float(np.linalg.norm(np.asarray(p) - np.asarray(c['pos']))) if 'rel' not in c else 4.0
                out.append({'t': round(float(v[i]), 4), 'kind': kind, 'gain': round(g, 2), 'rate': round(float(rate[i]), 3), 'dist': round(dist, 1), 'shot': s['id'], 'play': round(te, 3)})
    return sorted(out, key=lambda e: e['t'])


def trail(a, b, v0, v1, **k):
    return dict(k='trail', **{'from': a, 'to': b}, t0=v0, t1=v1, **k)


# ------------------------------------------------------------------ graphics both formats share
ZONE = dict(k='zone', c=[-3.55, 15.15], size=[2.5, 2.9], color='orange')
# the widest ball that still crosses the net inside the posts: from the side it can leave much more across than from the middle (geometry of the court, no measured data)
SIDE, MID = (-4.15, 17.4), (0.0, 17.4)
A_SIDE = -float(np.degrees(np.arctan2(SIDE[1] - 10.0, 4.75 - SIDE[0])))
A_MID = -float(np.degrees(np.arctan2(MID[1] - 10.0, 4.75 - MID[0])))


def angles(v0, v1, v2, v3):
    """v0 from the side, v1 it steps back, v2 from the middle, v3 end"""
    return [dict(k='angle', at=list(SIDE), a0=-90, a1=A_SIDE, r=8.6, t0=v0, t1=v3, dim=v1, color='white', alpha=0.95, grow=[v0, v0 + 0.8]), dict(k='text', p=[-3.05, 14.5], text='LATERAL', h=0.42, t0=v0 + 0.1, t1=v3, dim=v1),
            dict(k='angle', at=list(MID), a0=-90, a1=A_MID, r=8.6, t0=v2, t1=v3, color='orange', grow=[v2, v2 + 0.7]), dict(k='text', p=[1.02, 14.5], text='CENTRO', h=0.42, t0=v2 + 0.1, t1=v3)]


def recap(v, a, b, c, end, px):
    """the point once more, one action at a time: the line of the last one steps back when the next begins"""
    return [trail(tS, tR, v, end, px=px, dim=b), struck('serve', a, end), bounce(B_SERVE, v, end, dim=b), bounce(GLASS, v, end, wall=True, dim=b),
            trail(tR, tV, v, end, px=px, color='petrol', dim=c), struck('return', b, end), dict(k='move', on='R1', **{'from': 3.42, 'to': 4.60}, t0=v, t1=b + 0.7, fadeOut=0.5),
            dict(k='gap', a='R1', b='R2', y=[14.4, 18.9], t0=b + 0.55, t1=c + 0.9, color='orange', alpha=0.8, fadeOut=0.5), trail(tV, B_VOLLEY['t'], v, end, px=px + 2), struck('volley', c, end), bounce(B_VOLLEY, v, end)]


# ------------------------------------------------------------------ 9:16
def social():
    at = {'hook': 0.25, 'fijate': 4.55, 'busca': 6.05, 'cristal': 8.72, 'ahora': 14.45, 'espacio': 16.40, 'porque': 24.30, 'razones': 25.50, 'fuerte': 31.15, 'punto': 33.00}
    C = dict(hook=0.0, rewind=1.50, title=2.90, serve=4.45, contact=6.00, placement=7.20, receiver=11.00, read=14.30, space=16.35, volley=19.05, answer=21.85, why=24.10, doubt=27.65, error=28.95, build=30.95, partners=36.35, end=40.20, stop=44.60)
    N = list(C)
    v_, e_ = (lambda n: C[n]), (lambda n: C[N[N.index(n) + 1]])
    S = []

    def add(n, time, cams, **k):
        S.append(shot(n, v_(n), e_(n), [(v_(n) + a if a >= 0 else e_(n), t) for a, t in time], [cam(v_(n) + a if a >= 0 else e_(n), *q, **(r[0] if r else {})) for a, *q, r in [(c[0], *c[1:4], c[4:]) for c in cams]], **k))
    # 1 the decisive stroke, seen from the net: the ball runs past the lens into the racket
    add('hook', [(0, 5.696), (0.78, tV - 0.002), (-1, tV + 0.030)], [(0, (0.58, 8.62, 1.06), (1.72, 7.30, 1.34), 53), (-1, (0.68, 8.48, 1.06), (1.69, 7.31, 1.34), 51)], focus=[key(0, [1.66, 7.34, 1.05], 0.008)], ballPx=0, blur=True,
        gfx=[struck('volley', 0, C['rewind'])])
    # 2 and back to where it began: time runs backwards, the ball takes its own line home
    v = v_('rewind')
    add('rewind', [(0, 5.80), (0.18, 5.70), (-1, 2.62)], [(0, (1.9, -4.6, 5.6), (-0.2, 12.2, 0.2), 52), (0.75, (2.6, -3.6, 3.8), (0.0, 9.8, 0.5), 54), (-1, (3.6, -0.9, 1.75), (1.6, 4.4, 1.0), 54)], hide=['near', 'plates'], ballPx=20, blur=True,
        gfx=[trail(tS, tR, v, e_('rewind'), px=9), trail(tR, tV, v, e_('rewind'), px=9, color='petrol')])
    # 3 title over the server
    add('title', [(0, 1.45), (-1, 2.50)], [(0, (0.30, 4.95, 0.62), (1.86, 2.02, 1.62), 51), (-1, (0.62, 4.72, 0.66), (1.90, 2.02, 1.62), 50)], focus=[key(v_('title'), 'S1', 0.012)], ballPx=0, hide=['plates'])
    # 4 the serve in profile: bounce, stroke under the waist, both feet behind the line
    add('serve', [(0, 2.60), (0.62, 3.00), (1.30, 3.300), (-1, 3.345)], [(0, (4.72, 2.75, 0.92), (2.05, 2.30, 0.86), 53), (-1, (4.60, 3.05, 0.90), (2.10, 2.34, 0.82), 50)], ballPx=0, focus=[key(v_('serve'), 'S1', 0.007)], hide=['plates'])
    # 5 contact
    add('contact', [(0, 3.268), (0.62, tS), (-1, tS + 0.030)], [(0, (3.18, 3.35, 0.70), (2.36, 2.36, 0.68), 40), (-1, (2.98, 3.50, 0.72), (2.38, 2.38, 0.68), 37)], focus=[key(v_('contact'), list(PT['serve']), 0.009)], ballPx=0, blur=True, hide=['plates'], gfx=[struck('serve', v_('contact'), e_('contact'))])
    # 6 with the ball to the side glass
    v = v_('placement')
    add('placement', [(0, tS + 0.01), (0.7, tS + 0.24), (2.75, B_SERVE['t']), (3.45, GLASS['t']), (-1, GLASS['t'] + 0.05)],
        [(0, (3.75, -0.9, 2.30), (1.15, 7.6, 0.75), 54), (1.3, (2.95, 3.2, 3.6), (-1.6, 12.6, 0.3), 52), (2.9, (-0.6, 8.9, 3.9), (-3.85, 16.2, 0.1), 50), (-1, (-1.1, 9.8, 3.4), (-4.05, 16.6, 0.25), 48)], hide=['near', 'plates'], ballPx=18,
        gfx=[dict(ZONE, t0=v + 0.35, t1=e_('placement'), grow=[v + 0.35, v + 1.0]), trail(tS, tR, v, e_('placement'), px=8), bounce(B_SERVE, v, e_('placement')), bounce(GLASS, v, e_('placement'), wall=True, r=0.15)])
    # 7 the rival has to move; right hand, right side
    v = v_('receiver')
    add('receiver', [(0, 3.62), (1.55, 4.42), (2.45, tR - 0.002), (2.75, tR + 0.03), (-1, tR + 0.22)], [(0, (-4.30, 14.5, 1.45), (-3.20, 18.4, 1.02), 50), (1.9, (-4.48, 14.8, 1.36), (-3.82, 18.8, 0.98), 48), (-1, (-4.52, 15.0, 1.32), (-3.98, 18.8, 0.98), 46)], ballPx=12, hide=['plates'],
        gfx=[trail(3.55, tR, v, e_('receiver'), px=6, tail=0.55), trail(tR, tV, v, e_('receiver'), px=6, color='petrol'), dict(k='move', on='R1', **{'from': 3.40, 'to': 4.60}, t0=v + 0.2, t1=e_('receiver')), struck('return', v, e_('receiver'))])
    # 8 he reads
    add('read', [(0, tR + 0.10), (-1, 5.34)], [(0, (-0.72, 2.35, 1.42), (0.02, 0.0, 1.36), 40, dict(rel='S1')), (-1, (-0.55, 1.90, 1.46), (0.02, 0.0, 1.40), 36, dict(rel='S1'))], focus=[key(v_('read'), 'S1', 0.012)], ballPx=0, hide=['plates'], calm=0.5)
    # 9 what he sees
    v = v_('space')
    add('space', [(0, 5.02), (-1, 5.40)], [(0, (1.75, 2.3, 2.55), (-0.45, 16.2, 0.2), 50), (-1, (0.85, 2.0, 4.70), (-0.45, 15.6, 0.0), 47)], hide=['near', 'plates'], ballPx=16,
        gfx=[dict(k='ring', on='R1', t0=v + 0.15, t1=e_('space'), color='petrol'), dict(k='ring', on='R2', t0=v + 0.30, t1=e_('space'), color='petrol'), dict(k='gap', a='R1', b='R2', y=[13.6, 19.0], t0=v + 0.55, t1=e_('space'), color='orange', grow=[v + 0.55, v + 1.35])])
    # 10 the volley: technique
    v = v_('volley')
    add('volley', [(0, 5.29), (0.72, 5.60), (1.62, tV - 0.002), (1.95, tV + 0.03), (-1, tV + 0.28)], [(0, (-0.60, 9.00, 1.10), (1.92, 6.90, 1.16), 49), (-1, (-0.40, 9.15, 1.06), (1.88, 7.10, 1.16), 47)], ballPx=0, hide=['plates'], focus=[key(v, 'S1', 0.006)],
        gfx=[struck('volley', v, e_('volley')), trail(tV, tV + 0.6, v, e_('volley'), px=8)])
    # 11 real time
    v = v_('answer')
    add('answer', [(0, tV - 0.06), (-1, tV - 0.06 + e_('answer') - v)], [(0, (0.62, 4.9, 1.75), (0.05, 15.4, 0.62), 49), (-1, (0.10, 7.1, 1.55), (-0.25, 15.4, 0.62), 47)], hide=['near', 'plates'], ballPx=15, gfx=[trail(tV, tE, v, v + 1.5, px=7, tail=0.40, fadeOut=0.4), bounce(B_VOLLEY, v, e_('answer')), ])
    # 12 why: the angles
    v = v_('why')
    add('why', [(0, tV + 0.10), (-1, tV + 0.30)], [(0, (0.0, 3.4, 15.8), (0.0, 13.9, 0.0), 46), (-1, (0.0, 4.6, 15.4), (0.0, 14.1, 0.0), 45)], ballPx=0, hide=['near', 'plates', 'roof'], gfx=angles(v + 0.35, v + 1.75, v + 1.95, e_('why')))
    # 13 doubt
    v = v_('doubt')
    add('doubt', [(0, tV + 0.17), (0.95, tV + 0.46), (-1, tV + 0.58)], [(0, (-0.20, 8.7, 2.55), (-0.12, 17.4, 0.62), 56), (-1, (-0.25, 9.3, 2.45), (-0.20, 17.4, 0.62), 53)], ballPx=12, hide=['plates'],
        gfx=[dict(k='ring', on='R1', t0=v, t1=e_('doubt'), color='petrol', pulse=True), dict(k='ring', on='R2', t0=v, t1=e_('doubt'), color='petrol', pulse=True), dict(k='doubt', a='R1', b='R2', to=[-0.45, 17.1], t0=v + 0.1, t1=e_('doubt')), trail(tV, tE, v, e_('doubt'), px=6, tail=0.35)])
    # 14 the forced stroke from over the net, then the camera backs away and the net it dies in comes into the picture (the tape never hides the stroke)
    v = v_('error')
    add('error', [(0, tE - 0.16), (0.55, tE - 0.004), (0.80, tE + 0.035), (-1, NET['t'] + 0.34)], [(0, (0.95, 11.0, 1.62), (-0.30, 17.2, 0.72), 46), (0.85, (1.00, 10.6, 1.66), (-0.22, 17.0, 0.70), 46), (1.38, (1.20, 9.2, 1.62), (0.10, 14.8, 0.98), 48), (1.64, (1.36, 7.75, 1.72), (0.36, 12.2, 0.32), 52), (-1, (1.42, 7.35, 1.70), (0.42, 11.8, 0.34), 52)], ballPx=0, hide=['near', 'plates'], gfx=[trail(tV, tE, v, v + 0.9, px=5, tail=0.30), struck('error', v, e_('error')), trail(tE, NET['t'], v, e_('error'), px=5, tail=0.30, color='petrol')])
    # 15 stroke after stroke
    v = v_('build')
    a, b, c = v + 0.85, v + 2.50, v + 3.75
    add('build', [(0, tS - 0.42), (0.85, tS), (2.50, tR), (3.75, tV), (4.95, B_VOLLEY['t']), (-1, B_VOLLEY['t'] + 0.13)], [(0, (5.2, -6.4, 11.6), (-0.35, 7.6, 0), 55), (-1, (3.4, -7.4, 12.2), (-0.35, 7.8, 0), 55)], hide=['near', 'right', 'plates'], ballPx=22, gfx=recap(v, a, b, c, e_('build'), 8))
    # 16 partners
    v = v_('partners')
    add('partners', [(0, MEET - 0.62), (0.92, MEET), (1.5, MEET + 0.20), (-1, MEET + 0.85)], [(0, (0.55, 11.4, 1.72), (0.05, 7.2, 1.50), 58), (-1, (0.25, 11.0, 1.66), (0.03, 7.1, 1.50), 54)], focus=[key(v, [0, 7.2, 1.3], 0.012), key(e_('partners'), [0, 6.4, 1.3], 0.012)], hide=['plates'], ballPx=0)
    titles = [dict(kind='hook', t0=0.06, t1=C['rewind'] + 0.16, text='EL PUNTO NO\nEMPIEZA AQUÍ', size=132),
              dict(kind='title', t0=C['title'] - 0.10, t1=C['serve'] + 0.0, text='CONSTRUYE\nEL PUNTO', sub='Saque, colocación y lectura táctica.', size=150),
              dict(kind='key', t0=7.32, t1=10.2, text='COLOCACIÓN > POTENCIA', size=82),
              dict(kind='key', t0=C['space'] + 0.75, t1=C['volley'] - 0.05, text='ESPACIO GENERADO', size=96),
              dict(kind='key', t0=C['volley'] + 1.62, t1=C['answer'] + 1.0, text='JUEGA AL CENTRO', size=100),
              dict(kind='list', t0=26.35, t1=C['build'] - 0.52, text='REDUCE ÁNGULOS', index=1, size=62),
              dict(kind='list', t0=C['doubt'] + 0.05, t1=C['build'] - 0.52, text='GENERA DUDAS', index=2, size=62),
              dict(kind='list', t0=C['error'] + 0.05, t1=C['build'] - 0.52, text='PROVOCA UNA RESPUESTA DIFÍCIL', index=3, size=62),
              dict(kind='step', t0=a, t1=C['partners'] - 0.05, dim=b, text='SAQUE', index=1, p=[2.41, 2.37, 0.65], size=44, x=18),
              dict(kind='step', t0=b, t1=C['partners'] - 0.05, dim=c, text='RESTO', index=2, p=list(PT['return']), size=44, x=14),
              dict(kind='step', t0=c, t1=C['partners'] - 0.05, text='VOLEA', index=3, p=list(PT['volley']), size=44, x=18),
              dict(kind='close', t0=C['partners'] + 0.35, t1=C['end'] + 0.0, text='NO GOLPEES MÁS FUERTE.\nJUEGA MÁS INTELIGENTE.', size=80)]
    fx = [('whoosh_deep_a', C['rewind'] + 0.55, -15, 'peak'), ('reveal_bloom', C['title'] - 0.05, -18), ('click_tag_on', 7.32, -22), ('whoosh_quick_air', C['receiver'], -20, 'peak'), ('reveal_bloom', C['space'] + 0.6, -16), *[('click_precise_a', t, -21) for t in (26.35, C['doubt'] + 0.05, C['error'] + 0.05)],
          *[('click_soft_b', t, -23) for t in (a, b, c)], ('whoosh_quick_b', C['end'] - 0.15, -17, 'peak')]
    music = [(0, 0), (3.30, 3.81), (23.02, 29.96)]
    return dict(id='padel002-social', w=1080, h=1920, at=at, shots=S, titles=titles, dur=C['stop'], fx=fx, music=music, end=dict(card=C['end'], logo=C['end'] + 0.25, credit=C['end'] + 1.15), safe=dict(top=230, bottom=400, side=64))


# ------------------------------------------------------------------ 16:9
def edu():
    """the lesson: the whole point first, then its five steps, each important contact once more from close"""
    at = {'hook': 0.55, 'fijate': 7.35, 'busca': 9.55, 'cristal': 12.35, 'ahora': 18.65, 'espacio': 20.95, 'porque': 28.95, 'razones': 30.20, 'fuerte': 36.20, 'punto': 38.30}
    C = dict(open=0.0, rally=2.45, serve=7.00, contact=9.35, placement=10.75, receiver=14.65, reply=16.75, read=18.50, space=20.75, volley=23.35, volleycu=25.80, answer=26.95, why=28.75, doubt=32.35, error=33.75, build=35.95, partners=42.10, end=46.00, stop=50.40)
    N = list(C)
    v_, e_ = (lambda n: C[n]), (lambda n: C[N[N.index(n) + 1]])
    S = []

    def add(n, time, cams, **k):
        S.append(shot(n, v_(n), e_(n), [(v_(n) + a if a >= 0 else e_(n), t) for a, t in time], [cam(v_(n) + a if a >= 0 else e_(n), *q, **(r[0] if r else {})) for a, *q, r in [(c[0], *c[1:4], c[4:]) for c in cams]], **k))
    # 0 the server, title
    add('open', [(0, 0.50), (-1, 2.95)], [(0, (0.75, 6.4, 0.62), (2.75, 2.0, 1.16), 35), (-1, (0.40, 5.7, 0.72), (2.70, 2.0, 1.12), 35)], focus=[key(0, 'S1', 0.012)], ballPx=0, hide=['plates'])
    # the point in real time
    v = v_('rally')
    add('rally', [(0, 2.95), (-1, 2.95 + e_('rally') - v)], [(0, (1.6, -5.6, 5.2), (0.0, 9.6, 0.0), 40), (-1, (0.3, -6.4, 5.9), (0.0, 9.9, 0.0), 38)], hide=['near', 'plates'], ballPx=14, gfx=[trail(tS, tE + 0.66, v, e_('rally') - 0.3, px=6, tail=0.42, alpha=0.95, fadeOut=0.3)])
    # 1 the serve
    add('serve', [(0, 2.56), (0.85, 3.02), (1.75, 3.290), (-1, 3.42)], [(0, (4.80, 3.45, 1.02), (1.75, 2.35, 0.92), 42), (-1, (4.65, 3.75, 0.98), (1.80, 2.45, 0.90), 41)], ballPx=0, focus=[key(v_('serve'), 'S1', 0.007)], hide=['plates'])
    add('contact', [(0, 3.262), (0.80, tS), (-1, tS + 0.034)], [(0, (3.28, 3.45, 0.74), (2.28, 2.36, 0.70), 32), (-1, (3.05, 3.60, 0.76), (2.32, 2.38, 0.70), 30)], focus=[key(v_('contact'), list(PT['serve']), 0.010)], ballPx=0, blur=True, hide=['plates'], gfx=[struck('serve', v_('contact'), e_('contact'))])
    v = v_('placement')
    add('placement', [(0, tS + 0.01), (0.8, tS + 0.24), (2.80, B_SERVE['t']), (3.55, GLASS['t']), (-1, GLASS['t'] + 0.05)],
        [(0, (4.3, -2.8, 3.0), (0.7, 8.6, 0.5), 38), (1.4, (3.5, 1.6, 3.9), (-1.2, 12.0, 0.2), 38), (2.9, (-0.4, 7.4, 3.9), (-3.1, 15.8, 0.1), 38), (-1, (-0.9, 8.3, 3.5), (-3.3, 16.2, 0.2), 37)], hide=['near', 'plates'], ballPx=15,
        gfx=[dict(ZONE, t0=v + 0.35, t1=e_('placement'), grow=[v + 0.35, v + 1.0]), trail(tS, tR, v, e_('placement'), px=7), bounce(B_SERVE, v, e_('placement')), bounce(GLASS, v, e_('placement'), wall=True, r=0.15)])
    # 2 displacement and return
    v = v_('receiver')
    add('receiver', [(0, 3.55), (-1, tR + 0.10)], [(0, (-3.7, 13.2, 1.85), (-2.70, 18.2, 0.92), 38), (-1, (-4.1, 13.7, 1.70), (-3.30, 18.6, 0.92), 36)], ballPx=12, hide=['plates'],
        gfx=[trail(3.5, tR, v, e_('receiver'), px=6, tail=0.55), trail(tR, tV, v, e_('receiver'), px=6, color='petrol'), dict(k='move', on='R1', **{'from': 3.40, 'to': 4.60}, t0=v + 0.1, t1=e_('receiver'))])
    v = v_('reply')
    add('reply', [(0, 4.52), (0.95, tR - 0.002), (1.25, tR + 0.025), (-1, tR + 0.12)], [(0, (-4.52, 15.6, 1.30), (-3.98, 18.8, 1.02), 38), (-1, (-4.60, 15.9, 1.24), (-4.02, 18.8, 1.02), 36)], ballPx=0, hide=['plates'], focus=[key(v, list(PT['return']), 0.008)], blur=True, gfx=[struck('return', v, e_('reply'))])
    # 3 the space
    add('read', [(0, tR + 0.10), (-1, 5.36)], [(0, (-1.15, 2.75, 1.38), (0.30, 0.0, 1.30), 30, dict(rel='S1')), (-1, (-0.95, 2.30, 1.42), (0.28, 0.0, 1.34), 28, dict(rel='S1'))], focus=[key(v_('read'), 'S1', 0.012)], ballPx=0, hide=['plates'], calm=0.5)
    v = v_('space')
    add('space', [(0, 5.02), (-1, 5.40)], [(0, (1.55, 1.6, 2.7), (-0.6, 15.8, 0.3), 36), (-1, (0.6, 0.8, 5.0), (-0.5, 15.4, 0.0), 34)], hide=['near', 'plates'], ballPx=14,
        gfx=[dict(k='ring', on='R1', t0=v + 0.15, t1=e_('space'), color='petrol'), dict(k='ring', on='R2', t0=v + 0.30, t1=e_('space'), color='petrol'), dict(k='gap', a='R1', b='R2', y=[13.6, 19.0], t0=v + 0.55, t1=e_('space'), color='orange', grow=[v + 0.55, v + 1.35])])
    # 4 the volley, its contact, and what it does
    v = v_('volley')
    add('volley', [(0, 5.26), (0.72, 5.58), (1.55, tV - 0.002), (1.80, tV + 0.03), (-1, tV + 0.26)], [(0, (-1.45, 9.15, 1.15), (1.35, 6.95, 0.98), 36), (-1, (-1.20, 9.30, 1.10), (1.35, 7.10, 0.96), 35)], ballPx=0, hide=['plates'], focus=[key(v, 'S1', 0.006)],
        gfx=[struck('volley', v, e_('volley')), trail(tV, tV + 0.6, v, e_('volley'), px=7)])
    v = v_('volleycu')
    add('volleycu', [(0, 5.690), (0.62, tV), (-1, tV + 0.030)], [(0, (0.50, 8.55, 1.08), (2.02, 7.42, 1.20), 38), (-1, (0.62, 8.42, 1.08), (1.98, 7.44, 1.18), 35)], focus=[key(v, [1.66, 7.34, 1.05], 0.008)], ballPx=0, blur=True, hide=['plates'], gfx=[struck('volley', v, e_('volleycu'))])
    v = v_('answer')
    add('answer', [(0, tV - 0.04), (-1, tV - 0.04 + e_('answer') - v)], [(0, (0.75, 2.5, 2.2), (-0.1, 14.4, 0.6), 38), (-1, (0.55, 3.2, 2.1), (-0.1, 14.4, 0.6), 36)], hide=['near', 'plates'], ballPx=13, gfx=[trail(tV, tE, v, v + 1.4, px=6, tail=0.40, fadeOut=0.4), bounce(B_VOLLEY, v, e_('answer'))])
    # 5 why
    v = v_('why')
    add('why', [(0, tV + 0.10), (-1, tV + 0.30)], [(0, (-2.3, 4.6, 14.6), (-2.3, 13.5, 0.0), 38), (-1, (-2.3, 5.6, 14.2), (-2.3, 13.7, 0.0), 37)], ballPx=0, hide=['near', 'plates', 'roof'], gfx=angles(v + 0.45, v + 1.95, v + 2.15, e_('why')))
    v = v_('doubt')
    add('doubt', [(0, tV + 0.17), (1.0, tV + 0.46), (-1, tV + 0.58)], [(0, (-0.55, 10.6, 1.75), (-0.62, 17.4, 0.86), 36), (-1, (-0.62, 11.1, 1.65), (-0.70, 17.5, 0.86), 35)], ballPx=11, hide=['plates'],
        gfx=[dict(k='ring', on='R1', t0=v, t1=e_('doubt'), color='petrol', pulse=True), dict(k='ring', on='R2', t0=v, t1=e_('doubt'), color='petrol', pulse=True), dict(k='doubt', a='R1', b='R2', to=[-0.45, 17.1], t0=v + 0.1, t1=e_('doubt')), trail(tV, tE, v, e_('doubt'), px=6, tail=0.35)])
    v = v_('error')
    add('error', [(0, tE - 0.16), (0.55, tE - 0.004), (0.80, tE + 0.035), (-1, NET['t'] + 0.46)], [(0, (0.75, 11.2, 1.55), (-1.15, 17.2, 0.86), 34), (0.85, (0.80, 10.8, 1.58), (-1.05, 17.0, 0.84), 34), (1.68, (1.40, 7.6, 1.85), (0.05, 12.0, 0.45), 38), (-1, (1.45, 7.2, 1.82), (0.15, 11.6, 0.43), 38)], ballPx=0, hide=['near', 'plates'], gfx=[trail(tV, tE, v, v + 0.9, px=5, tail=0.30), struck('error', v, e_('error')), trail(tE, NET['t'], v, e_('error'), px=5, tail=0.30, color='petrol')])
    # the point stroke after stroke
    v = v_('build')
    a, b, c = v + 1.05, v + 2.95, v + 4.35
    add('build', [(0, tS - 0.45), (1.05, tS), (2.95, tR), (4.35, tV), (5.60, B_VOLLEY['t']), (-1, B_VOLLEY['t'] + 0.14)], [(0, (7.4, -4.2, 8.2), (0.0, 8.4, 0), 38), (-1, (5.4, -6.0, 8.9), (0.0, 8.7, 0), 38)], hide=['near', 'right', 'plates'], ballPx=16, gfx=recap(v, a, b, c, e_('build'), 7))
    v = v_('partners')
    add('partners', [(0, MEET - 0.62), (0.92, MEET), (1.5, MEET + 0.20), (-1, MEET + 0.85)], [(0, (0.35, 11.3, 1.58), (0.62, 7.2, 1.18), 35), (-1, (0.05, 10.8, 1.52), (0.60, 7.1, 1.16), 34)], focus=[key(v, [0, 7.2, 1.3], 0.012), key(e_('partners'), [0, 6.4, 1.3], 0.012)], hide=['plates'], ballPx=0)
    L = dict(kind='list', t1=C['build'] - 0.05, size=46)
    titles = [dict(kind='title', t0=0.25, t1=C['rally'] + 0.0, text='CONSTRUYE\nEL PUNTO', sub='Saque, colocación\ny lectura táctica.', size=132),
              dict(kind='key', t0=10.85, t1=14.2, text='COLOCACIÓN\n> POTENCIA', size=80),
              dict(kind='key', t0=C['space'] + 0.75, t1=C['volley'] - 0.05, text='ESPACIO\nGENERADO', size=88),
              dict(kind='key', t0=C['volley'] + 1.55, t1=C['answer'] + 0.0, text='JUEGA\nAL CENTRO', size=88),
              dict(L, t0=31.05, text='REDUCE ÁNGULOS', index=1), dict(L, t0=C['doubt'] + 0.05, text='GENERA DUDAS', index=2), dict(L, t0=C['error'] + 0.05, text='PROVOCA UNA\nRESPUESTA DIFÍCIL', index=3),
              dict(kind='step', t0=a, t1=C['partners'] - 0.05, dim=b, text='SAQUE', index=1, p=[2.41, 2.37, 0.65], size=38, x=18),
              dict(kind='step', t0=b, t1=C['partners'] - 0.05, dim=c, text='RESTO', index=2, p=list(PT['return']), size=38, x=14),
              dict(kind='step', t0=c, t1=C['partners'] - 0.05, text='VOLEA', index=3, p=list(PT['volley']), size=38, x=18),
              dict(kind='close', t0=C['partners'] + 0.35, t1=C['end'], text='NO GOLPEES\nMÁS FUERTE.\nJUEGA MÁS\nINTELIGENTE.', size=92)]
    chapters = [dict(t0=C['serve'], text='SAQUE AL CRISTAL LATERAL'), dict(t0=C['receiver'], text='DESPLAZAMIENTO Y RESTO'), dict(t0=C['read'], text='ESPACIO ENTRE LOS RIVALES'), dict(t0=C['volley'], text='VOLEA DE REVÉS AL CENTRO'), dict(t0=C['why'], text='VENTAJA TÁCTICA'), dict(t0=C['build'], text='')]
    fx = [('whoosh_quick_air', C['rally'], -18, 'peak'), ('whoosh_quick_air', C['serve'], -18, 'peak'), ('click_tag_on', 10.85, -22), ('reveal_bloom', C['space'] + 0.6, -16), ('whoosh_deep_a', C['why'], -18, 'peak'), *[('click_precise_a', t, -21) for t in (31.05, C['doubt'] + 0.05, C['error'] + 0.05)],
          *[('click_soft_b', t, -23) for t in (a, b, c)], ('whoosh_quick_b', C['end'] - 0.15, -17, 'peak')]
    music = [(0, 0), (2.9, 2.9 + 47.14 - C['end'])]
    return dict(id='padel002-educational', w=1920, h=1080, at=at, shots=S, titles=titles, chapters=chapters, dur=C['stop'], fx=fx, music=music, end=dict(card=C['end'], logo=C['end'] + 0.25, credit=C['end'] + 1.15), safe=dict(top=64, bottom=84, side=84), subSize=46)


def write(E, out):
    os.makedirs(out, exist_ok=True)
    film = dict(id=E['id'], anim='padel/padel002.anim.json', fps=30, width=E['w'], height=E['h'], duration=round(E['dur'], 3), tier='PRODUCTION', v2=True, shots=E['shots'], titles=E['titles'], subs=subtitles(E['at']), end=E['end'], safe=E['safe'], **({q: E[q] for q in ('subSize', 'chapters') if q in E}))
    for s in film['shots']:
        s.setdefault('hide', [])
        s.setdefault('blur', True)          # the open shutter of a real camera: only the ULTRA tier has it
    json.dump(dict(film, id=E['id'] + '-preview', width=E['w'] // 2, height=E['h'] // 2, tier='DEVELOPMENT', titles=[dict(t, y=t['y'] / 2) if 'y' in t else t for t in film['titles']], safe={k: v // 2 for k, v in E['safe'].items()}), open(os.path.join(out, E['id'] + '-preview.film.json'), 'w'))
    a, b = os.path.join(out, E['id'] + '.film.json'), os.path.join(out, E['id'] + '.audio.json')
    json.dump(film, open(a, 'w'), ensure_ascii=False)
    voice = [dict(block=k, raw=list(VOICE[k]), at=v) for k, v in sorted(E['at'].items(), key=lambda q: q[1])]
    for p, q in zip(voice, voice[1:]):
        assert p['at'] + p['raw'][1] - p['raw'][0] <= q['at'] + 0.02, ('sentences overlap', p, q)
    json.dump(dict(id=E['id'], duration=film['duration'], voice=voice, sounds=sounds(film['shots']), dead=round(NET['t'], 3), fx=E['fx'], music=E['music'], cuts=[s['from'] for s in film['shots']] + [E['end']['card']], titles=[dict(t=t['t0'], kind=t['kind'], text=t['text']) for t in film['titles']], end=E['end']), open(b, 'w'), ensure_ascii=False, indent=1)
    return a, b, film


if __name__ == '__main__':
    which = sys.argv[1] if len(sys.argv) > 1 else 'social'
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'out')
    a, b, film = write({'social': social, 'edu': edu}[which](), out)
    print(a, b)
    for s in film['shots']:
        print(f"{s['id']:10s} {s['from']:6.2f}-{s['to']:6.2f}  play {s['time'][0][1]:.2f}-{s['time'][-1][1]:.2f}")
