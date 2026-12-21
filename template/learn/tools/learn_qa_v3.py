#!/usr/bin/env python3
"""E2A Learn QA scanner V3 detectors (V004, 20 Dec 2026). DETECTS, NEVER EDITS.

Imported by learn_qa.scan(); every detector here is pure (props data in, findings out) and documented in
QA_SCANNER.md (section V3). Play detectors work in PLAY time (learn_qa maps them to master time through each shot's
remap, so only what is on screen is reported). Episode detectors work in MASTER time.

Basketball  B-TRAVEL · B-DOUBLE-DRIBBLE · B-POSS-JUMP · B-DRIBBLE-INCONS · B-RECEIVE · B-FLOAT · B-SHOT-RUN
            A-MOVING-SCREEN (screener velocity at contact) · T-DRIVE-HELP (nobody between ball and rim on a drive)
Animation   A-FOOT-SLIDE (2D creep proxy, low confidence) · E-REPEAT-PLAY (same animation reused for a different idea)
Audiovisual S-SPLICE · S-SILENCE · S-SUB-DESYNC · S-OFFSCREEN · S-CONTRAST · S-END-MISSING / S-END-CUT
Context     taught-mistake windows (verdict 'mistake' items, mistake play ids) downgrade coach-only tactical items.
"""
import math, os, re

import learn_qa as Q

TH3 = dict(
    # ---- basketball (FIBA art. 25 travel, 24 dribble; QUALITY_RULES.md rule 11 = the kits' own limits)
    travel_catch=1.2,       # m with the ball in the hands after a catch in motion before a pass/shot (rule 11)
    travel_gather=1.9,      # m after the dribble ends (gather) or before the first dribble (rule 11)
    travel_tol=0.25,        # m tolerance on top (body-centre track, not feet)
    travel_moving=2.0,      # m/s: "catch in motion" (below = set catch, pivot rule)
    pivot_drift=0.9,        # m: set holder (catch < 0.5 m/s) drifting before pass/dribble = pivot foot moved
    layup_steps=3.4,        # m from gather (last dribble/catch) to the layup take-off: gather + 2 steps
    dd_pickup=0.15,         # s with the ball held (no dribble) between two dribbles = a pick-up, not a pocket
    run_hold=3.0,           # m/s holding the ball without dribbling, sustained 0.4 s (short but fast carry)
    run_hold_min=0.4,
    drib_fast=7.0,          # m/s dribbling (faster than an elite dribble sprint), sustained 0.3 s
    catch_sprint=6.5,       # m/s receiver speed at the catch (catch at full sprint)
    handoff_gap=1.5,        # m between passer at t0 and receiver at t1 on a handoff
    reb_slow=1.2,           # m/s horizontal: rebound flight that floats (> 3 m); a rebound is mostly vertical (1-1.6 s is normal)
    reb_fast=14.0,
    shot_run=4.0,           # m/s shooter speed at a jump-shot release
    # ---- screens / animation
    screen_move=1.2,        # m/s screener speed after the set (moving screen) -> warn
    screen_move_info=0.8,   # m/s -> info
    screen_settle=0.12,     # s after the screen action starts before the screener must be set
    creep_lo=0.12, creep_hi=0.5, creep_min=0.8, creep_disp=0.25,   # m/s, m/s, s, m (feet may slide in 3D)
    repeat_dev=0.08,        # m: two different plays with the same tracks (max deviation)
    repeat_cover=0.8,       # share of the shown window that must be identical
    # ---- defence
    drive_rim=4.0,          # m: driver this close to the rim
    drive_corridor=1.3,     # m from the ball-rim segment
    drive_min=0.4,          # s with nobody between ball and rim
    # ---- audiovisual
    splice_tiny=0.035,      # s: word shorter than this next to a gap = stranded at a splice
    splice_tiny_gap=0.45,   # s gap next to the tiny word
    splice_mid_gap=1.2,     # s gap INSIDE a sentence (no punctuation before it)
    silence_info=2.9,       # s without voice (CLAUDE.md visual standard: no silence > ~2.9 s)
    silence_warn=6.0,
    desync=1.6,             # s: a caption may appear at most this long BEFORE the spoken words it quotes (spoiler)
    desync_search=20.0,     # s: only the narration this close to the caption is searched (farther = a paraphrase elsewhere)
    desync_late=3.5,        # s: ... and at most this long AFTER them (Learn captions reinforce the phrase just said)
    safe_title=96,          # px: 5 % title-safe margin of 1920 (centred texts)
    safe_action=48,         # px: 2.5 % action-safe margin (edge-anchored texts)
    wcag_large=3.0, wcag_normal=4.5,
    end_min=3.0,            # s: the outro card must last at least this
    end_margin=0.3,         # s: the last word must end this long before the end of the video
)

NAVY = (11, 28, 61)
TONES = {'gold': (201, 162, 77), 'white': (255, 255, 255), 'red': (229, 72, 58)}
WORST_BG = [(255, 255, 255), (200, 162, 122), (0, 0, 0)]   # court lines/glare, wood floor, dark vignette

MISTAKE_PLAY = re.compile(r'(^|[-_])(m\d*|bad|mistake|wrong|err\d*)([-_]|$)', re.I)


def F(cat, code, sev, conf, judge, t0, t1, who, msg):
    return Q.F(cat, code, sev, conf, judge, t0, t1, who, msg)


def path_len(tr, t0, t1, step=0.04):
    if t1 <= t0:
        return 0.0
    L, last, t = 0.0, Q.interp(tr, t0), t0
    while t < t1 - 1e-9:
        t = min(t1, t + step)
        q = Q.interp(tr, t)
        L += math.dist(last, q)
        last = q
    return L


def speed(pl, p, t):
    if p not in pl.V:
        return 0.0
    return math.hypot(*pl.V[p][pl.idx(t)])


def in_court(q):
    return abs(q[0]) <= Q.COURT_HALF_W and 0.0 <= q[1] <= Q.COURT_L


# ====================================================================== basketball (play time)
def check_rules(pl):
    out, segs = [], pl.ball
    # ---- B-DOUBLE-DRIBBLE: dribble -> pick-up (held >= dd_pickup) -> dribble, same player, nothing in between
    for i in range(len(segs) - 2):
        a, b = segs[i], segs[i + 1]
        if not (a['type'] == 'hold' and a.get('dribble') and a['to'] - a['from'] >= 0.1 and b['type'] == 'hold' and not b.get('dribble')):
            continue
        if a.get('player') != b.get('player'):
            continue
        held = b['to'] - b['from']
        j = i + 2
        while j < len(segs) and segs[j]['type'] == 'hold' and not segs[j].get('dribble') and segs[j].get('player') == a.get('player'):
            held += segs[j]['to'] - segs[j]['from']
            j += 1
        if j < len(segs) and segs[j]['type'] == 'hold' and segs[j].get('dribble') and segs[j].get('player') == a.get('player') \
                and held >= TH3['dd_pickup']:
            out.append(F('BALL', 'B-DOUBLE-DRIBBLE', 'error', 'high', 'auto', b['from'], segs[j]['from'] + 0.2, a['player'],
                         f"{a['player']} bota, sujeta el balón {held:.2f} s y vuelve a botar (dobles: FIBA art. 24)"))
    # ---- B-POSS-JUMP: the ball changes owner with no pass / shot / rebound in between
    for a, b in zip(segs, segs[1:]):
        if a['type'] in ('hold',) and b['type'] in ('hold', 'shot', 'layup') and a.get('player') != b.get('player'):
            t = pl.seg_t(b)[0]
            steal = any(k.startswith(('steal', 'strip', 'deflect', 'tip', 'loose', 'jump')) and isinstance(v, (int, float))
                        and abs(v - t) < 0.6 for k, v in pl.marks.items())
            if steal:
                out.append(F('BALL', 'B-POSS-JUMP', 'info', 'medium', 'coach', t - 0.2, t + 0.2, f"{a.get('player')}->{b.get('player')}",
                             'el balón cambia de dueño sin pase, junto a una marca de robo/desvío (comprobar que se ve el robo)'))
            else:
                out.append(F('BALL', 'B-POSS-JUMP', 'error', 'high', 'auto', t - 0.2, t + 0.2, f"{a.get('player')}->{b.get('player')}",
                             f"el balón salta de {a.get('player')} a {b.get('player')} sin pase, tiro ni rebote"))
        if a['type'] == 'shot' and not a.get('make') and b['type'] == 'hold':
            out.append(F('BALL', 'B-POSS-JUMP', 'warn', 'medium', 'auto', a['t1'], b['from'] + 0.2, b.get('player'),
                         'tiro fallado y el balón aparece en manos de un jugador sin segmento de rebote'))
    # ---- travel / carry refinements (B-CARRY in learn_qa covers > 2.2 m; here the rule-11 limits below that)
    for i, b in enumerate(segs):
        if b['type'] != 'hold' or b.get('dribble'):
            continue
        p = b.get('player')
        if p not in pl.tracks:
            continue
        prev = segs[i - 1] if i else None
        nxt = segs[i + 1] if i + 1 < len(segs) else None
        t0, t1 = b['from'], b['to']
        # skip inbounders out of bounds (FIBA art. 17) and the pocket/present micro holds
        if not in_court(Q.interp(pl.tracks[p], t0)) and not in_court(Q.interp(pl.tracks[p], t1)):
            continue
        after_dribble = prev is not None and prev['type'] == 'hold' and prev.get('dribble') and prev.get('player') == p
        caught = prev is not None and prev['type'] in ('pass', 'reb')
        nxt_drib = nxt is not None and nxt['type'] == 'hold' and nxt.get('dribble') and nxt.get('player') == p
        # chain consecutive no-dribble holds of the same player (pocket + hold)
        j = i + 1
        while nxt is not None and nxt['type'] == 'hold' and not nxt.get('dribble') and nxt.get('player') == p:
            t1 = nxt['to']
            j += 1
            nxt = segs[j] if j < len(segs) else None
            nxt_drib = nxt is not None and nxt['type'] == 'hold' and nxt.get('dribble') and nxt.get('player') == p
        if prev is not None and prev['type'] == 'hold' and not prev.get('dribble') and prev.get('player') == p:
            continue   # already handled as part of the chain that started earlier
        if nxt is not None and nxt['type'] == 'layup':
            gather = t0
            take_off = nxt['t0']
            L = path_len(pl.tracks[p], gather, take_off)
            if L > TH3['layup_steps']:
                out.append(F('BALL', 'B-TRAVEL', 'warn', 'medium', 'coach', gather, take_off, p,
                             f'{p} recorre {L:.1f} m desde la recogida hasta el despegue de la bandeja (recogida + 2 pasos ≈ {TH3["layup_steps"]} m)'))
            continue
        L = path_len(pl.tracks[p], t0, t1)
        v_in = speed(pl, p, t0)
        if caught and v_in >= TH3['travel_moving'] and not nxt_drib:
            lim, why = TH3['travel_catch'], 'tras recibir en carrera, antes de pasar o tirar'
        elif after_dribble or nxt_drib:
            lim, why = TH3['travel_gather'], 'tras recoger el bote' if after_dribble else 'antes del primer bote'
        elif v_in < 0.5:
            lim, why = TH3['pivot_drift'], 'recibe parado y se desplaza (pie de pivote)'
        else:
            lim, why = TH3['travel_gather'], 'con el balón en las manos'
        if lim + TH3['travel_tol'] < L <= Q.TH['carry']:
            out.append(F('BALL', 'B-TRAVEL', 'warn', 'medium', 'coach', t0, t1, p,
                         f'{p} se desplaza {L:.1f} m sin botar {why} (límite {lim} m: posibles pasos)'))
        # B-DRIBBLE-INCONS (a): short but fast carry (running with the ball in the hands)
        spd = [speed(pl, p, t) for t in pl.ts if t0 <= t <= t1]
        tt = [t for t in pl.ts if t0 <= t <= t1]
        if L <= Q.TH['carry'] and len(tt) > 2:
            rr = Q.runs([s > TH3['run_hold'] for s in spd], tt, TH3['run_hold_min'])
            for a_, b_, i_, j_ in rr:
                out.append(F('BALL', 'B-DRIBBLE-INCONS', 'warn', 'medium', 'auto', a_, b_, p,
                             f'{p} corre a {max(spd[i_:j_ + 1]):.1f} m/s con el balón en las manos sin botar (falta el bote o sobra velocidad)'))
    # ---- B-DRIBBLE-INCONS (b): dribbling faster than a human sprint
    for b in segs:
        if b['type'] == 'hold' and b.get('dribble') and b.get('player') in pl.V:
            p = b['player']
            tt = [t for t in pl.ts if b['from'] <= t <= b['to']]
            spd = [speed(pl, p, t) for t in tt]
            for a_, b_, i_, j_ in Q.runs([s > TH3['drib_fast'] for s in spd], tt, 0.3):
                out.append(F('BALL', 'B-DRIBBLE-INCONS', 'warn', 'medium', 'auto', a_, b_, p,
                             f'{p} bota a {max(spd[i_:j_ + 1]):.1f} m/s (más rápido que un sprint botando)'))
    # ---- B-RECEIVE: impossible receptions
    for b in segs:
        if b['type'] != 'pass':
            continue
        s, r = b.get('from'), b.get('to')
        if r not in pl.tracks or s not in pl.tracks:
            continue
        v = speed(pl, r, b['t1'])
        if v > TH3['catch_sprint'] and not b.get('intercept'):
            out.append(F('BALL', 'B-RECEIVE', 'warn', 'medium', 'auto', b['t1'] - 0.2, b['t1'] + 0.2, r,
                         f'{r} recibe a {v:.1f} m/s (recepción a sprint completo: el balón puede no llegar a las manos)'))
        if b.get('style') == 'handoff':
            gap = math.dist(Q.interp(pl.tracks[s], b['t0']), Q.interp(pl.tracks[r], b['t1']))
            if gap > TH3['handoff_gap']:
                out.append(F('BALL', 'B-RECEIVE', 'error', 'high', 'auto', b['t0'], b['t1'], f'{s}->{r}',
                             f'mano a mano con {gap:.1f} m entre el que entrega y el que recibe (el balón vuela: no es una entrega)'))
    # ---- B-FLOAT: rebound flights, owners without a track
    for b in segs:
        p = b.get('player')
        if b['type'] in ('hold', 'shot', 'layup', 'reb') and p and p not in pl.tracks:
            t0, t1 = pl.seg_t(b)
            out.append(F('BALL', 'B-FLOAT', 'error', 'high', 'auto', t0, t1, p, f'el balón pertenece a {p}, que no está en la jugada (balón flotando)'))
        if b['type'] == 'reb' and p in pl.tracks:
            d = math.dist(Q.RIM, Q.interp(pl.tracks[p], b['t1']))
            fl = max(1e-3, b['t1'] - b['t0'])
            if d > 3 and d / fl < TH3['reb_slow']:
                out.append(F('BALL', 'B-FLOAT', 'warn', 'medium', 'auto', b['t0'], b['t1'], p,
                             f'rebote de {d:.1f} m en {fl:.2f} s ({d / fl:.1f} m/s): el balón flota'))
            if d / fl > TH3['reb_fast']:
                out.append(F('BALL', 'B-FLOAT', 'warn', 'medium', 'auto', b['t0'], b['t1'], p,
                             f'rebote de {d:.1f} m en {fl:.2f} s ({d / fl:.1f} m/s): demasiado rápido'))
    # ---- B-SHOT-RUN: jump shot released at a sprint
    for b in segs:
        if b['type'] == 'shot' and b.get('player') in pl.V:
            p = b['player']
            v = speed(pl, p, b['t0'])
            if v > TH3['shot_run'] and math.dist(Q.interp(pl.tracks[p], b['t0']), Q.RIM) > 2.5:
                out.append(F('BALL', 'B-SHOT-RUN', 'warn', 'medium', 'auto', b['t0'] - 0.3, b['t0'], p,
                             f'{p} suelta un tiro en suspensión corriendo a {v:.1f} m/s (sin parada previa)'))
    return out


def screen_actions(pl):
    """(screener, from, to, target) of the 'screen' actions of the play (the set screens, not 'bump' contacts)."""
    out = []
    for pid, acts in pl.d.get('actions', {}).items():
        for a in acts:
            if a.get('type') == 'screen':
                out.append((pid, float(a.get('from', 0)), float(a.get('to', 0)), a.get('face')))
    return out


def check_screens(pl):
    out = []
    for p, a, b, tgt in screen_actions(pl):
        if p not in pl.V or b - a < 0.2:
            continue
        t_hit = None
        for k, v in pl.marks.items():
            if isinstance(v, (int, float)) and k.endswith('_hit') and a - 0.1 <= v <= b + 0.1:
                t_hit = v if t_hit is None else min(t_hit, v)
        lo = a + TH3['screen_settle']
        hi = min(b, (t_hit + 0.25) if t_hit is not None else a + 0.6)
        tt = [t for t in pl.ts if lo <= t <= hi]
        if len(tt) < 3:
            continue
        spd = [speed(pl, p, t) for t in tt]
        vmax = max(spd)
        if vmax > TH3['screen_move']:
            out.append(F('ANIM', 'A-MOVING-SCREEN', 'warn', 'medium', 'coach', lo, hi, p,
                         f'{p} se mueve a {vmax:.1f} m/s durante su bloqueo a {tgt or "?"} (bloqueo ilegal en movimiento; o el contacto llega antes de asentarse)'))
        elif vmax > TH3['screen_move_info']:
            out.append(F('ANIM', 'A-MOVING-SCREEN', 'info', 'low', 'coach', lo, hi, p,
                         f'{p} todavía se mueve a {vmax:.1f} m/s al bloquear a {tgt or "?"} (límite)'))
    return out


def check_anim3(pl):
    out = []
    ts = pl.ts
    for p, xs in pl.P.items():
        spd = [math.hypot(*v) for v in pl.V[p]]
        fl = [TH3['creep_lo'] < s < TH3['creep_hi'] for s in spd]
        for a, b, i, j in Q.runs(fl, ts, TH3['creep_min']):
            disp = math.dist(xs[i], xs[j])
            if disp >= TH3['creep_disp']:
                out.append(F('ANIM', 'A-FOOT-SLIDE', 'info', 'low', 'auto', a, b, p,
                             f'{p} se desliza {disp:.2f} m a {sum(spd[i:j + 1]) / (j - i + 1):.2f} m/s durante {b - a:.1f} s '
                             '(por debajo del umbral de paso: en 3D los pies pueden patinar; confirmar con leg_audit33)'))
    return out


def check_drive_help(pl):
    """T-DRIVE-HELP: a dribbler attacking the rim (inside drive_rim m) with no defender between ball and rim."""
    out = []
    if not pl.X:
        return out
    for b in pl.ball:
        if b['type'] != 'hold' or not b.get('dribble') or b.get('player') not in pl.P:
            continue
        p = b['player']
        tt, fl = [], []
        for k, t in enumerate(pl.ts):
            if not (b['from'] <= t <= b['to']):
                continue
            bx, by = pl.P[p][k]
            d_rim = math.dist((bx, by), Q.RIM)
            vx, vy = pl.V[p][k]
            toward = (Q.RIM[0] - bx) * vx + (Q.RIM[1] - by) * vy > 0 and math.hypot(vx, vy) > 1.5
            if d_rim > TH3['drive_rim'] or not toward or by > 14:
                tt.append(t)
                fl.append(False)
                continue
            ok = False
            for x in pl.X:
                if x not in pl.P:
                    continue
                qx, qy = pl.P[x][k]
                # projection on the ball->rim segment
                sx, sy = Q.RIM[0] - bx, Q.RIM[1] - by
                L2 = sx * sx + sy * sy or 1e-9
                u = ((qx - bx) * sx + (qy - by) * sy) / L2
                if -0.15 <= u <= 1.15:
                    px, py = bx + u * sx, by + u * sy
                    if math.dist((qx, qy), (px, py)) <= TH3['drive_corridor']:
                        ok = True
                        break
            tt.append(t)
            fl.append(not ok)
        for a, b_, i, j in Q.runs(fl, tt, TH3['drive_min']):
            out.append(F('TACT', 'T-DRIVE-HELP', 'info', 'medium', 'coach', a, b_, p,
                         f'{p} ataca el aro botando y ningún defensor está entre el balón y el aro durante {b_ - a:.1f} s '
                         '(¿falta la ayuda o es el error que se enseña?)'))
    return out


def check_play(pl):
    return check_rules(pl) + check_screens(pl) + check_anim3(pl) + check_drive_help(pl)


# ====================================================================== episode level (master time)
def mistake_windows(props):
    return [(o['from'], o['to']) for o in props.get('learn', []) if o.get('type') == 'verdict' and o.get('kind') == 'mistake']


def is_taught(f, wins):
    if f.get('play') and f['play'] != '-' and MISTAKE_PLAY.search(str(f['play'])):
        return True
    return any(f['t0'] < b and f['t1'] > a for a, b in wins)


TAUGHT_DOWNGRADE = {'T-PAINT', 'T-CLOSE', 'T-CORNERS', 'T-BALLGUARD', 'T-DRIVE-HELP', 'A-OOB', 'A-MOVING-SCREEN'}


def apply_taught(props, findings):
    """A coach-judged tactical item inside a taught mistake (verdict MISTAKE window or a mistake play id) is the lesson,
    not an error: info + note. Rule violations (3 seconds, travel, double dribble...) keep their severity with a note."""
    wins = mistake_windows(props)
    for f in findings:
        if not is_taught(f, wins):
            continue
        f['taught'] = True
        if f['code'] in TAUGHT_DOWNGRADE and f['severity'] != 'info':
            f['severity'], f['confidence'] = 'info', 'low'
            f['msg'] += ' · dentro de un error que se enseña (MISTAKE): es la lección, no un fallo'
        elif f['cat'] in ('TACT', 'BALL') and f['severity'] != 'info' and '· dentro de un error' not in f['msg']:
            f['msg'] += ' · ojo: dentro de un error que se enseña (MISTAKE); confirmar que este fallo es el que se quiere mostrar'


# ---------------------------------------------------------------- E-REPEAT-PLAY
def shown_windows(shots, end, fps):
    out = []
    for si, s in enumerate(shots):
        s_end = shots[si + 1]['at'] if si + 1 < len(shots) else end
        L = s_end - s['at']
        if L <= 0 or not s.get('play'):
            continue
        rm = s.get('remap') or [[0, 0], [L, L]]
        pts = [Q.remap(rm, i / fps) for i in range(max(1, int(L * fps)))]
        out.append((s, s_end, min(pts), max(pts)))
    return out


def check_repeat(props, plays, shots, end, fps, vf):
    win = mistake_windows(props)
    corr = [(o['from'], o['to']) for o in props.get('learn', []) if o.get('type') == 'verdict' and o.get('kind') == 'correct']
    kind = lambda t: 'mistake' if any(a <= t <= b for a, b in win) else ('correct' if any(a <= t <= b for a, b in corr) else None)
    sw = shown_windows(shots, end, fps)
    keys = sorted(plays)
    reported = set()
    for i, ka in enumerate(keys):
        for kb in keys[i + 1:]:
            A, B = plays[ka], plays[kb]
            common = [p for p in A.tracks if p in B.tracks]
            if len(common) < 4:
                continue
            for s, s_end, lo, hi in [w for w in sw if w[0]['play'] in (ka, kb)]:
                if hi - lo < 1.0:
                    continue
                n = 20
                same = 0
                for u in range(n + 1):
                    t = lo + (hi - lo) * u / n
                    dev = max(math.dist(Q.interp(A.tracks[p], t), Q.interp(B.tracks[p], t)) for p in common)
                    same += dev <= TH3['repeat_dev']
                if same / (n + 1) < TH3['repeat_cover']:
                    continue
                other = kb if s['play'] == ka else ka
                # is the other play shown over the same window somewhere else, under a different verdict?
                for s2, e2, lo2, hi2 in [w for w in sw if w[0]['play'] == other]:
                    if min(hi, hi2) - max(lo, lo2) < 0.8 * (hi - lo):
                        continue
                    k1, k2 = kind(s['at'] + 0.5), kind(s2['at'] + 0.5)
                    key = tuple(sorted((s['id'], s2['id'])))
                    if key in reported:
                        continue
                    reported.add(key)
                    if k1 and k2 and k1 != k2:
                        vf('EDIT', 'E-REPEAT-PLAY', 'warn', 'high', 'auto', s['at'], s_end, f'{ka}={kb}',
                           f'el mismo movimiento ({ka} y {kb} idénticas en t={lo:.1f}-{hi:.1f}) se enseña como {k1} y como {k2} '
                           f'(planos {s["id"]} y {s2["id"]} a {Q.mmss(s2["at"])})', s.get('id'), s['play'])
                    else:
                        vf('EDIT', 'E-REPEAT-PLAY', 'info', 'medium', 'coach', s['at'], s_end, f'{ka}={kb}',
                           f'{ka} y {kb} son la misma animación en t={lo:.1f}-{hi:.1f} (planos {s["id"]} y {s2["id"]}): '
                           'reutilización; comprobar que la narración no describe cosas distintas', s.get('id'), s['play'])


# ---------------------------------------------------------------- audio proxies from the word alignment
END_PUNCT = re.compile(r'[.!?:;…]["\')\]]?$')


def check_words(props, end, vf):
    words = props['episode'].get('words') or []
    for i, w in enumerate(words):
        d = w['end'] - w['start']
        gp = w['start'] - words[i - 1]['end'] if i else 0.0
        gn = words[i + 1]['start'] - w['end'] if i + 1 < len(words) else 0.0
        # a short sentence-initial word after a sentence pause is a normal TTS alignment artefact ("The" = 10 ms):
        # only a tiny word next to a gap INSIDE a sentence is a splice indicator
        mid_p = i and gp > TH3['splice_tiny_gap'] and not END_PUNCT.search(words[i - 1].get('text', '').strip())
        mid_n = i + 1 < len(words) and gn > TH3['splice_tiny_gap'] and not END_PUNCT.search(w.get('text', '').strip())
        if d < TH3['splice_tiny'] and (mid_p or mid_n):
            vf('SUBS', 'S-SPLICE', 'warn', 'low', 'audio', w['start'] - 0.2, w['end'] + 0.2, w.get('text', ''),
               f'palabra de {d * 1000:.0f} ms ("{w.get("text", "")}") junto a un hueco de {max(gp, gn):.1f} s: posible resto de empalme (escuchar)')
        if i and w['start'] < words[i - 1]['end'] - 0.03:
            # V005: two display words with the SAME aligned span are one aligned token split for display
            # ("pick-and-roll" -> pick / and / roll; "D-five" -> D / five): not a splice -> info, never dropped
            same = abs(w['start'] - words[i - 1]['start']) < 0.002 and abs(w['end'] - words[i - 1]['end']) < 0.002
            vf('SUBS', 'S-SPLICE', 'info' if same else 'warn', 'low' if same else 'medium', 'audio', words[i - 1]['start'], w['end'],
               w.get('text', ''),
               f'"{words[i - 1].get("text", "")}" y "{w.get("text", "")}" comparten el mismo tramo alineado (una palabra compuesta '
               f'partida para el rótulo, no un empalme)' if same else
               f'"{words[i - 1].get("text", "")}" y "{w.get("text", "")}" se solapan {words[i - 1]["end"] - w["start"]:.2f} s en la alineación (posible empalme)')
        if i and gp > TH3['splice_mid_gap'] and not END_PUNCT.search(words[i - 1].get('text', '').strip()) \
                and not words[i - 1].get('text', '').strip().endswith(','):
            vf('SUBS', 'S-SPLICE', 'warn', 'medium', 'audio', words[i - 1]['end'], w['start'], '-',
               f'hueco de {gp:.1f} s en mitad de una frase ("{words[i - 1].get("text", "")} … {w.get("text", "")}"): corte o pausa insertada (escuchar)')
        if i and gp > TH3['silence_info']:
            sev = 'warn' if gp > TH3['silence_warn'] else 'info'
            vf('SUBS', 'S-SILENCE', sev, 'high', 'audio', words[i - 1]['end'], w['start'], '-',
               f'{gp:.1f} s sin voz (estándar visual: sin silencios > {TH3["silence_info"]} s; ¿hay música o una pausa explicativa?)')


STOP = set('the a an and or of to in on at is it its his her he she they we you your our with for from by as be are was this that '
           'then than there their them one two three four five not no but if so out up down into over off all just only when what'.split())


def _norm(s):
    return re.sub(r"[^a-z0-9']", '', s.lower())


def check_desync(props, vf):
    words = props['episode'].get('words') or []
    if not words:
        return
    nw = [_norm(w.get('text', '')) for w in words]
    for c in props.get('learn', []):
        if c.get('type') != 'caption':
            continue
        txt = c.get('text', '') if isinstance(c.get('text', ''), str) else ' '.join(c['text'])
        toks = [_norm(t) for t in re.split(r'[\s·→/:,.!?\-]+', txt)]
        keys = [t for t in toks if len(t) >= 4 and t not in STOP]
        if not keys:
            continue
        hits = {}
        for k in keys:
            hits[k] = [words[i]['start'] for i, x in enumerate(nw) if x == k]
        spoken = [k for k in keys if hits[k]]
        if len(spoken) < max(1, (len(keys) + 1) // 2):
            continue   # the caption paraphrases (not a quote of the narration): nothing to sync
        # the spoken phrase = the densest cluster of quoted words (within 6 s), the one closest to the caption on ties
        allh = sorted((t, k) for k in spoken for t in hits[k] if c['from'] - TH3['desync_search'] <= t <= c['to'] + TH3['desync_search'])
        if not allh:
            continue
        best = None
        for t, _ in allh:
            ks = {k for tt, k in allh if t <= tt <= t + 6.0}
            ts_ = [tt for tt, k in allh if t <= tt <= t + 6.0]
            score = (len(ks), -abs(t - c['from']))
            if best is None or score > best[0]:
                best = (score, min(ts_), max(ts_), ks)
        (nk, _), w0, w1, ks = best
        if nk < min(2, len(spoken)):
            continue
        late = c['from'] - w1          # caption appears after the phrase is over
        early = w0 - c['to']           # caption is gone before the phrase starts
        if late > TH3['desync_late'] or early > TH3['desync']:
            off, side = (late, 'después de que la voz termine') if late > 0 else (early, 'antes de que la voz empiece')
            vf('SUBS', 'S-SUB-DESYNC', 'warn', 'medium', 'auto', c['from'], c['to'], ','.join(sorted(ks))[:30],
               f'el rótulo "{txt[:36]}" se ve {off:.1f} s {side} a decir "{" ".join(sorted(ks))[:40]}" '
               f'(tolerancia {TH3["desync_late"]} s después / {TH3["desync"]} s antes)')


# ---------------------------------------------------------------- text geometry and contrast
_FONTS = {}
HERE = os.path.dirname(os.path.abspath(__file__))
FONT_PATHS = {
    'anton': [os.path.join(HERE, '..', '..', '..', 'tools', 'fonts', 'anton.ttf')],
    'inter': [os.environ.get('E2A_INTER_FONT', ''), os.path.join(HERE, '..', '..', 'public', 'inter.woff2'),
              '/home/user/e2a-tiktok-media/template/public/inter.woff2'],
}
APPROX_EM = {'anton': 0.47, 'inter': 0.66}   # average upper-case advance per em when the font file is missing


def text_width(text, family, px, spacing=0.0, bold=False, upper=False):
    """Rendered width in px. Uses the real font with Pillow when available (anton.ttf is in the repo), else an
    average-advance estimate (documented in QA_SCANNER.md, ±8 %)."""
    if upper:
        text = text.upper()
    key = (family, px)
    if key not in _FONTS:
        _FONTS[key] = None
        try:
            from PIL import ImageFont
            for p in FONT_PATHS[family]:
                if p and os.path.exists(p):
                    _FONTS[key] = ImageFont.truetype(p, px)
                    break
        except Exception:
            _FONTS[key] = None
    f = _FONTS[key]
    w = f.getlength(text) if f is not None else len(text) * px * APPROX_EM[family]
    if bold and family == 'inter':
        w *= 1.07   # the variable font file measures at its default weight
    return w + spacing * len(text)


# E2ALearn.tsx geometry (bottom caption, sub line, badge, verdict, tag). anchor: center | left:x | right:x
TEXT_SPECS = {
    'caption': dict(family='anton', px=46, spacing=2, pad=68, anchor='center'),
    'caption.sub': dict(family='inter', px=22, spacing=4, pad=68, bold=True, upper=True, anchor='center'),
    'badge': dict(family='inter', px=22, spacing=5, pad=80, bold=True, anchor='right:64'),
    'verdict': dict(family='anton', px=76, spacing=3, pad=104 + 72, anchor='center'),
    'verdict.small': dict(family='anton', px=30, spacing=2, pad=60, anchor='right:64'),
    'tag': dict(family='inter', px=22, spacing=4, pad=44 + 70, bold=True, upper=True, anchor='left:64'),
    'name': dict(family='anton', px=112, spacing=3, pad=0, anchor='left:64'),
    'summary.item': dict(family='anton', px=54, spacing=1.5, pad=64 + 28, anchor='left:150', box=1100),
}


def text_box(kind, text):
    sp = TEXT_SPECS[kind]
    w = text_width(text, sp['family'], sp['px'], sp.get('spacing', 0), sp.get('bold', False), sp.get('upper', False)) + sp.get('pad', 0)
    a = sp['anchor']
    if a == 'center':
        x0 = (1920 - w) / 2
    elif a.startswith('left:'):
        x0 = float(a[5:])
    else:
        x0 = 1920 - float(a[6:]) - w
    return x0, x0 + w, w


def check_offscreen(props, vf):
    for o in props.get('learn', []):
        ty = o.get('type')
        items = []
        if ty == 'caption':
            items.append(('caption', o.get('text', '')))
            if o.get('sub'):
                items.append(('caption.sub', o['sub']))
        elif ty == 'badge':
            items.append(('badge', o.get('text', '')))
        elif ty == 'verdict':
            items += [('verdict', o.get('label', '')), ('verdict.small', o.get('label', ''))]
        elif ty == 'tag':
            items.append(('tag', o.get('title', '')))
        elif ty == 'name':
            items.append(('name', o.get('text', '')))
        elif ty == 'summary':
            items += [('summary.item', it.get('text', '')) for it in o.get('items', [])]
        for kind, txt in items:
            if not isinstance(txt, str) or not txt:
                continue
            x0, x1, w = text_box(kind, txt)
            box = TEXT_SPECS[kind].get('box')
            if x0 < 0 or x1 > 1920 or x0 < TH3['safe_action'] or x1 > 1920 - TH3['safe_action']:
                vf('SUBS', 'S-OFFSCREEN', 'warn', 'medium', 'auto', o['from'], o['to'], kind,
                   f'{kind} "{txt[:40]}" mide ≈{w:.0f} px y se sale de la zona segura de acción (x {x0:.0f}–{x1:.0f} de 1920)')
            elif kind in ('caption', 'caption.sub', 'verdict') and (x0 < TH3['safe_title'] or x1 > 1920 - TH3['safe_title']):
                vf('SUBS', 'S-OFFSCREEN', 'info', 'medium', 'auto', o['from'], o['to'], kind,
                   f'{kind} "{txt[:40]}" ≈{w:.0f} px: fuera de la zona segura de título (5 %)')
            elif box and w > box:
                vf('SUBS', 'S-OFFSCREEN', 'info', 'medium', 'auto', o['from'], o['to'], kind,
                   f'{kind} "{txt[:40]}" ≈{w:.0f} px no cabe en su caja de {box} px (salta de línea o se monta)')


def _lin(c):
    c = c / 255.0
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    r, g, b = (_lin(v) for v in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    a, b = luminance(fg), luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def over(fg, alpha, bg):
    return tuple(alpha * f + (1 - alpha) * b for f, b in zip(fg, bg))


def worst_contrast(fg, panel=NAVY, alpha=0.9):
    return min(contrast(fg, over(panel, alpha, bg)) for bg in WORST_BG)


def check_contrast(props, vf):
    """Text on the semi-transparent navy panels of E2ALearn.tsx, against the worst court background behind the panel."""
    for o in props.get('learn', []):
        ty = o.get('type')
        cases = []
        if ty == 'caption':
            cases.append(('caption', TONES['white'], 0.9, True))          # Anton 46 px = large text
            if o.get('sub'):
                cases.append(('caption.sub', TONES.get(o.get('tone') or 'gold', TONES['gold']), 0.9, True))   # bold 22 px = large
        elif ty == 'badge':
            cases.append(('badge', TONES['white'], 0.86, True))
        elif ty == 'tag':
            cases.append(('tag', TONES['white'], 0.86, True))
        for kind, fg, alpha, large in cases:
            r = worst_contrast(fg, NAVY, alpha)
            need = TH3['wcag_large'] if large else TH3['wcag_normal']
            if r < need:
                vf('SUBS', 'S-CONTRAST', 'warn', 'high', 'auto', o['from'], o['to'], kind,
                   f'{kind}: contraste {r:.2f}:1 sobre el peor fondo (WCAG pide {need}:1)')


def check_end(props, end, vf):
    learn = props.get('learn', [])
    words = props['episode'].get('words') or []
    outro = [o for o in learn if o.get('type') == 'outro']
    if not outro:
        vf('EDIT', 'S-END-MISSING', 'warn', 'high', 'auto', max(0.0, end - 3), end, '-', 'el vídeo no tiene tarjeta final (outro)')
    else:
        o = outro[-1]
        if o['to'] - o['from'] < TH3['end_min']:
            vf('EDIT', 'S-END-MISSING', 'warn', 'high', 'auto', o['from'], o['to'], '-',
               f'la tarjeta final dura {o["to"] - o["from"]:.1f} s (mínimo {TH3["end_min"]} s)')
        if o['to'] < end - 0.5:
            vf('EDIT', 'S-END-MISSING', 'warn', 'high', 'auto', o['to'], end, '-',
               f'la tarjeta final acaba {end - o["to"]:.1f} s antes del final del vídeo')
    if words:
        last = words[-1]
        if end and last['end'] > end - TH3['end_margin'] and last['end'] <= end:
            vf('SUBS', 'S-END-CUT', 'warn', 'high', 'auto', last['start'], end, last.get('text', ''),
               f'la última palabra acaba a {end - last["end"]:.2f} s del final (la voz puede quedar cortada)')
        if not END_PUNCT.search(last.get('text', '').strip()):
            vf('SUBS', 'S-END-CUT', 'warn', 'medium', 'audio', last['start'], last['end'], last.get('text', ''),
               f'la narración termina sin cierre de frase ("…{last.get("text", "")}"): ¿cierre incompleto?')


def check_episode(props, plays, shots, end, fps, vf):
    check_repeat(props, plays, shots, end, fps, vf)
    check_words(props, end, vf)
    check_desync(props, vf)
    check_offscreen(props, vf)
    check_contrast(props, vf)
    check_end(props, end, vf)
