#!/usr/bin/env python3
"""E2A Learn QA scanner (Fase 2 del Master Prompt Learn V001, 19 dic 2026). DETECTA, NUNCA EDITA.

Lee el props de un episodio E2ALearn (e2alNNN.props.json) y devuelve un informe con los segundos EXACTOS del máster
donde aparece cada posible problema. Para cada plano visible convierte el tiempo de vídeo en tiempo de jugada con su
`remap`, así que solo se informa de lo que de verdad se ve (congelados y cámaras lentas incluidos).

Categorías  BALL (balón) · ANIM (movimiento 2D de jugadores) · TACT (táctica) · EDIT (montaje) · SUBS (rótulos/voz).
Cada hallazgo lleva:
  severity    error | warn | info
  confidence  high | medium | low      (low = nunca justifica cambiar una jugada por sí solo)
  judge       auto   = el detector basta para confirmar el error
              coach  = necesita criterio humano de entrenador (puede ser un error enseñado a propósito)
Lo que NO cubre (necesita el motor 3D v33 vía tsx): piernas/deslizamientos de pie (leg_audit33.mts), sujeción del
balón en la mano (ballgrip_audit.mts), contacto 3D balón-cuerpo (ball_contact_audit.mts), altura de pases
(pass_apex_audit.mts). El informe lo recuerda. El audio real (restos de empalme, STT) va con splice_edge_audit.py
y la herramienta de audio de la Fase 3.

  python3 learn/tools/learn_qa.py PROPS.json [--md out.md] [--json out.json] [--min-sev warn] [--episode E2AL-007]
Salida: código 0 si no hay severity=error con confidence=high, 1 si los hay (sirve de puerta en CI).
Coordenadas del motor: x = -sx (coach), aro en (0, 1.575), línea de fondo y = 0, pista FIBA 15 x 28 m.
"""
import argparse, json, math, re, sys
from collections import defaultdict

FPS_DEF = 30
RIM = (0.0, 1.575)
LANE_HALF, LANE_TOP = 2.45, 5.8
COURT_HALF_W, COURT_L = 7.5, 28.0

# ---------------------------------------------------------------- umbrales (todos aquí, documentados)
TH = dict(
    speed_max=8.0,          # m/s sostenidos 0,15 s: por encima no es humano en pista
    accel_max=18.0,         # m/s^2 en ventana de 0,2 s, sostenidos 0,2 s (los kits usan ≈16 en frenadas de closeout/bump: calibrado en 007 V4)
    teleport=13.0,          # m/s entre dos muestras consecutivas de la pista
    overlap_opp=0.42,       # m entre centros de rivales (cuerpos que se atraviesan)
    overlap_mate=0.50,      # m entre compañeros
    overlap_min=0.10,       # s
    back_off=3.8,           # m/s: atacante corriendo de espaldas a su objetivo de mirada
    back_def=4.6,           # m/s: defensor (el retroceso defensivo es normal más despacio)
    back_angle=135.0,       # grados entre velocidad y mirada
    back_min=0.40,          # s
    turn_deg=110.0,         # cambio de rumbo en 0,25 s a más de turn_speed
    turn_speed=3.5,
    oob_margin=0.6,         # m fuera de la pista sin balón
    pass_slow=4.0,          # m/s (pases de > 3 m) = balón flotando, salvo bombeado
    pass_fast=17.0,         # m/s
    pass_body=0.45,         # m del balón (2D) a un tercer jugador a mitad de vuelo
    carry=2.2,              # m andados con el balón en las manos sin botar (regla 11: 1,2 / 1,9 m + tolerancia)
    shot_flight=(0.55, 2.2),  # s de vuelo de un tiro de > 5 m
    layup=(0.25, 2.2),
    lane3=3.05, lane3_warn=2.8,
    close=2.0, close_min=0.5,
    ball_guard=3.2,         # m: defensor asignado lejos del balón que lleva su hombre
    ball_guard_min=1.0,
    route_tol=1.6,          # m: flecha dibujada a mano frente a la pista real
    freeze_end=1.5,         # s de jugada ya terminada (todos quietos) que se ven en pantalla
    freeze_info=3.0,        # s de imagen congelada (remap plano): info
    freeze_warn=6.0,        # s: se marca 'larga' (las pizarras quietas de Learn son normales: siempre info)
    cap_wps=3.3,            # SYS-7 (E2AL-017 V2): un rótulo necesita palabras/3,3 + 0,6 s
    cap_chars=42,
    gap_words=4.0,          # s sin voz (solo info: la regla de silencio no aplica a Learn)
)


# ---------------------------------------------------------------- utilidades
def interp(tr, t):
    if t <= tr[0][0]:
        return tr[0][1], tr[0][2]
    lo, hi = 0, len(tr) - 1
    if t >= tr[hi][0]:
        return tr[hi][1], tr[hi][2]
    while hi - lo > 1:
        m = (lo + hi) // 2
        if tr[m][0] <= t:
            lo = m
        else:
            hi = m
    a, b = tr[lo], tr[hi]
    u = (t - a[0]) / max(1e-9, b[0] - a[0])
    return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])


def remap(rm, lt):
    if lt <= rm[0][0]:
        return rm[0][1]
    for (a, pa), (b, pb) in zip(rm, rm[1:]):
        if a <= lt <= b:
            return pa + (pb - pa) * (lt - a) / max(1e-9, b - a)
    return rm[-1][1]


def ang(vx, vy):
    return math.degrees(math.atan2(vy, vx))


def dang(a, b):
    d = (a - b + 180.0) % 360.0 - 180.0
    return abs(d)


def mmss(t):
    m = int(t // 60)
    return f'{m}:{t - 60 * m:04.1f}'


def runs(flags, ts, min_len):
    """flags[i] booleans on times ts -> list of (t0, t1, i0, i1) with t1 - t0 >= min_len"""
    out, s = [], None
    for i, f in enumerate(flags):
        if f and s is None:
            s = i
        if (not f or i == len(flags) - 1) and s is not None:
            e = i if f else i - 1
            if ts[e] - ts[s] >= min_len - 1e-9:
                out.append((ts[s], ts[e], s, e))
            s = None
    return out


class Play:
    def __init__(self, key, d, dt=1.0 / 30):
        self.key, self.d = key, d
        self.id = d.get('id', key)
        self.T = float(d.get('duration', 0) or 0)
        self.tracks = d.get('tracks', {})
        self.players = {p['id']: p for p in d.get('players', [])}
        self.O = [p for p, v in self.players.items() if v.get('team') == 'O']
        self.X = [p for p, v in self.players.items() if v.get('team') == 'X']
        self.ball = sorted(d.get('ball', []), key=lambda b: b.get('from', b.get('t0', 0)) if b['type'] == 'hold' else b.get('t0', 0))
        self.marks = d.get('marks', {})
        self.dt = dt
        n = max(2, int(self.T / dt) + 1)
        self.ts = [i * dt for i in range(n)]
        self.P = {p: [interp(tr, t) for t in self.ts] for p, tr in self.tracks.items() if tr}
        self.V = {}
        for p, xs in self.P.items():
            v = [(0.0, 0.0)] * len(xs)
            for i in range(1, len(xs) - 1):
                v[i] = ((xs[i + 1][0] - xs[i - 1][0]) / (2 * dt), (xs[i + 1][1] - xs[i - 1][1]) / (2 * dt))
            if len(xs) > 2:
                v[0], v[-1] = v[1], v[-2]
            self.V[p] = v
        self.screens = []
        for pid, acts in d.get('actions', {}).items():
            for a in acts:
                if a.get('type') in ('screen', 'bump'):
                    self.screens.append((pid, a.get('from', 0) - 0.6, a.get('to', 0) + 0.6))

    def seg_t(self, b):
        return (b['from'], b['to']) if b['type'] == 'hold' else (b['t0'], b['t1'])

    def owner(self, b):
        return b.get('player') if b['type'] != 'pass' else None

    def holder_at(self, t):
        for b in self.ball:
            t0, t1 = self.seg_t(b)
            if t0 - 1e-6 <= t <= t1 + 1e-6 and b['type'] in ('hold', 'shot', 'layup'):
                return b.get('player')
        return None

    def idx(self, t):
        return max(0, min(len(self.ts) - 1, int(round(t / self.dt))))

    def screened(self, pid, t):
        return any(s == pid and a <= t <= b for s, a, b in self.screens)


# ---------------------------------------------------------------- detectores por jugada (tiempo de jugada)
def F(cat, code, sev, conf, judge, t0, t1, who, msg):
    return dict(cat=cat, code=code, severity=sev, confidence=conf, judge=judge, pt0=round(t0, 3), pt1=round(t1, 3),
                who=who, msg=msg)


def check_ball(pl):
    out = []
    segs = pl.ball
    if not segs:
        return [F('BALL', 'B-NOBALL', 'info', 'high', 'auto', 0, pl.T, '-', 'jugada sin línea de balón')]
    # B-GAP / B-OVERLAP
    for a, b in zip(segs, segs[1:]):
        a0, a1 = pl.seg_t(a)
        b0, b1 = pl.seg_t(b)
        if b0 - a1 > 0.07:
            out.append(F('BALL', 'B-GAP', 'error', 'high', 'auto', a1, b0, f"{pl.owner(a) or a.get('to')}",
                         f'el balón no pertenece a nadie durante {b0 - a1:.2f} s (puede desaparecer o quedarse flotando)'))
        if a1 - b0 > 0.07:
            oa, ob = pl.owner(a), pl.owner(b)
            if oa and ob and oa != ob:
                out.append(F('BALL', 'B-OVERLAP', 'error', 'high', 'auto', b0, a1, f'{oa}/{ob}',
                             f'dos jugadores tienen el balón a la vez ({a1 - b0:.2f} s)'))
    # B-CHAIN: posesión coherente
    for a, b in zip(segs, segs[1:]):
        if a['type'] == 'pass' and b['type'] in ('hold', 'shot', 'layup'):
            if b.get('player') != a.get('to'):
                out.append(F('BALL', 'B-CHAIN', 'error', 'high', 'auto', a['t1'], pl.seg_t(b)[0] + 0.2,
                             f"{a.get('to')}->{b.get('player')}", f"pase a {a.get('to')} pero el balón lo tiene {b.get('player')}"))
        if b['type'] == 'pass' and a['type'] == 'hold' and a.get('player') != b.get('from'):
            out.append(F('BALL', 'B-CHAIN', 'error', 'high', 'auto', b['t0'] - 0.2, b['t0'],
                         f"{a.get('player')}->{b.get('from')}", f"pasa {b.get('from')} pero el balón lo tenía {a.get('player')}"))
        if b['type'] in ('shot', 'layup') and a['type'] == 'hold' and a.get('player') != b.get('player'):
            out.append(F('BALL', 'B-CHAIN', 'error', 'high', 'auto', b['t0'] - 0.2, b['t0'],
                         f"{a.get('player')}->{b.get('player')}", 'tira un jugador que no tenía el balón'))
    # pases
    for b in segs:
        if b['type'] != 'pass':
            continue
        s, r = b.get('from'), b.get('to')
        if s not in pl.tracks or r not in pl.tracks:
            continue
        t0, t1 = b['t0'], b['t1']
        p0, p1 = interp(pl.tracks[s], t0), interp(pl.tracks[r], t1)
        dist = math.dist(p0, p1)
        fl = max(1e-3, t1 - t0)
        sp = dist / fl
        lob = b.get('lobbed') or b.get('style') in ('overhead', 'lob', 'bounce_lob') or (b.get('arc') or 0) >= 2.4
        if dist > 3 and sp < TH['pass_slow'] and not lob:
            out.append(F('BALL', 'B-PASS-SLOW', 'warn', 'medium', 'auto', t0, t1, f'{s}->{r}',
                         f'pase de {dist:.1f} m a {sp:.1f} m/s: el balón parece flotar'))
        if sp > TH['pass_fast']:
            out.append(F('BALL', 'B-PASS-FAST', 'warn', 'medium', 'auto', t0, t1, f'{s}->{r}',
                         f'pase de {dist:.1f} m en {fl:.2f} s ({sp:.1f} m/s)'))
        interception = r in pl.X
        if not lob and not interception:
            worst = None
            for k in range(3, 8):
                u = k / 10.0
                t = t0 + u * fl
                bx, by = p0[0] + u * (p1[0] - p0[0]), p0[1] + u * (p1[1] - p0[1])
                for q, tr in pl.tracks.items():
                    if q in (s, r):
                        continue
                    d = math.dist((bx, by), interp(tr, t))
                    if d < TH['pass_body'] and (worst is None or d < worst[1]):
                        worst = (q, d, t)
            if worst:
                out.append(F('BALL', 'B-PASS-BODY', 'warn', 'medium', 'auto', worst[2] - 0.1, worst[2] + 0.1,
                             f'{s}->{r} x {worst[0]}',
                             f'el pase (no bombeado) pasa a {worst[1]:.2f} m de {worst[0]} a mitad de vuelo: '
                             'confirmar con ball_contact_audit.mts (3D)'))
    # carry: balón en las manos andando sin botar
    for i, b in enumerate(segs):
        if b['type'] != 'hold' or b.get('dribble'):
            continue
        p = b.get('player')
        if p not in pl.tracks:
            continue
        t0, t1 = b['from'], b['to']
        nxt = segs[i + 1] if i + 1 < len(segs) else None
        if nxt and nxt['type'] == 'layup':
            t1 = max(t0, t1 - 0.6)  # gather + 2 pasos legales
        L, last, t = 0.0, interp(pl.tracks[p], t0), t0
        while t < t1:
            t = min(t1, t + 0.05)
            q = interp(pl.tracks[p], t)
            L += math.dist(last, q)
            last = q
        if L > TH['carry']:
            out.append(F('BALL', 'B-CARRY', 'warn', 'medium', 'coach', t0, t1, p,
                         f'{p} recorre {L:.1f} m con el balón en las manos sin botar (posibles pasos)'))
    # tiros
    for b in segs:
        if b['type'] not in ('shot', 'layup'):
            continue
        p = b.get('player')
        if p not in pl.tracks:
            continue
        d = math.dist(interp(pl.tracks[p], b['t0']), RIM)
        fl = b['t1'] - b['t0']
        lo, hi = TH['shot_flight'] if b['type'] == 'shot' else TH['layup']
        if (b['type'] == 'layup' or d > 5) and not (lo <= fl <= hi):
            out.append(F('BALL', 'B-SHOT-TIME', 'warn', 'medium', 'auto', b['t0'], b['t1'], p,
                         f"{b['type']} desde {d:.1f} m con vuelo de {fl:.2f} s (trayectoria poco realista)"))
        if b['type'] == 'layup' and d > 3.2:
            out.append(F('BALL', 'B-LAYUP-FAR', 'warn', 'medium', 'auto', b['t0'] - 0.3, b['t0'], p,
                         f'bandeja que empieza a {d:.1f} m del aro'))
    # bote en el mismo fotograma de la recepción
    for a, b in zip(segs, segs[1:]):
        if a['type'] == 'pass' and b['type'] == 'hold' and b.get('dribble') and not b.get('secure') \
                and abs(b['from'] - a['t1']) < 0.05:
            out.append(F('BALL', 'B-CATCH-DRIBBLE', 'warn', 'medium', 'auto', a['t1'], a['t1'] + 0.3, b.get('player'),
                         'bota en el mismo fotograma de la recepción (regla CATCH): el balón puede escaparse de las manos'))
    return out


def check_anim(pl):
    out = []
    ts = pl.ts
    for p, xs in pl.P.items():
        v = pl.V[p]
        spd = [math.hypot(*q) for q in v]
        out += [F('ANIM', 'A-SPEED', 'warn', 'high', 'auto', a, b, p, f'{p} a {max(spd[i:j + 1]):.1f} m/s')
                for a, b, i, j in runs([s > TH['speed_max'] for s in spd], ts, 0.15)]
        acc = [0.0] * len(v)
        w = max(1, int(round(0.1 / pl.dt)))
        for i in range(w, len(v) - w):
            acc[i] = math.hypot(v[i + w][0] - v[i - w][0], v[i + w][1] - v[i - w][1]) / (2 * w * pl.dt)
        out += [F('ANIM', 'A-ACCEL', 'warn', 'medium', 'auto', a, b, p, f'{p} acelera/frena {max(acc[i:j + 1]):.0f} m/s² (cambio de ritmo brusco)')
                for a, b, i, j in runs([x > TH['accel_max'] for x in acc], ts, 0.2)]
        tr = pl.tracks[p]
        for a, b in zip(tr, tr[1:]):
            dtt = b[0] - a[0]
            if dtt > 1e-4 and math.dist(a[1:3], b[1:3]) / dtt > TH['teleport'] and math.dist(a[1:3], b[1:3]) > 0.25:
                out.append(F('ANIM', 'A-TELEPORT', 'error', 'high', 'auto', a[0], b[0], p,
                             f'{p} salta {math.dist(a[1:3], b[1:3]):.2f} m en {dtt * 1000:.0f} ms'))
        # giro brusco
        k = max(1, int(round(0.25 / pl.dt)))
        fl = [False] * len(v)
        for i in range(len(v) - k):
            if spd[i] > TH['turn_speed'] and spd[i + k] > TH['turn_speed'] and dang(ang(*v[i]), ang(*v[i + k])) > TH['turn_deg']:
                fl[i] = True
        out += [F('ANIM', 'A-TURN', 'warn', 'medium', 'auto', a, b + 0.25, p, f'{p} cambia de rumbo > {TH["turn_deg"]:.0f}° en 0,25 s a > {TH["turn_speed"]} m/s')
                for a, b, i, j in runs(fl, ts, 0.0)]
        # fuera de pista sin balón
        fl = []
        for i, (x, y) in enumerate(xs):
            o = abs(x) > COURT_HALF_W + TH['oob_margin'] or y < -TH['oob_margin'] or y > COURT_L + TH['oob_margin']
            near_ball = any(pl.holder_at(tt) == p for tt in (ts[i] - 2.5, ts[i] - 1.5, ts[i] - 0.5, ts[i], ts[i] + 0.5, ts[i] + 1.5))
            fl.append(o and not near_ball)
        out += [F('ANIM', 'A-OOB', 'warn', 'medium', 'coach', a, b, p, f'{p} fuera de la pista sin balón (y no es el sacador)') for a, b, i, j in runs(fl, ts, 0.3)]
    # cuerpos que se atraviesan
    ids = list(pl.P)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            same = pl.players.get(a, {}).get('team') == pl.players.get(b, {}).get('team')
            lim = TH['overlap_mate'] if same else TH['overlap_opp']
            fl = [math.dist(pl.P[a][k], pl.P[b][k]) < lim for k in range(len(ts))]
            for t0, t1, i0, i1 in runs(fl, ts, TH['overlap_min']):
                dmin = min(math.dist(pl.P[a][k], pl.P[b][k]) for k in range(i0, i1 + 1))
                out.append(F('ANIM', 'A-OVERLAP', 'error' if dmin < 0.3 else 'warn', 'high' if dmin < 0.3 else 'medium',
                             'auto', t0, t1, f'{a}-{b}', f'{a} y {b} a {dmin:.2f} m (los cuerpos se atraviesan)'))
    # correr de espaldas (velocidad opuesta a la mirada declarada)
    for p, acts in pl.d.get('actions', {}).items():
        if p not in pl.P:
            continue
        team = pl.players.get(p, {}).get('team')
        lim = TH['back_off'] if team == 'O' else TH['back_def']
        fl = [False] * len(ts)
        for a in acts:
            if a.get('type') not in ('face',):
                continue
            tgt = a.get('face')
            i0, i1 = pl.idx(a.get('from', 0)), pl.idx(a.get('to', 0))
            for k in range(i0, i1 + 1):
                me = pl.P[p][k]
                if tgt == 'ball':
                    h = pl.holder_at(ts[k])
                    if not h or h == p or h not in pl.P:
                        continue
                    tp = pl.P[h][k]
                elif tgt == 'rim':
                    tp = RIM
                elif tgt in pl.P:
                    tp = pl.P[tgt][k]
                else:
                    continue
                vx, vy = pl.V[p][k]
                if math.hypot(vx, vy) < lim:
                    continue
                if dang(ang(vx, vy), ang(tp[0] - me[0], tp[1] - me[1])) > TH['back_angle']:
                    fl[k] = True
        out += [F('ANIM', 'A-BACKWARDS', 'warn', 'low', 'coach', a, b, p,
                  f'{p} corre a > {lim} m/s de espaldas a hacia donde debe mirar (revisar si es intencionado)')
                for a, b, i, j in runs(fl, ts, TH['back_min'])]
    return out


def check_tact(pl):
    out = []
    ts = pl.ts
    # T-CLAIM: lo que dice la narración (claims del generador) frente a la jugada
    for c in pl.d.get('claims', []):
        if c.get('type') != 'open':
            continue
        t = pl.marks.get(c.get('at')) if isinstance(c.get('at'), str) else c.get('at')
        p = c.get('player')
        if t is None or p not in pl.tracks:
            continue
        me = interp(pl.tracks[p], t)
        dmin, who = min((math.dist(me, interp(pl.tracks[x], t)), x) for x in pl.X if x in pl.tracks) if pl.X else (99, '-')
        need = float(c.get('min', 1.5))
        if dmin < need:
            out.append(F('TACT', 'T-CLAIM-OPEN', 'error', 'high', 'auto', t - 0.3, t + 0.3, p,
                         f'la narración/guion dice "{c.get("says", "open")}" pero {p} tiene a {who} a {dmin:.2f} m (mínimo {need} m)'))
    # T-3SEC (misma regla que lane3s_audit.py: la cuenta se para en el primer tiro/bandeja - 0,3 s o en 'gather')
    rel = [bb['t0'] for bb in pl.ball if bb['type'] in ('shot', 'layup')]
    cut = pl.T + 1
    if rel:
        cut = rel[0] - 0.3
        g = pl.marks.get('gather')
        if isinstance(g, (int, float)) and g < rel[0]:
            cut = min(cut, g)
    for p in pl.O:
        if p not in pl.P:
            continue
        fl = [ts[k] < cut and abs(x) <= LANE_HALF and y <= LANE_TOP for k, (x, y) in enumerate(pl.P[p])]
        for a, b, i, j in runs(fl, ts, TH['lane3_warn']):
            dur = b - a + pl.dt
            if dur > TH['lane3']:
                out.append(F('TACT', 'T-3SEC', 'warn', 'high', 'coach', a, b, p, f'{p} {dur:.1f} s seguidos en la zona (3 segundos)'))
            elif dur > TH['lane3_warn']:
                out.append(F('TACT', 'T-3SEC', 'info', 'medium', 'coach', a, b, p, f'{p} {dur:.1f} s en la zona (cerca del límite)'))
    # T-CLOSE / T-PAINT (spacing)
    for i, a in enumerate(pl.O):
        for b in pl.O[i + 1:]:
            if a not in pl.P or b not in pl.P:
                continue
            fl = [math.dist(pl.P[a][k], pl.P[b][k]) < TH['close'] and not (pl.screened(a, ts[k]) or pl.screened(b, ts[k]))
                  for k in range(len(ts))]
            out += [F('TACT', 'T-CLOSE', 'info', 'low', 'coach', t0, t1, f'{a}-{b}', f'{a} y {b} a menos de {TH["close"]} m sin bloqueo (espacio mal ocupado)')
                    for t0, t1, i0, i1 in runs(fl, ts, TH['close_min'])]
    fl = [sum(1 for p in pl.O if p in pl.P and abs(pl.P[p][k][0]) <= LANE_HALF and pl.P[p][k][1] <= LANE_TOP) >= 3 for k in range(len(ts))]
    out += [F('TACT', 'T-PAINT', 'warn', 'medium', 'coach', a, b, 'O', '3 o más atacantes en la zona a la vez') for a, b, i, j in runs(fl, ts, 0.4)]
    # T-BALLGUARD: en individual, el defensor asignado lejos de su hombre con balón
    for x in pl.X:
        g = pl.players[x].get('guards')
        if not g or x not in pl.P or g not in pl.P:
            continue
        fl = []
        for k, t in enumerate(ts):
            h = pl.holder_at(t)
            if h != g:
                fl.append(False)
                continue
            d_b = math.dist(pl.P[g][k], RIM)
            fl.append(d_b < 9.0 and math.dist(pl.P[x][k], pl.P[g][k]) > TH['ball_guard'])
        out += [F('TACT', 'T-BALLGUARD', 'info', 'low', 'coach', a, b, f'{x}->{g}',
                  f'{x} lejos ({TH["ball_guard"]}+ m) de {g}, que tiene el balón cerca del aro (¿cambio, ayuda o error enseñado?)')
                for a, b, i, j in runs(fl, ts, TH['ball_guard_min'])]
    # T-CORNERS: penetración con las dos esquinas vacías
    for m, t in pl.marks.items():
        if not m.startswith('drive') or not isinstance(t, (int, float)):
            continue
        k = pl.idx(t + 0.3)
        corners = [p for p in pl.O if p in pl.P and abs(pl.P[p][k][0]) > 5.2 and pl.P[p][k][1] < 3.2]
        hy = pl.holder_at(t)
        if not corners and hy and hy in pl.P and pl.P[hy][k][1] < 14:
            out.append(F('TACT', 'T-CORNERS', 'info', 'low', 'coach', t, t + 0.6, 'O',
                         'penetración con las dos esquinas vacías (¿falta un apoyo en la esquina?)'))
    return out


# ---------------------------------------------------------------- recorrido del montaje
def scan(props, episode=None):
    ep = props['episode']
    fps = ep.get('fps', FPS_DEF)
    learn = props.get('learn', [])
    plays = {k: Play(k, v) for k, v in ep.get('plays', {}).items()}
    end = max([o.get('to', 0) for o in learn] + [0])
    shots = sorted(ep.get('shots', []), key=lambda s: s['at'])
    findings, meta = [], dict(plays=len(plays), shots=len(shots), duration=round(end, 3))

    def vf(cat, code, sev, conf, judge, v0, v1, who, msg, shot='-', play='-'):
        findings.append(dict(cat=cat, code=code, severity=sev, confidence=conf, judge=judge, t0=round(v0, 2), t1=round(v1, 2),
                             who=who, msg=msg, shot=shot, play=play))

    # detectores por jugada
    per_play = {}
    for k, pl in plays.items():
        per_play[k] = check_ball(pl) + check_anim(pl) + check_tact(pl)

    seen_play_issue = set()
    for si, s in enumerate(shots):
        s_end = shots[si + 1]['at'] if si + 1 < len(shots) else end
        L = s_end - s['at']
        if L <= 0:
            vf('EDIT', 'E-SHOT-ORDER', 'error', 'high', 'auto', s['at'], s['at'], s.get('id'), 'plano de duración <= 0', s.get('id'))
            continue
        pk = s.get('play')
        pl = plays.get(pk)
        rm = s.get('remap') or [[0, 0], [L, L]]
        n = max(1, int(round(L * fps)))
        lts = [i / fps for i in range(n)]
        pts = [remap(rm, lt) for lt in lts]
        if len(rm) < 2 or any(p_[0] < -1e-6 for p_ in rm):
            vf('EDIT', 'E-REMAP-BAD', 'error', 'high', 'auto', s['at'], s_end, pk,
               f'remap mal formado {rm[:3]} (un solo punto o tiempos negativos: el plano puede quedarse congelado)', s.get('id'), pk)
        if L < 0.25:
            vf('EDIT', 'E-FLASH-SHOT', 'warn', 'high', 'auto', s['at'], s_end, pk,
               f'plano de {L:.2f} s (fogonazo: se ve un instante y desaparece)', s.get('id'), pk)
        fz = [i > 0 and abs(pts[i] - pts[i - 1]) < 1e-5 for i in range(len(pts))]
        for a, b, i, j in runs(fz, lts, TH['freeze_info']):
            dur = b - a + 1.0 / fps
            big = dur >= TH['freeze_warn']
            vf('EDIT', 'E-FREEZE', 'info', 'medium', 'coach', s['at'] + a, s['at'] + b, pk,
               f'{"pausa larga" if big else "imagen congelada"} {dur:.1f} s (jugada parada en t={pts[i]:.2f}); ¿pausa explicativa o error de montaje?', s.get('id'), pk)
        if pl:
            # EDIT: jugada terminada en pantalla / tiempo hacia atrás
            fl = [pt > pl.T + 0.05 for pt in pts]
            for a, b, i, j in runs(fl, lts, TH['freeze_end']):
                vf('EDIT', 'E-FROZEN-END', 'warn', 'high', 'auto', s['at'] + a, s['at'] + b, pk,
                   f'la jugada ya terminó ({pl.T:.2f} s) y la imagen queda quieta {b - a:.1f} s', s.get('id'), pl.id)
            for (a, pa), (b, pb) in zip(rm, rm[1:]):
                if pb < pa - 0.05 and b - a < 0.2:
                    vf('EDIT', 'E-REWIND', 'info', 'medium', 'coach', s['at'] + a, s['at'] + b, pk,
                       f'el tiempo de jugada salta atrás {pa - pb:.2f} s dentro del plano (¿repetición intencionada?)', s.get('id'), pl.id)
            # hallazgos de la jugada visibles en este plano
            for f in per_play[pk]:
                fl = [f['pt0'] - 1e-3 <= pt <= f['pt1'] + 1e-3 for pt in pts]
                rr = runs(fl, lts, 0.0)
                if not rr:
                    continue
                seen_play_issue.add((pk, f['code'], f['who'], f['pt0']))
                for a, b, i, j in rr:
                    vf(f['cat'], f['code'], f['severity'], f['confidence'], f['judge'], s['at'] + a, s['at'] + b + 1.0 / fps,
                       f['who'], f'{f["msg"]} [jugada {pl.id} t={f["pt0"]:.2f}-{f["pt1"]:.2f}]', s.get('id'), pl.id)
            # overlays que no siguen la jugada
            for o in s.get('ov3', []):
                ty = o.get('type')
                for key in ('player', 'src', 'dst', 'a', 'b'):
                    q = o.get(key)
                    if isinstance(q, str) and re.fullmatch(r'[OX]\d', q) and q not in pl.tracks:
                        vf('EDIT', 'E-OV-PLAYER', 'error', 'high', 'auto', s['at'] + o.get('from', 0), s['at'] + o.get('to', 0),
                           q, f'gráfico {ty} apunta a {q}, que no está en la jugada', s.get('id'), pl.id)
                if ty == 'passDash' and abs(o.get('t1', 1) - o.get('t0', 0)) < 0.05:
                    vf('TACT', 'T-ARROW-IDEA', 'info', 'low', 'coach', s['at'] + o.get('from', 0), s['at'] + o.get('to', 0),
                       f"{o.get('src')}->{o.get('dst')}", 'flecha de pase ilustrativa (opción, no un pase de la jugada)', s.get('id'), pl.id)
                elif ty == 'passDash':
                    ok = any(b['type'] == 'pass' and b.get('from') == o.get('src') and b.get('to') == o.get('dst')
                             and abs(b['t0'] - o.get('t0', b['t0'])) < 0.35 for b in pl.ball)
                    if not ok:
                        vf('TACT', 'T-ARROW-PASS', 'error', 'high', 'auto', s['at'] + o.get('from', 0), s['at'] + o.get('to', 0),
                           f"{o.get('src')}->{o.get('dst')}", 'la flecha de pase dibuja un pase que no ocurre en la jugada', s.get('id'), pl.id)
                if ty == 'route' and o.get('pts') and o.get('player') in pl.tracks:
                    tr = pl.tracks[o['player']]
                    p0 = remap(rm, o.get('from', 0))
                    p1 = min(pl.T, remap(rm, min(L, o.get('to', L))) + 3.0)
                    sample = [interp(tr, p0 + (p1 - p0) * u / 40.0) for u in range(41)]
                    best = None
                    for sx in (1, -1):
                        worst = max(min(math.dist((sx * q[0], q[1]), w) for w in sample) for q in o['pts'])
                        best = worst if best is None else min(best, worst)
                    moved = sum(math.dist(a_, b_) for a_, b_ in zip(sample, sample[1:]))
                    if best > TH['route_tol'] and moved < 1.0:
                        vf('TACT', 'T-ARROW-IDEA', 'info', 'low', 'coach', s['at'] + o.get('from', 0), s['at'] + o.get('to', 0),
                           o['player'], f'flecha ilustrativa: {o["player"]} no hace ese recorrido en pantalla (¿se entiende que es una opción?)', s.get('id'), pl.id)
                    elif best > TH['route_tol']:
                        vf('TACT', 'T-ARROW-ROUTE', 'warn', 'medium', 'auto', s['at'] + o.get('from', 0), s['at'] + o.get('to', 0),
                           o['player'], f'la flecha de ruta se separa {best:.1f} m del recorrido real de {o["player"]}', s.get('id'), pl.id)
                if ty == 'screen' and o.get('player') in pl.tracks:
                    q0, q1 = remap(rm, o.get('from', 0)), remap(rm, min(L, o.get('to', L)))
                    if not any(sp == o['player'] and a - 1.5 <= q1 and q0 <= b + 1.5 for sp, a, b in pl.screens):
                        vf('TACT', 'T-SCREEN-MARK', 'warn', 'medium', 'coach', s['at'] + o.get('from', 0), s['at'] + o.get('to', 0),
                           o['player'], f'marca de bloqueo sobre {o["player"]} sin acción de bloqueo en la jugada', s.get('id'), pl.id)
    # hallazgos de jugadas que nunca se ven: solo se cuentan
    hidden = sum(1 for k, fs in per_play.items() for f in fs if (k, f['code'], f['who'], f['pt0']) not in seen_play_issue)
    meta['hidden_play_findings'] = hidden

    # EDIT: huecos / solapes de planos
    for a, b in zip(shots, shots[1:]):
        if b['at'] - a['at'] < 1.0 / fps:
            vf('EDIT', 'E-SHOT-TINY', 'warn', 'high', 'auto', a['at'], b['at'], a.get('id'), 'plano de menos de un fotograma', a.get('id'))

    # SUBS: rótulos
    caps = sorted([o for o in learn if o.get('type') == 'caption'], key=lambda o: o['from'])
    for a, b in zip(caps, caps[1:]):
        if b['from'] < a['to'] - 0.05:
            vf('SUBS', 'S-CAP-OVERLAP', 'warn', 'high', 'auto', b['from'], a['to'], '-', f'dos rótulos a la vez: "{a.get("text", "")[:30]}" / "{b.get("text", "")[:30]}"')
    for c in caps:
        txt = c.get('text', '') if isinstance(c.get('text', ''), str) else ' '.join(c.get('text'))
        dur = c['to'] - c['from']
        nw = len([w for w in re.split(r'[\s·→/]+', txt) if w])
        need = nw / TH['cap_wps'] + 0.6
        if dur < need - 0.05:
            vf('SUBS', 'S-CAP-SHORT', 'warn', 'high', 'auto', c['from'], c['to'], '-', f'rótulo de {nw} palabras solo {dur:.2f} s (SYS-7 pide ≥ {need:.1f} s): "{txt[:40]}"')
        if len(txt) > TH['cap_chars']:
            vf('SUBS', 'S-CAP-LONG', 'info', 'high', 'auto', c['from'], c['to'], '-', f'rótulo de {len(txt)} caracteres (> {TH["cap_chars"]}): "{txt[:44]}"')
    # SUBS: voz (alineación TTS, no es STT: solo indicios)
    words = ep.get('words') or []
    norm = [re.sub(r"[^a-z0-9']", '', w.get('text', '').lower()) for w in words]
    for i in range(1, len(words)):
        if norm[i] and norm[i] == norm[i - 1] and not re.search(r'[.!?:;]$', words[i - 1].get('text', '').strip()) and words[i]['start'] - words[i - 1]['end'] < 0.8 and norm[i] not in ('that', 'very', 'no', 'one', 'two', 'three', 'four', 'five', 'had'):
            vf('SUBS', 'S-WORD-DUP', 'warn', 'medium', 'auto', words[i - 1]['start'], words[i]['end'], norm[i],
               f'palabra repetida "{words[i]["text"]}" (posible resto de empalme o duplicado)')
    seen = {}
    for i in range(len(words) - 3):
        g = ' '.join(norm[i:i + 4])
        if len(g) < 14:
            continue
        if g in seen and words[i]['start'] - words[seen[g]]['start'] < 12.0:
            vf('SUBS', 'S-PHRASE-DUP', 'warn', 'medium', 'coach', words[seen[g]]['start'], words[i + 3]['end'], g,
               f'la frase "{g}" se repite en menos de 12 s (¿la toma reinició el guion?)')
        seen[g] = i
    for a, b in zip(words, words[1:]):
        if b['start'] - a['end'] > TH['gap_words']:
            vf('SUBS', 'S-VOICE-GAP', 'info', 'high', 'auto', a['end'], b['start'], '-', f'{b["start"] - a["end"]:.1f} s sin voz')
    if words and end and words[-1]['end'] > end:
        vf('SUBS', 'S-VOICE-PAST-END', 'error', 'high', 'auto', end, words[-1]['end'], '-', 'la voz sigue después del final del vídeo')

    findings.sort(key=lambda f: (f['t0'], f['cat']))
    meta['unique'] = len({(f['code'], f['who'], f['play'], f['msg'].split(' [jugada')[-1]) for f in findings})
    meta['episode'] = episode or ep.get('id')
    return meta, findings


SEV = {'info': 0, 'warn': 1, 'error': 2}


def to_md(meta, fs, min_sev='info'):
    fs = [f for f in fs if SEV[f['severity']] >= SEV[min_sev]]
    uniq = len({(f['code'], f['who'], f['play'], f['msg'].split(' [jugada')[-1]) for f in fs})
    cnt = defaultdict(int)
    for f in fs:
        cnt[(f['cat'], f['severity'])] += 1
    L = [f"# QA automático E2A Learn: {meta['episode']}", '',
         f"Duración {mmss(meta['duration'])} · {meta['shots']} planos · {meta['plays']} jugadas · "
         f"{len(fs)} apariciones en pantalla ({uniq} problemas distintos: una repetición vuelve a mostrar el mismo) · "
         f"{meta['hidden_play_findings']} avisos en partes de jugada que no se ven (no listados).", '',
         '| Categoría | error | warn | info |', '|---|---|---|---|']
    for c in ('BALL', 'ANIM', 'TACT', 'EDIT', 'SUBS'):
        L.append(f"| {c} | {cnt[(c, 'error')]} | {cnt[(c, 'warn')]} | {cnt[(c, 'info')]} |")
    L += ['', '`judge`: **auto** = el detector basta · **coach** = necesita criterio de entrenador (puede ser un error enseñado). '
          'Confianza baja = no modificar la jugada solo por esto.', '',
          'No cubierto aquí (motor 3D): piernas/pies (leg_audit33.mts), sujeción del balón (ballgrip_audit.mts), '
          'contacto 3D balón-cuerpo (ball_contact_audit.mts), altura de pases (pass_apex_audit.mts), audio real.', '',
          '| Tiempo máster | Cat | Código | Sev | Conf | Juez | Quién | Plano | Detalle |', '|---|---|---|---|---|---|---|---|---|']
    for f in fs:
        L.append(f"| {mmss(f['t0'])}–{mmss(f['t1'])} | {f['cat']} | {f['code']} | {f['severity']} | {f['confidence']} | {f['judge']} | "
                 f"{f['who']} | {f['shot']} | {f['msg'].replace('|', '/')} |")
    return '\n'.join(L) + '\n'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('props')
    ap.add_argument('--md')
    ap.add_argument('--json')
    ap.add_argument('--episode')
    ap.add_argument('--min-sev', default='info', choices=list(SEV))
    a = ap.parse_args()
    props = json.load(open(a.props))
    meta, fs = scan(props, a.episode)
    if a.json:
        json.dump(dict(meta=meta, findings=fs, thresholds=TH), open(a.json, 'w'), indent=1, ensure_ascii=False)
    md = to_md(meta, fs, a.min_sev)
    if a.md:
        open(a.md, 'w').write(md)
    else:
        sys.stdout.write(md)
    bad = [f for f in fs if f['severity'] == 'error' and f['confidence'] == 'high']
    print(f"[learn_qa] {meta['episode']}: {len(fs)} hallazgos, {len(bad)} error/high", file=sys.stderr)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
