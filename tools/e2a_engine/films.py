"""E2A Sports Engine: films as data.

    [E2A_CLIENT=<brand folder>] python3 tools/e2a_engine/films.py social|edu|demo <outdir>

social, edu: the padel pilot V002 with the engine, for the brand in E2A_CLIENT (brands of clients are private: this repository is public). The approved edit of the padel studio (padel002: shots, times, titles, subtitles, sound) stays as it is; this file only
adds places, light, tactical graphics and the words in colour, so voice and picture keep their sync. demo: the presentation of the engine (own edit, brand E2A).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'padel'))
import edit002 as E  # noqa: E402

CLIENT = os.environ.get('E2A_CLIENT', 'e2a')
A, S, T = 'ENV_01', 'ENV_03', 'ENV_02'      # match, tactical studio, training
SERVE, VOLLEY = E.HIT['serve'], E.HIT['volley']
P_SERVE, P_VOLLEY = [float(x) for x in E.PT['serve']], [float(x) for x in E.PT['volley']]
EV = {e['k'] + str(i): e for i, e in enumerate(E.EV)}
FLOOR = next(e for e in E.EV if e['k'] == 'bounce' and 4.2 < e['t'] < 4.5)
GLASS = next(e for e in E.EV if e['k'] == 'wall')
DEEP = next(e for e in E.EV if e['k'] == 'bounce' and 6.3 < e['t'] < 6.5)
NET = next(e for e in E.EV if e['k'] == 'net')
KEY = ['mucho antes', 'saque', 'colocación', 'cristal lateral', 'desplazarse', 'devolución', 'oportunidad', 'el espacio', 'volea de revés al centro', '¿Por qué funciona?', 'ángulos', 'dudas', 'decisión defensiva', 'construir el punto', 'golpe a golpe']


def impact(e, v0, v1, n='z', **k):
    return dict(k='impact', at=e['t'], p=[float(x) for x in e['p']], n=n, t0=v0, t1=v1, **k)


def options(v0, v1, step=0.45, **k):
    """the volley could go to three places; the one of the play comes last. No figures: which one is better is what the voice explains"""
    c = [float(DEEP['p'][0]), float(DEEP['p'][1])]
    return dict(k='options', t0=v0, t1=v1, step=step, **{'from': P_VOLLEY}, list=[dict(to=[-4.1, 14.6], T=0.66), dict(to=[4.1, 16.2], T=0.68), dict(to=c, T=0.64, chosen=True)], **k)


def dress(which):
    a, b, f = E.write({'social': E.social, 'edu': E.edu}[which](), '/tmp/e2a-engine/films')
    so = which == 'social'
    f.update(id=f'{CLIENT}-padel-v002-{"social" if so else "educational"}', engine=dict(sport='padel', client=CLIENT, preset='social' if so else 'educational', quality='ULTRA'))
    f.pop('v2', None)
    f.pop('tier', None)
    for q in f['subs']:
        for w in KEY:
            i = q['text'].lower().find(w.lower())
            if i >= 0:
                q['text'] = q['text'][:i] + '*' + q['text'][i:i + len(w)] + '*' + q['text'][i + len(w):]
                break
    for s in f['shots']:
        i, a0, a1 = s['id'], s['from'], s['to']
        g, tac = s.get('gfx', []), []
        s['env'] = {'placement': A, 'receiver': S, 'space': A, 'why': S, 'doubt': S, 'build': S, 'partners': T}.get(i, A)
        if i == 'placement':
            s['sweep'] = dict(to=S, t0=a0 + 0.15, t1=a0 + 1.35)
            g[:] = [q for q in g if q['k'] != 'bounce']
            vf = next(v / 240 for v in range(round(a0 * 240), round(a1 * 240)) if E.curve(s['time'], np.array([v / 240]))[0] >= FLOOR['t'])
            tac += [impact(FLOOR, vf, a1, r=0.20, fadeIn=0.01), impact(GLASS, vf, a1, 'x', r=0.20, fadeIn=0.01)]
            if so:                          # a phone shows two ideas at a time: the zone has done its work when the ball lands in it
                for q in g:
                    if q['k'] == 'zone':
                        q['t1'], q['fadeOut'] = vf, 0.25
        if i == 'receiver':                 # where the receiver stood, and how far the glass sends them
            g[:] = [q for q in g if q['k'] != 'move' and not (so and q.get('color') == 'petrol')]
            tac += [dict(k='ghost', on='R1', at=3.4, t0=a0, t1=a1, fadeIn=0.2)]
            if so:                          # upright picture: the lens turns between the player and the place they left, and opens until both are in
                u, w = [np.asarray(E.hips('R1', t), float).reshape(-1)[:2] for t in (3.4, 4.3)]
                for c in s['cam']:
                    c['tgt'] = [c['tgt'][0] + 0.42 * float(u[0] - w[0]), c['tgt'][1] + 0.42 * float(u[1] - w[1]), c['tgt'][2]]
                s['keep'] = [[float(u[0]) + d, float(u[1]), 1.0] for d in (-0.38, 0.38)] + ['R1']
            if not so:
                tac += [dict(k='heat', on=['R1'], t0=a0 + 0.2, t1=a1, **{'from': 3.3, 'to': 4.75}, radius=0.45)]
            else:
                g += [dict(k='move', on='R1', **{'from': 3.4, 'to': 4.6}, t0=a0 + 0.1, t1=a1)]
                g[:] = [q for q in g if q['k'] not in ('trail', 'bounce', 'hit')]
        if i == 'space':
            s['sweep'] = dict(to=S, t0=a0 + 0.05, t1=a0 + 1.0)
            r = next(q['t0'] for q in g if q['k'] == 'gap')
            for q in g:
                if q['k'] == 'ring' and so:
                    q['t1'], q['fadeOut'] = r + 0.75, 0.3
            tac += [options(r + 0.8, a1, 0.30)]
        if i == 'doubt' and so:             # rings and question arrows are the idea; the ball is seen without its trail
            g[:] = [q for q in g if q['k'] != 'trail']
        if i == 'contact' or i == 'volleycu':
            t0, p = (SERVE, P_SERVE) if i == 'contact' else (VOLLEY, P_VOLLEY)
            s['shadow'] = dict(at=[p[0], p[1]], half=3.2)
        if i in ('serve', 'volley', 'open', 'read', 'reply'):
            c = {'serve': P_SERVE, 'open': P_SERVE, 'volley': P_VOLLEY, 'read': P_VOLLEY, 'reply': [-4.3, 18.4]}[i]
            s['shadow'] = dict(at=[c[0], c[1]], half=6.0)
        if i == 'answer':
            g[:] = [q for q in g if q['k'] != 'bounce']
            tac += [impact(DEEP, a0, a1, r=0.2)]
        if i == 'build':
            s['sweep'] = dict(to=T, t0=a0 + 0.1, t1=a0 + 1.5)
        if tac:
            s['tac'] = tac
    return f, json.load(open(b))


def shot(i, a, b, time, camera=None, **k):
    return dict(id=i, **{'from': a, 'to': b}, time=[[float(x), float(y)] for x, y in time], **(dict(camera=camera) if camera else {}), blur=True, **k)


def demo():
    N, H = ['near', 'plates'], ['plates']
    Q = [
        shot('turf', 0.0, 2.0, [(0, 4.335), (0.75, FLOOR['t']), (2.0, 4.425)], dict(use='CAM_08', target=[-4.02, 15.55, 0.035], dist=0.46, height=0.13, angle=52, sweep=-10, mm=42), env=A, fibres=dict(at=[-4.02, 15.6], r=0.62), shadow=dict(at=[-4, 15.5], half=2.6), ballPx=0, hide=H, focus=[dict(at=0, on=[-4.02, 15.55, 0.03], aperture=0.006)]),
        shot('racket', 2.0, 4.0, [(2.0, 3.10), (4.0, 3.19)], dict(use='CAM_09', target='S1.racket', dist=0.72, height=0.06, angle=110, sweep=55, mm=44), env=A, shadow=dict(at=[2.4, 2.4], half=2.6), ballPx=0, hide=N, focus=[dict(at=2, on='S1.racket', aperture=0.004)]),
        shot('court', 4.0, 7.2, [(4.0, 3.45), (7.2, 5.85)], dict(use='CAM_07', target=[0, 10, 0.4], dist=17.5, height=6.4, angle=-46, sweep=40, tilt=-1.2, mm=30), env=A, sweep=dict(to=T, t0=5.0, t1=6.5), ballPx=12, hide=N),
        shot('stroke', 7.2, 9.0, [(7.2, 5.33), (8.2, 5.70), (9.0, 5.76)], dict(use='CAM_12', target='S1', dist=3.0, height=0.1, angle=158, mm=38), env=T, ballPx=0, hide=N, shadow=dict(at=[1.6, 7.4], half=6)),
        shot('impact', 9.0, 10.8, [(9.0, 5.752), (9.8, VOLLEY), (10.8, 5.779)], dict(use='CAM_08', target=P_VOLLEY, dist=0.72, height=0.10, angle=150, sweep=-14, mm=46), env=A, ballPx=0, hide=H, shadow=dict(at=[1.6, 7.4], half=2.6), tac=[dict(k='spin', t0=9.95, t1=10.8, fadeIn=0.2)]),
        shot('glass', 10.8, 13.0, [(10.8, 4.30), (11.6, GLASS['t']), (11.95, 4.615), (13.0, 4.72)], dict(use='CAM_05', side='left', target=[-4.97, 17.5, 0.65], lead=-2.5, dist=1.25, height=1.1, mm=30), env=A, ballPx=0, hide=H, tac=[impact(GLASS, 10.8, 13.0, 'x', r=0.13), dict(k='compare', at=GLASS['t'], p=[float(x) for x in GLASS['p']], len=0.30, t0=11.7, t1=13.0)]),
        shot('flight', 13.0, 15.4, [(13.0, 3.40), (14.9, 4.75), (15.4, 4.90)], dict(use='CAM_01', height=6.6, dist=6.0, mm=33), env=A, sweep=dict(to=S, t0=13.15, t1=14.6), ballPx=15, hide=N, gfx=[dict(k='trail', **{'from': SERVE, 'to': E.HIT['return']}, t0=13.0, t1=15.4, px=7)], tac=[impact(FLOOR, 13.0, 15.4, r=0.2), dict(k='ghost', on='R1', at=3.4, t0=13.9, t1=15.4)]),
        shot('options', 15.4, 17.4, [(15.4, 5.66), (15.9, 5.755), (17.4, 5.757)], dict(use='CAM_11', target='S1', dist=1.9, height=0.42, angle=20, side='left', mm=27), env=S, ballPx=0, hide=N, tac=[options(15.9, 17.4, 0.3)]),
        shot('top', 17.4, 19.4, [(17.4, 5.77), (19.4, 6.42)], dict(use='CAM_02', height=21, target=[0, 10, 0], mm=36, angle=90), env=S, ballPx=14, hide=N + ['roof'], gfx=[dict(k='gap', a='R1', b='R2', y=[13.6, 19.0], t0=17.5, t1=19.4, color='orange', grow=[17.5, 18.1]), dict(k='trail', **{'from': VOLLEY, 'to': DEEP['t']}, t0=17.4, t1=19.4, px=8)], tac=[dict(k='heat', on=['R1', 'R2'], t0=18.1, t1=19.4, **{'from': 3.3, 'to': 5.7}, radius=0.5)]),
    ]
    names = [(0.15, 1.95, 'CÉSPED CON FIBRA'), (2.1, 3.95, 'MATERIALES PBR'), (4.1, 7.1, 'UN PUNTO, TRES ENTORNOS'), (7.3, 8.95, 'CUERPO Y GOLPE'), (9.1, 10.75, 'IMPACTO Y EFECTO'), (10.9, 12.95, 'EXPECTATIVA Y REALIDAD'), (13.1, 15.35, 'TRAYECTORIA Y POSICIÓN'), (15.5, 17.35, 'DECISIÓN'), (17.5, 19.35, 'VISTA TÁCTICA')]
    f = dict(id='e2a-sports-engine-demo', anim='padel/padel002.anim.json', fps=30, width=1920, height=1080, duration=20.0, engine=dict(sport='padel', client='e2a', preset='cinematic', quality='ULTRA', tactical=dict(maxTogether=3)), titles=[], subs=[], safe=dict(top=64, bottom=84, side=84), subSize=46, chapters=[dict(t0=a, text=t) for a, _, t in names], shots=Q)
    # the last picture is held by the title of the engine, not by a card
    Q[-1]['to'], Q[-1]['time'][-1] = 20.0, [20.0, 6.60]
    Q[-1]['gfx'][0]['t1'] = Q[-1]['gfx'][1]['t1'] = Q[-1]['tac'][0]['t1'] = 20.0
    # brand E2A: no sound of a bouncing ball (owner rule 2 of CLAUDE.md; the exception is only for the client film)
    sound = [dict(s, cam=[dict(pos=dict(turf=[-3.7, 15.2, .1], racket=[2.6, 2, 1], court=[-8, -2, 6], stroke=[1, 5, 1], impact=[1.6, 7, 1], glass=[-4.5, 15, 1], flight=[0, -6, 6.6], options=[1.6, 5.5, 1.5], top=[0, 11, 16.5])[s['id']])]) for s in Q]
    a = dict(id=f['id'], duration=20.0, voice=[], sounds=[q for q in E.sounds(sound) if q['kind'] != 'bounce'], dead=float(NET['t']), fx=[], music=[(0, 0)], cuts=[s['from'] for s in Q], titles=[], end=dict(card=19.3))
    return f, a


if __name__ == '__main__':
    which, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    f, a = demo() if which == 'demo' else dress(which)
    a['id'] = f['id']
    json.dump(f, open(os.path.join(out, f['id'] + '.film.json'), 'w'), ensure_ascii=False)
    json.dump(a, open(os.path.join(out, f['id'] + '.audio.json'), 'w'), ensure_ascii=False)
    print(f['id'], f['duration'], len(f['shots']), 'shots,', len(a['sounds']), 'sounds')
