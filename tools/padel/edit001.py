"""E2A Padel Studio · PADEL 001: the two edits of the same play as data.

    python3 tools/padel/edit001.py social|edu [out_dir]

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
ANIM = os.path.join(ROOT, 'template', 'public', 'padel', 'padel001.anim.json')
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
MEET = X['meet']


def floats(x):
    return np.frombuffer(base64.b64decode(x), np.float32).astype(float) if isinstance(x, str) else np.asarray(x, float)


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
    ev = [(HIT['serve'], 'hit', 1.0, PT['serve']), (HIT['return'], 'hit', 0.9, PT['return']), (HIT['volley'], 'hit', 1.0, PT['volley']), (HIT['error'], 'hit', 0.8, PT['error']), (MEET, 'tap', 0.55, X['tap'])]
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


def bounce(e, v0, v1, **k):
    return dict(k='bounce', at=e['t'], p=[e['p'][0], e['p'][1], e['p'][2]], t0=v0, t1=v1, **k)


# ------------------------------------------------------------------ 9:16
def social():
    at = {'hook': 0.25, 'fijate': 4.55, 'busca': 6.05, 'cristal': 8.72, 'ahora': 14.45, 'espacio': 16.40, 'porque': 24.30, 'razones': 25.50, 'fuerte': 31.15, 'punto': 33.00}
    C = [0.0, 1.95, 4.45, 6.10, 10.90, 14.15, 19.05, 21.50, 24.05, 30.95, 36.35, 40.20, 44.60]
    S = []
    # 1 hook: the decisive stroke, slowed down until the ball is on the strings-free face
    S.append(shot('hook', C[0], C[1], [(0, 5.50), (0.8, 5.665), (1.45, tV), (1.95, tV + 0.055)],
                  [cam(0, (1.25, 9.75, 1.12), (1.86, 7.2, 1.16), 40), cam(1.95, (1.42, 9.25, 1.08), (1.74, 7.3, 1.10), 36)],
                  focus=[dict(at=0, on=[1.75, 7.3, 1.1], aperture=0.010)], ballPx=0))
    # 2 the whole court before the serve, title
    S.append(shot('title', C[1], C[2], [(C[1], 0.05), (C[2], 2.20)],
                  [cam(C[1], (3.55, -2.3, 1.35), (0.75, 7.0, 2.25), 52), cam(C[2], (3.40, -1.7, 1.25), (0.95, 7.0, 2.10), 50)], hide=['near', 'roof']))
    # 3 the serve in real time, in profile: its bounce, the stroke under the waist and both feet behind the line are seen
    S.append(shot('serve', C[2], C[3], [(C[2], 2.17), (C[3], 2.17 + C[3] - C[2] + 0.0)],
                  [cam(C[2], (6.0, 1.70, 1.02), (2.0, 2.30, 0.64), 47), cam(C[3], (5.8, 2.0, 1.00), (2.0, 2.66, 0.62), 47)], hide=['right', 'plates']))
    # 4 placement: whole court from above, slowed down
    v4 = C[3]
    S.append(shot('placement', C[3], C[4], [(v4, tS + 0.02), (v4 + 1.0, tS + 0.34), (v4 + 3.15, B_SERVE['t']), (v4 + 4.25, GLASS['t']), (C[4], GLASS['t'] + 0.09)],
                  [cam(C[3], (1.2, -9.6, 13.2), (0.1, 9.3, 0), 57), cam(C[4], (0.2, -6.8, 13.6), (-0.5, 10.8, 0), 55)], hide=['near', 'plates'], ballPx=24,
                  gfx=[dict(k='zone', c=[-3.55, 15.15], size=[2.5, 2.9], t0=v4 + 0.25, t1=C[4], color='orange'), trail(tS, tR, v4, C[4], px=9), bounce(B_SERVE, v4 + 3.1, C[4]), bounce(GLASS, v4 + 4.2, C[4], wall=True, r=0.15)]))
    # 5 the same ball from the side of the receiver
    v5 = C[4]
    S.append(shot('receiver', C[4], C[5], [(v5, 3.86), (v5 + 1.2, B_SERVE['t']), (v5 + 2.25, tR), (C[5], tR + 0.30)],
                  [cam(v5, (-0.70, 13.0, 1.60), (-3.88, 17.6, 0.95), 47), cam(C[5], (-0.80, 13.45, 1.50), (-3.95, 17.6, 0.98), 46)], ballPx=14,
                  gfx=[trail(3.7, 5.2, v5, C[5], px=7, tail=0.5), dict(k='arrow', pts=[[-2.45, 17.85], [-2.95, 18.0], [-3.5, 18.45]], t0=v5 + 0.35, t1=C[5] - 0.9, color='petrol', w=0.07)]))
    # 6 the space: time almost stops, the camera does not
    v6 = C[5]
    S.append(shot('space', C[5], C[6], [(v6, tR + 0.10), (v6 + 1.1, tR + 0.36), (C[6], tR + 0.50)],
                  [cam(v6, (2.6, -5.8, 7.4), (0.05, 12.4, 0), 44), cam(C[6], (-0.3, -6.4, 9.6), (0.0, 11.4, 0), 45)], hide=['near', 'plates'], ballPx=22,
                  gfx=[dict(k='ring', on='R1', t0=v6 + 0.4, t1=C[6], color='petrol'), dict(k='ring', on='R2', t0=v6 + 0.55, t1=C[6], color='petrol'), dict(k='gap', a='R1', b='R2', t0=v6 + 1.0, t1=C[6], color='orange', depth=3.0),
                       trail(tR, tV, v6, C[6], px=7, alpha=0.8), dict(k='ring', on='S1', t0=v6 + 2.6, t1=C[6], color='orange')]))
    # 7 the volley: technique
    v7 = C[6]
    S.append(shot('volley', C[6], C[7], [(v7, 5.27), (v7 + 0.62, 5.60), (v7 + 1.42, tV), (C[7], tV + 0.27)],
                  [cam(v7, (-0.95, 8.75, 1.15), (1.90, 6.55, 0.95), 42), cam(C[7], (-0.75, 8.85, 1.10), (1.95, 6.95, 0.95), 42)], hide=['left'], ballPx=8,
                  gfx=[trail(tV, tV + 0.5, v7 + 1.3, C[7], px=9)]))
    # 8 real time: the ball goes between them, both hesitate, the answer dies in the net
    v8 = C[7]
    S.append(shot('answer', C[7], C[8], [(v8, tV - 0.05), (C[8], tV - 0.05 + C[8] - C[7])],
                  [cam(v8, (0.92, 1.1, 2.55), (0.90, 12.0, 0.6), 44), cam(C[8], (0.70, 1.5, 2.45), (0.62, 12.0, 0.6), 44)], hide=['near', 'plates'], ballPx=18,
                  gfx=[trail(tV, tE, v8, v8 + 1.35, px=8, tail=0.45, fadeOut=0.4)]))
    # 9 why: from straight above
    v9 = C[8]
    S.append(shot('why', C[8], C[9], [(v9, tV - 0.02), (v9 + 1.4, tV + 0.18), (v9 + 3.7, B_VOLLEY['t'] - 0.03), (v9 + 4.6, B_VOLLEY['t'] + 0.05), (C[9], tE + 0.02)],
                  [cam(v9, (0, 14.9, 22.2), (0, 14.901, 0), 45), cam(v9 + 3.55, (0, 15.0, 21.7), (0, 15.001, 0), 45), cam(v9 + 5.0, (0, 16.75, 14.4), (0, 16.751, 0), 45), cam(C[9], (0, 16.85, 13.7), (0, 16.851, 0), 45)], ballPx=20, hide=['near', 'far', 'left', 'right', 'lines'],
                  gfx=[trail(tV, tE, v9, C[9], px=9), # from the side line the answer can cross at a sharp angle (dashed); from the middle no line to the net posts is as open
                       dict(k='arrow', pts=[[-4.3, 17.3], [4.6, 9.45]], t0=v9 + 0.95, t1=v9 + 2.75, color='white', w=0.10, dash=True, alpha=0.85, grow=0.5),
                       dict(k='fan', at=[0.0, 17.4], a0=-122, a1=-58, r=8.0, t0=v9 + 2.0, t1=v9 + 3.75, color='petrol', alpha=0.9),
                       dict(k='ring', on='R1', t0=v9 + 3.6, t1=C[9], color='petrol'), dict(k='ring', on='R2', t0=v9 + 3.6, t1=C[9], color='petrol'), bounce(B_VOLLEY, v9 + 3.7, C[9]),
                       dict(k='arrow', pts=[[-1.65, 17.45], [-0.55, 17.15]], t0=v9 + 3.75, t1=v9 + 5.6, color='petrol', w=0.10, dash=True, grow=0.4), dict(k='arrow', pts=[[1.05, 17.55], [0.30, 17.25]], t0=v9 + 3.95, t1=v9 + 5.2, color='petrol', w=0.10, dash=True, grow=0.4)]))
    # 10 stroke after stroke
    v10 = C[9]
    S.append(shot('build', C[9], C[10], [(v10, 7.45), (C[10], 8.35)],
                  [cam(v10, (6.4, -5.6, 9.6), (-0.4, 9.2, 0), 54), cam(C[10], (4.6, -7.0, 10.4), (-0.4, 9.4, 0), 54)], hide=['near', 'right', 'plates'], ballPx=0,
                  gfx=[trail(tS, tR, v10 + 2.05, C[10], px=9, full=True, fadeIn=0.35), trail(tR, tV, v10 + 3.05, C[10], px=9, full=True, fadeIn=0.35, color='petrol'), trail(tV, B_VOLLEY['t'], v10 + 3.95, C[10], px=11, full=True, fadeIn=0.35),
                       dict(bounce(B_SERVE, v10 + 2.1, C[10]), at=0), dict(bounce(B_VOLLEY, v10 + 4.0, C[10]), at=0)]))
    # 11 partners
    v11 = C[10]
    S.append(shot('partners', C[10], C[11], [(v11, MEET - 0.62), (v11 + 0.90, MEET), (v11 + 1.5, MEET + 0.28), (C[11], MEET + 1.95)],
                  [cam(v11, (0.42, 12.5, 2.35), (0.0, 7.45, 1.72), 45), cam(C[11], (0.10, 11.6, 2.10), (0.0, 7.2, 1.66), 45)], focus=[dict(at=v11, on=[0, 7.45, 1.3], aperture=0.010), dict(at=C[11], on=[0, 6.0, 1.3], aperture=0.010)], hide=['plates'], ballPx=0))
    titles = [dict(kind='title', t0=C[1] + 0.12, t1=C[2] - 0.05, text='CONSTRUYE\nEL PUNTO', sub='Saque, colocación y lectura táctica.', size=150),
              dict(kind='key', t0=C[3] + 0.35, t1=C[3] + 2.75, text='COLOCACIÓN > POTENCIA', size=84),
              dict(kind='key', t0=C[5] + 1.15, t1=C[6] - 0.1, text='ESPACIO GENERADO', size=104),
              dict(kind='key', t0=C[6] + 1.30, t1=C[7] + 0.0, text='JUEGA AL CENTRO', size=104),
              dict(kind='list', t0=C[8] + 2.05, t1=C[9] - 0.05, text='REDUCE ÁNGULOS', index=1, size=70),
              dict(kind='list', t0=C[8] + 3.75, t1=C[9] - 0.05, text='GENERA DUDAS', index=2, size=70),
              dict(kind='list', t0=C[8] + 4.80, t1=C[9] - 0.05, text='PROVOCA UNA RESPUESTA DIFÍCIL', index=3, size=70),
              dict(kind='tag', t0=C[8] + 1.05, t1=C[8] + 2.75, text='DESDE EL LATERAL', p=[-4.05, 16.2, 0.0], size=36, x=0),
              dict(kind='tag', t0=C[8] + 2.2, t1=C[8] + 3.75, text='DESDE EL CENTRO', p=[0.0, 13.6, 0.0], size=36, x=-50),
              dict(kind='tag', t0=C[8] + 4.9, t1=C[9] - 0.1, text='¿QUIÉN?', p=[-0.25, 18.55, 0.0], size=44, x=-50),
              dict(kind='tag', t0=C[9] + 2.12, t1=C[10] - 0.05, text='SAQUE', index=1, p=[2.3, 3.4, 0.0], size=44, x=8),
              dict(kind='tag', t0=C[9] + 3.10, t1=C[10] - 0.05, text='RESTO', index=2, p=[PT['return'][0], PT['return'][1], 1.6], size=44, x=-108),
              dict(kind='tag', t0=C[9] + 4.00, t1=C[10] - 0.05, text='VOLEA', index=3, p=[B_VOLLEY['p'][0], B_VOLLEY['p'][1], 0.9], size=44, x=12),
              dict(kind='close', t0=C[10] + 0.35, t1=C[11] + 0.0, text='NO GOLPEES MÁS FUERTE.\nJUEGA MÁS INTELIGENTE.', size=80)]
    fx = [('whoosh_quick_air', C[1], -17, 'peak'), ('click_tag_on', C[3] + 0.35, -22), ('reveal_bloom', C[5] + 1.0, -16), ('whoosh_deep_a', C[8], -17, 'peak'), *[('click_precise_a', C[8] + d, -21) for d in (2.05, 3.75, 4.80)],
          *[('click_soft_b', C[9] + d, -23) for d in (2.12, 3.10, 4.00)], ('whoosh_quick_b', C[11] - 0.15, -17, 'peak')]
    # the music is one take: its last hit falls on the end card, three bars are left out on a down beat
    music = [(0, 0), (3.30, 3.81), (23.02, 29.96)]
    return dict(id='padel001-social', w=1080, h=1920, at=at, shots=S, titles=titles, dur=C[12], fx=fx, music=music, end=dict(card=C[11], logo=C[11] + 0.25, credit=C[11] + 1.15), safe=dict(top=230, bottom=400, side=64))


# ------------------------------------------------------------------ 16:9
def edu():
    """the lesson: first the whole point in real time, then stroke by stroke with the whole court in view"""
    at = {'hook': 0.55, 'fijate': 7.35, 'busca': 9.55, 'cristal': 12.35, 'ahora': 18.65, 'espacio': 20.95, 'porque': 28.95, 'razones': 30.20, 'fuerte': 36.20, 'punto': 38.30}
    C = [0.0, 7.0, 9.30, 14.45, 18.30, 23.45, 26.25, 28.65, 35.85, 42.10, 46.00, 50.40]
    S = []
    # 1 the point in real time from the broadcast side
    S.append(shot('rally', C[0], C[1], [(0, 0.80), (C[1], 7.80)],
                  [cam(0, (0.9, -8.0, 6.9), (0.1, 9.0, 0.0), 39), cam(C[1], (0.4, -7.0, 6.4), (0.0, 9.6, 0.1), 37)], hide=['near', 'plates'], ballPx=14, gfx=[trail(tS, tE + 0.66, 2.4, C[1] - 0.4, px=6, tail=0.38, alpha=0.85, fadeOut=0.3)]))
    # 2 the serve in profile
    v = C[1]
    S.append(shot('serve', C[1], C[2], [(v, 2.28), (v + 1.35, tS), (C[2], tS + 0.62)],
                  [cam(v, (6.6, 1.70, 1.22), (2.0, 3.0, 0.78), 40), cam(C[2], (6.4, 2.1, 1.18), (2.0, 3.35, 0.78), 40)], hide=['right', 'plates'], ballPx=0))
    # 3 placement
    v = C[2]
    S.append(shot('placement', C[2], C[3], [(v, tS + 0.02), (v + 1.0, tS + 0.34), (v + 3.35, B_SERVE['t']), (v + 4.75, GLASS['t']), (C[3], GLASS['t'] + 0.07)],
                  [cam(v, (1.7, -7.8, 10.4), (0.1, 8.7, 0), 41), cam(C[3], (0.4, -6.0, 10.6), (-0.4, 10.4, 0), 37)], hide=['near', 'plates'], ballPx=17,
                  gfx=[dict(k='zone', c=[-3.55, 15.15], size=[2.5, 2.9], t0=v + 0.3, t1=C[3], color='orange'), trail(tS, tR, v, C[3], px=8), bounce(B_SERVE, v + 3.3, C[3]), bounce(GLASS, v + 4.7, C[3], wall=True, r=0.15)]))
    # 4 the receiver moves and answers
    v = C[3]
    S.append(shot('receiver', C[3], C[4], [(v, 3.86), (v + 1.15, B_SERVE['t']), (v + 2.45, tR), (C[4], tR + 0.36)],
                  [cam(v, (0.6, 12.2, 2.10), (-3.35, 17.5, 0.92), 33), cam(C[4], (0.3, 12.5, 1.95), (-3.45, 17.5, 0.98), 32)], hide=['plates'], ballPx=12,
                  gfx=[trail(3.7, 5.2, v, C[4], px=6, tail=0.5), dict(k='arrow', pts=[[-2.45, 17.85], [-2.95, 18.0], [-3.5, 18.45]], t0=v + 0.35, t1=C[4] - 1.0, color='petrol', w=0.07)]))
    # 5 the space
    v = C[4]
    S.append(shot('space', C[4], C[5], [(v, tR + 0.10), (v + 1.2, tR + 0.36), (C[5], tR + 0.50)],
                  [cam(v, (3.2, -4.4, 6.4), (0.1, 12.1, 0), 36), cam(C[5], (-0.4, -4.6, 8.8), (0.0, 12.0, 0), 35)], hide=['near', 'plates'], ballPx=16,
                  gfx=[dict(k='ring', on='R1', t0=v + 0.4, t1=C[5], color='petrol'), dict(k='ring', on='R2', t0=v + 0.55, t1=C[5], color='petrol'), dict(k='gap', a='R1', b='R2', t0=v + 1.1, t1=C[5], color='orange', depth=3.0),
                       trail(tR, tV, v, C[5], px=6, alpha=0.8), dict(k='ring', on='S1', t0=v + 2.8, t1=C[5], color='orange')]))
    # 6 the volley
    v = C[5]
    S.append(shot('volley', C[5], C[6], [(v, 5.22), (v + 0.75, 5.58), (v + 1.70, tV), (C[6], tV + 0.27)],
                  [cam(v, (-1.55, 9.35, 1.38), (1.05, 6.55, 0.94), 36), cam(C[6], (-1.30, 9.35, 1.32), (1.15, 6.85, 0.92), 36)], hide=['left', 'plates'], ballPx=8, gfx=[trail(tV, tV + 0.5, v + 1.6, C[6], px=8)]))
    # 7 the answer in real time
    v = C[6]
    S.append(shot('answer', C[6], C[7], [(v, tV - 0.08), (C[7], tV - 0.08 + C[7] - v)],
                  [cam(v, (1.0, 1.0, 2.55), (0.35, 12.0, 0.75), 35), cam(C[7], (0.8, 1.5, 2.45), (0.25, 12.0, 0.75), 35)], hide=['near', 'plates'], ballPx=14, gfx=[trail(tV, tE, v, v + 1.4, px=7, tail=0.45, fadeOut=0.4)]))
    # 8 why: the board. The court on the right, the three reasons on the dark side
    v = C[7]
    up = lambda x, y, z: ((x, y, z), (x, y + 0.001, 0))
    S.append(shot('why', C[7], C[8], [(v, tV - 0.02), (v + 1.5, tV + 0.18), (v + 3.9, B_VOLLEY['t'] - 0.03), (v + 4.8, B_VOLLEY['t'] + 0.05), (C[8], tE + 0.02)],
                  [cam(v, *up(-1.9, 12.3, 25.0), 40), cam(v + 3.6, *up(-2.0, 12.4, 24.5), 40), cam(v + 5.1, *up(-3.45, 15.4, 16.0), 40), cam(C[8], *up(-3.4, 15.5, 15.4), 40)], hide=['near', 'far', 'left', 'right', 'plates'], ballPx=15,
                  gfx=[trail(tV, tE, v, C[8], px=8),
                       dict(k='arrow', pts=[[-4.3, 17.3], [4.6, 9.45]], t0=v + 1.05, t1=v + 2.95, color='white', w=0.10, dash=True, alpha=0.85, grow=0.5),
                       dict(k='fan', at=[0.0, 17.4], a0=-122, a1=-58, r=8.0, t0=v + 2.15, t1=v + 3.95, color='petrol', alpha=0.9),
                       dict(k='ring', on='R1', t0=v + 3.75, t1=C[8], color='petrol'), dict(k='ring', on='R2', t0=v + 3.75, t1=C[8], color='petrol'), bounce(B_VOLLEY, v + 3.9, C[8]),
                       dict(k='arrow', pts=[[-1.65, 17.45], [-0.55, 17.15]], t0=v + 3.95, t1=v + 5.8, color='petrol', w=0.10, dash=True, grow=0.4), dict(k='arrow', pts=[[1.05, 17.55], [0.30, 17.25]], t0=v + 4.15, t1=v + 5.4, color='petrol', w=0.10, dash=True, grow=0.4)]))
    # 9 stroke after stroke
    v = C[8]
    S.append(shot('build', C[8], C[9], [(v, 7.45), (C[9], 8.35)],
                  [cam(v, (8.2, -4.6, 8.8), (0.1, 8.1, 0), 38), cam(C[9], (6.6, -6.4, 9.4), (0.0, 8.1, 0), 38)], hide=['near', 'right', 'plates'], ballPx=0,
                  gfx=[trail(tS, tR, v + 2.45, C[9], px=8, full=True, fadeIn=0.35), trail(tR, tV, v + 3.45, C[9], px=8, full=True, fadeIn=0.35, color='petrol'), trail(tV, B_VOLLEY['t'], v + 4.35, C[9], px=10, full=True, fadeIn=0.35),
                       dict(bounce(B_SERVE, v + 2.5, C[9]), at=0), dict(bounce(B_VOLLEY, v + 4.4, C[9]), at=0)]))
    # 10 partners
    v = C[9]
    S.append(shot('partners', C[9], C[10], [(v, MEET - 0.62), (v + 0.90, MEET), (v + 1.5, MEET + 0.28), (C[10], MEET + 1.95)],
                  [cam(v, (0.55, 12.4, 1.95), (-0.35, 7.45, 1.32), 34), cam(C[10], (0.20, 11.6, 1.85), (-0.35, 7.2, 1.30), 34)], focus=[dict(at=v, on=[0, 7.45, 1.3], aperture=0.010), dict(at=C[10], on=[0, 6.0, 1.3], aperture=0.010)], hide=['plates'], ballPx=0))
    W = C[7]
    titles = [dict(kind='title', t0=0.45, t1=3.55, text='CONSTRUYE\nEL PUNTO', sub='Saque, colocación\ny lectura táctica.', size=128),
              dict(kind='key', t0=C[2] + 0.35, t1=C[2] + 3.0, text='COLOCACIÓN\n> POTENCIA', size=84),
              dict(kind='key', t0=C[4] + 1.25, t1=C[5] - 0.1, text='ESPACIO GENERADO', size=96),
              dict(kind='key', t0=C[5] + 1.55, t1=C[6], text='JUEGA AL CENTRO', size=96),
              dict(kind='list', t0=W + 2.2, t1=C[8] - 0.05, text='REDUCE ÁNGULOS', index=1, size=45, y=400),
              dict(kind='list', t0=W + 3.95, t1=C[8] - 0.05, text='GENERA DUDAS', index=2, size=45, y=424),
              dict(kind='list', t0=W + 5.0, t1=C[8] - 0.05, text='PROVOCA UNA RESPUESTA DIFÍCIL', index=3, size=45, y=448),
              dict(kind='tag', t0=W + 1.15, t1=W + 2.95, text='DESDE EL LATERAL', p=[-4.05, 16.2, 0.0], size=30, x=0),
              dict(kind='tag', t0=W + 2.35, t1=W + 3.95, text='DESDE EL CENTRO', p=[0.0, 13.6, 0.0], size=30, x=-50),
              dict(kind='tag', t0=W + 5.05, t1=C[8] - 0.1, text='¿QUIÉN?', p=[-0.25, 18.6, 0.0], size=40, x=-50),
              dict(kind='tag', t0=C[8] + 2.5, t1=C[9] - 0.05, text='SAQUE', index=1, p=[2.3, 3.4, 0.0], size=38, x=8),
              dict(kind='tag', t0=C[8] + 3.5, t1=C[9] - 0.05, text='RESTO', index=2, p=[PT['return'][0], PT['return'][1], 1.6], size=38, x=-108),
              dict(kind='tag', t0=C[8] + 4.4, t1=C[9] - 0.05, text='VOLEA', index=3, p=[0.75, 14.75, 0.0], size=38, x=0),
              dict(kind='close', t0=C[9] + 0.35, t1=C[10], text='NO GOLPEES MÁS FUERTE.\nJUEGA MÁS INTELIGENTE.', size=82)]
    fx = [('click_tag_on', C[2] + 0.35, -22), ('reveal_bloom', C[4] + 1.1, -16), ('whoosh_quick_air', C[1], -18, 'peak'), ('whoosh_deep_a', W, -17, 'peak'), *[('click_precise_a', W + d, -21) for d in (2.2, 3.95, 5.0)],
          *[('click_soft_b', C[8] + d, -23) for d in (2.5, 3.5, 4.4)], ('whoosh_quick_b', C[10] - 0.15, -17, 'peak')]
    music = [(0, 0), (2.9, 2.9 + 47.14 - C[10])]
    return dict(id='padel001-educational', w=1920, h=1080, at=at, shots=S, titles=titles, dur=C[11], fx=fx, music=music, end=dict(card=C[10], logo=C[10] + 0.25, credit=C[10] + 1.15), safe=dict(top=64, bottom=84, side=84), subSize=46)


def write(E, out):
    os.makedirs(out, exist_ok=True)
    film = dict(id=E['id'], anim='padel/padel001.anim.json', fps=30, width=E['w'], height=E['h'], duration=round(E['dur'], 3), tier='PRODUCTION', shots=E['shots'], titles=E['titles'], subs=subtitles(E['at']), end=E['end'], safe=E['safe'], **({'subSize': E['subSize']} if 'subSize' in E else {}))
    for s in film['shots']:
        s.setdefault('hide', [])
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
