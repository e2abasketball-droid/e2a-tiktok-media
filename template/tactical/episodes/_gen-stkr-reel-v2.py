#!/usr/bin/env python3
"""E2A BASKETBALL - STACK PICK-AND-ROLL REMASTERED **V2** 9:16 reel (owner brief 2026-12-09 17:12Z). V1 stays untouched
(_gen-stkr-reel.py, master E2A_Stack_Pick_And_Roll_Remastered_9x16_master.mp4).

Localized evolution of V1 (same take, same script, same cast / court / look, same story order):
  * plays regenerated with the E2A COMPACT SCREEN RECOVERY (tactical/specs/screen_recovery.py, STKR_RECOVERY=C): X1 meets the
    screen, loses ~0.4 s, navigates tight over the top and trails O1's hip (validator 60/60)
  * graphics V2 (src/t3d/advfx3d.tsx): Dynamic Defensive Separation, Defensive Recovery Trail (real decaying route),
    Dual Threat V2 progressive build + discreet tags, Responsibility Arc (assignment, not gaze), Dynamic Space Reveal V3,
    Dynamic Passing Corridor, Shot Contest separation, Ball Flight Tracking; one protagonist effect per moment
  * camera: more top-down master frame (fills the 9:16 height, less stands / empty floor), title band kept clear of the
    backboard (safe top 0.25), shooter kept off the right rail
  * read A starts 0.3 s earlier so its make + score land BEFORE "If he stays home" (no subtitle of read B over read A)
AUDIO FIRST: the ONE V1 Nathaniel take and mix (public/stkr/mix.final.wav), never cut / moved / regenerated (0 credits).

  python3 tactical/episodes/_gen-stkr-reel-v2.py --out props.json [--req-out req.json]
"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('stkr1', os.path.join(D, '_gen-stkr-reel.py'))
V1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(V1)
r3, key, PL, MA, MB, DEC, ALL = V1.r3, V1.key, V1.PL, V1.MA, V1.MB, V1.DEC, V1.ALL
still, tmc, inv, speeds, line_words = V1.still, V1.tmc, V1.inv, V1.speeds, V1.line_words
dred, yel, lring, lab, title, pdash, prev, dual, stack_line = V1.dred, V1.yel, V1.lring, V1.lab, V1.title, V1.pdash, V1.prev, V1.dual, V1.stack_line
LINES, GROUPS, RIM3 = V1.LINES, V1.GROUPS, V1.RIM3
RIMB = [RIM3[0], RIM3[4]]                # rim + backboard top: the board stays below the title band (SAFE top)
SAFE = (0.05, 0.14, 0.25, 0.22)          # left, right (IG/TikTok rail), top (title band clear of the backboard), bottom (subtitles)
YAW, PITCH, FOV = -6, 40, 48              # V1 cam B was pitch 46: a little more top-down fills the 9:16 height
TITLE_Y, CHIP_Y = 120, 300


def pin(p, text, fr, to, tone='tag', size=30, dy=-30):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


def chip(text, fr, to, tone='gold', size=52):
    return lab(text, fr, to, size, tone, CHIP_Y)


def ttl(lines, gold, fr, to, size=88, **kw):
    return title(lines, gold, fr, to, TITLE_Y, size, **kw)


def sep(a, b, fr, to, meters=True, color=None):
    o = {'type': 'separation', 'a': a, 'b': b, 'meters': meters, 'from': r3(fr), 'to': r3(to)}
    if color:
        o['color'] = color
    return o


def space(p, defs, fr, to, min_free=1.2):
    return {'type': 'spaceReveal', 'player': p, 'defenders': defs, 'minFree': min_free, 'from': r3(fr), 'to': r3(to)}


def corridor(src, dst, dst_t, defs, t_pass, fr, to):
    return {'type': 'corridor', 'src': src, 'dst': dst, 'dstT': r3(dst_t), 'defenders': defs, 't1': r3(t_pass), 'from': r3(fr), 'to': r3(to)}


def arcx(p, targets, fr, to, **kw):
    return {'type': 'focusArc', 'player': p, 'targets': [[r3(t), q] for t, q in targets], 'from': r3(fr), 'to': r3(to), **kw}


def trail(fr, to):
    return {'type': 'ballTrail', 'len': 0.3, 'from': r3(fr), 'to': r3(to)}


def ring(p, fr, to, color=None, fin=None, fout=None):
    o = lring(p, fr, to, color)
    if fin is not None:
        o['fin'] = fin
    if fout is not None:
        o['fout'] = fout
    return o


def build(words, voice):
    W = line_words(words, LINES)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    ws = lambda k, i: W[k][i]['start']
    t_end = r3(e0('close') + 1.55)          # = V1 length (30.208 s): the V1 mix is reused as is
    cuts = {'hook': 0.0, 'rw0': r3(ws('hook', 11) + 0.22), 'stack': r3(s0('stack') - 0.12), 'screen': r3(s0('screen') - 0.14),
            'roll': r3(s0('roll') - 0.12), 'watch': r3(s0('watch') - 0.12), 'r1': r3(s0('r1') - 0.9)}
    cuts['r2'] = r3(cuts['r1'] + (MA['make'] + 0.6 - DEC))   # +3 stays 0.5 s after the visible make
    assert cuts['r2'] < s0('r2') - 0.05, ('read A must finish before "If he stays home"', cuts['r2'], s0('r2'))
    cuts['cmp'] = r3(s0('sum') - 0.12)
    cuts['cmpB'] = r3(ws('sum', 2) - 0.08)
    cuts['close'] = r3(s0('close') - 0.12)
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(ws(k, i) - cuts[sh])
    shots, SP, REQ = [], {}, {}
    T = lambda play, ids, ts, extra=(): still(play, ts, ids, YAW, PITCH, FOV, safe=SAFE, extra=extra)
    TM = lambda play, rm, t0, t1, fn: tmc(play, rm, t0, t1, fn, YAW, PITCH, FOV, safe=SAFE)

    def add(sid, name, play, rm, cam_, ov3, scr, lo=0.1, hi=1.0, rewind=False, req=None):
        SP[sid] = speeds(rm, lo, hi, sid, rewind)
        shots.append({'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam_,
                      'ov3': ov3, 'screen': scr, 'sfx': []})
        if req:
            REQ[sid] = req

    cam_dec = T('three', ALL, [DEC - 0.9, DEC, MA['catch'], MB['catch']], RIMB)
    p_s0 = 0.9                                     # the formation shot starts when the stack is almost formed (V1: 0.0)
    cam_set = T('three', ALL, [p_s0 + 0.3, 1.8, 3.3], RIMB)

    # ------------------------------------------------ HOOK: rim -> three -> X2 between both (micro freeze of the WHOLE scene)
    d = dur['hook']
    t_or, t_this, t_choose = L('hook', 3, 'hook'), L('hook', 7, 'hook'), L('hook', 11, 'hook')
    p0 = MA['roll'] - 0.1
    rm = [[0, p0], [t_choose + 0.05, DEC - 0.02], [d, DEC]]
    add('hook', '01 HOOK: PROTECT THE RIM? (roller + lane) -> GUARD THE THREE? (shooter + space) -> X2 + two responsibilities', 'three', rm,
        [key(0, cam_dec), key(d, cam_dec)],
        [dual(0.0, t_or, at={'roller': 0.0, 'shooter': 99, 'def': 99, 'links': 99}, fout=0.15),
         dual(t_or, t_this - 0.05, at={'roller': 99, 'shooter': 0.0, 'def': 99, 'links': 99}, fin=0.15, fout=0.15),
         dual(t_this - 0.05, d, at={'roller': 0.0, 'shooter': 0.0, 'def': 0.0, 'links': 0.2}, zones=False, fin=0.15)],
        [ttl(['PROTECT', 'THE RIM?'], [1], -0.6, t_or, size=104, noOut=True),
         ttl(['OR GUARD', 'THE THREE?'], [1], t_or, t_this - 0.05, size=104),
         ttl(['ONE DEFENDER.', 'YOU CHOOSE.'], [1], t_this - 0.05, d, size=96),
         pin('O5', 'ROLL', 0.15, t_or, 'tag'), pin('O2', 'THREE', t_or + 0.1, t_this - 0.05, 'tag'),
         pin('X2', "SHOOTER'S DEFENDER", t_this + 0.2, d, 'tagRed', 26)], lo=0.0,
        req={'ids': ALL, 'from': 0.0, 'to': d, 'rim': True})
    # ------------------------------------------------ fast tactical rewind to the (almost formed) stack
    d = dur['rw0']
    rm = [[0, DEC], [max(0.25, d - 0.1), p_s0], [d, p_s0]]
    add('rw0', '02 tactical rewind to the formation', 'three', rm, [key(0, cam_dec), key(max(0.25, d - 0.1), cam_set, 'inOut'), key(d, cam_set)],
        [], [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(d)}], lo=0.0, rewind=True)
    # ------------------------------------------------ DYNAMIC STACK FORMATION: tags appear one by one, alignment line, then the action starts
    d = dur['stack']
    p_s = 3.3
    rm = [[0, p_s0], [d, p_s]]
    t_stk, t_sh, t_sd = L('stack', 2, 'stack'), L('stack', 6, 'stack'), L('stack', 7, 'stack')
    t_go = inv(rm, MA['o5go'])
    add('stack', '03 DYNAMIC STACK FORMATION: BALL HANDLER -> SCREENER -> SHOOTER tags, stack alignment line (gone when O5 moves)', 'three', rm,
        [key(0, cam_set), key(d, cam_set)],
        [ring('O1', 0.0, d, fout=0.2), ring('O5', 0.7, d), ring('O2', t_sh - 0.1, d), stack_line(t_sd - 0.2, min(d, t_go + 0.35))],
        [pin('O1', 'BALL HANDLER', 0.05, d), pin('O5', 'SCREENER', 0.7, d), pin('O2', 'SHOOTER', t_sh - 0.1, d),
         ttl(['STACK', 'PICK-AND-ROLL'], [1], t_stk - 0.05, d, size=88)], lo=0.0,
        req={'ids': ALL, 'from': 0.0, 'to': d})
    # ------------------------------------------------ SCREEN IMPACT V3: set spot -> contact -> compact recovery (real trail) -> small advantage
    d = dur['screen']
    p_u = MA['x1rec'] + 0.1
    rm = [[0, p_s], [d, p_u]]
    t_set, t_b, t_free = inv(rm, MA['scrSet']), inv(rm, MA['bump']), inv(rm, MA['x1rec'])
    camX = TM('three', rm, 0.0, d, lambda pt: (ALL, []))
    camX = [key(0, cam_set)] + camX[1:]
    add('screen', '04 SCREEN IMPACT V3: screen spot on O5 feet, X1 contact (previous spot), compact recovery trail, live O1-X1 separation', 'three', rm, camX,
        [{'type': 'screen', 'player': 'O5', 'n': 1, 'facing': V1.facing('three', 'O5', 'X1', MA['bump']), 'flat': True,
          'from': r3(max(0, t_set - 0.1)), 'to': r3(min(d, t_free + 0.25))},
         ring('X1', t_b - 0.25, d, V1.RED),
         prev(['X1'], MA['bump'], MA['x1rec'] + 0.6, t_b, d),
         yel('O1', MA['o1go'], p_u, inv(rm, MA['o1go']) - 0.05, d, 0.8),
         dred('X1', MA['bump'], p_u, t_b, d, 0.7),
         sep('O1', 'X1', t_b + 0.05, d)],
        [pin('O5', 'SCREEN', max(0.0, t_set - 0.05), t_free + 0.2), pin('X1', 'FIGHTS OVER', t_free - 0.1, d, 'tagRed', 26)], lo=0.3,
        req={'ids': ALL, 'from': 0.0, 'to': d})
    # ------------------------------------------------ ROLL + LIFT: X1 closes the gap, then the two threats appear together
    d = dur['roll']
    p_r = DEC - 0.2
    rm = [[0, p_u], [d, p_r]]
    t_rim, t_sho = L('roll', 5, 'roll'), L('roll', 8, 'roll')
    camR = TM('three', rm, 0.0, d, lambda pt: (ALL, RIMB))
    camR = [k for k in camR[:-1] if k['at'] < d - 0.85] + [key(d - 0.6, cam_dec, 'inOut'), key(d, cam_dec)]
    add('roll', '05 ROLL + LIFT together: separation closes, then ROLL TO THE RIM + SHOOTING THREAT', 'three', rm, camR,
        [sep('O1', 'X1', 0.0, min(d, t_rim - 0.1)), dred('X1', MA['x1rec'], p_r, 0.0, t_rim, 0.6),
         yel('O5', MA['roll'], DEC + 0.3, 0.0, d, 1.0), yel('O2', MA['lift'], DEC + 0.3, 0.0, d, 1.0),
         dual(t_rim - 0.2, d, at={'roller': 0.0, 'shooter': t_sho - t_rim + 0.1, 'def': 99, 'links': 99}, fout=0)],
        [pin('O5', 'ROLL TO THE RIM', t_rim - 0.15, d, dy=70), pin('O2', 'SHOOTING THREAT', t_sho - 0.05, d)], lo=0.12,
        req={'ids': ALL, 'from': 0.0, 'to': d, 'rim': True})
    # ------------------------------------------------ THE DILEMMA: threats -> defender -> his two responsibilities (no cut on the decision)
    d = dur['watch']
    rm = [[0, p_r], [d, DEC]]
    add('watch', '06 DILEMMA: X2 red ring + responsibility arc + two dotted responsibilities', 'three', rm, [key(0, cam_dec), key(d, cam_dec)],
        [dual(0.0, d, at={'roller': -1.0, 'shooter': -1.0, 'def': 0.1, 'links': 0.45}, fin=0, fout=0),
         arcx('X2', [(0.0, 'O2')], 0.1, d, fout=0)],
        [ttl(['ONE DEFENDER.', 'TWO THREATS.'], [1], 0.3, d, size=88), pin('O5', 'ROLL TO THE RIM', 0.0, d, dy=70), pin('O2', 'SHOOTING THREAT', 0.0, d)],
        lo=0.05, req={'ids': ALL, 'from': 0.0, 'to': d, 'rim': True})
    # ------------------------------------------------ READ A: help -> previous spot -> space opens -> corridor -> pass -> contest -> shot -> +3
    d = dur['r1']
    rm = [[0, DEC], [d, DEC + d]]
    t_help = L('r1', 2, 'r1')
    t_pa, t_ca, t_rl, t_mk = inv(rm, MA['pass']), inv(rm, MA['catch']), inv(rm, MA['release']), inv(rm, MA['make'])
    camA = TM('three', rm, 0.0, d, lambda pt: (['O2', 'X2', 'O1', 'O5', 'X5'], RIM3))
    camA = [key(0, cam_dec)] + camA[1:]
    t_sp = 0.45                                   # the space is revealed only once X2 has left (spaceReveal also gates on real distance)
    add('r1', '07 READ A: X2 HELPS (arc swings to the roller, previous spot) -> SPACE OPENS -> corridor -> pass -> late closeout -> shot -> +3',
        'three', rm, camA,
        [dual(0.0, t_ca, at={'roller': -1.0, 'shooter': -1.0, 'def': -1.0, 'links': -1.0}, resolve='roll', resolve_at=0.1, prev_t=DEC, fin=0, zones=False),
         arcx('X2', [(DEC, 'O2'), (DEC + 0.12, 'O5'), (MA['x2close'], 'O2')], 0.0, t_rl, fin=0),
         space('O2', ['X2', 'X5', 'X1'], t_sp, t_ca + 0.2),
         corridor('O1', 'O2', MA['catch'], ['X1', 'X2', 'X5'], MA['pass'], t_sp + 0.1, t_pa + 0.2),
         pdash('O1', 'O2', MA['pass'], MA['catch'], t_pa - 0.05, t_ca + 0.3),
         dred('X2', MA['x2close'], MA['release'], t_ca - 0.15, t_rl + 0.3, 0.8),
         sep('O2', 'X2', t_ca, t_rl + 0.25),
         trail(t_rl, t_mk + 0.05)],
        [chip('DEFENDER HELPS', 0.05, 0.6, 'red'), chip('SPACE OPENS', 0.6, t_pa + 0.25),
         chip('PASS TO THE SHOOTER', t_pa + 0.25, t_mk), V1.score('+3', t_mk + 0.08, d)], lo=1.0,
        req=[{'ids': ['O2', 'X2', 'O1', 'O5'], 'from': 0.0, 'to': t_ca, 'rim': True},
             {'ids': ['O2', 'X2'], 'from': t_ca, 'to': d, 'rim': True, 'ball': True}])
    # ------------------------------------------------ READ B: rewind to the SAME state -> stays home -> roller window -> bounce pass -> +2
    d = dur['r2']
    rw = 0.35
    slow_to = MB['pass'] + 0.05                   # 0.6x on the 0.33 s before the pass: the window is readable
    t_slow = rw + (slow_to - DEC) / 0.6
    p_b1 = min(PL['roll']['duration'] - 0.05, slow_to + (d - t_slow))
    rm = [[0, rm[-1][1]], [rw, DEC], [t_slow, slow_to], [d, p_b1]]
    t_hit, t_bef = L('r2', 4, 'r2'), L('r2', 7, 'r2')
    t_pa, t_ca, t_mk = inv(rm, MB['pass']), inv(rm, MB['catch']), inv(rm, MB['make'])
    camB = TM('roll', rm, rw, d, lambda pt: (['O5', 'X5', 'O1', 'X2', 'O2'], RIM3))
    camB = [key(0, camA[-1]['rig']), key(rw, cam_dec, 'inOut')] + [k for k in camB[1:] if k['at'] > rw + 0.05]
    add('r2', '08 READ B: rewind -> X2 STAYS HOME (arc stays on the shooter) -> roller space + corridor -> bounce pass -> X5 late -> +2',
        'roll', rm, camB,
        [dual(rw, t_ca + 0.2, at={'roller': 0.0, 'shooter': 0.0, 'def': 0.0, 'links': 0.0}, resolve='shooter', resolve_at=0.12, zones=False),
         arcx('X2', [(DEC, 'O2')], rw, t_ca + 0.3),
         space('O5', ['X5', 'X1', 'X2'], rw + 0.1, t_ca + 0.15, 1.3),
         corridor('O1', 'O5', MB['catch'], ['X1', 'X2', 'X5'], MB['pass'], rw + 0.05, t_pa + 0.2),
         yel('O5', DEC, MB['catch'] + 0.3, rw, d, 1.0), pdash('O1', 'O5', MB['pass'], MB['catch'], t_pa - 0.05, t_ca + 0.35),
         dred('X5', MB['x5back'], MB['release'], rw, d, 0.8)],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': r3(rw + 0.1)},
         chip('STAYS HOME', rw, t_hit - 0.1, 'red'), chip('HIT THE ROLL', t_hit - 0.1, t_bef - 0.1),
         chip('BEFORE THE DEFENCE RECOVERS', t_bef - 0.1, t_mk, 'gold', 44), V1.score('+2', t_mk + 0.08, d)],
        lo=0.0, rewind=True,
        req=[{'ids': ['O5', 'X5', 'O1', 'X2', 'O2'], 'from': rw, 'to': t_ca, 'rim': True}, {'ids': ['O5', 'X5'], 'from': t_ca, 'to': d, 'rim': True, 'ball': True}])
    # ------------------------------------------------ DUAL OUTCOME COMPARISON: same instant, same frame; only defender / threat / window
    d = dur['cmp']
    rm = [[0, MA['pass'] - 0.25], [d, MA['pass'] + 0.1]]
    add('cmp', '09 COMPARISON A (same frame): X2 helps -> shooter space + window', 'three', rm, [key(0, cam_dec), key(d, cam_dec)],
        [ring('X2', 0.0, d, V1.RED), arcx('X2', [(0, 'O5')], 0.0, d), ring('O2', 0.0, d, V1.GREEN), space('O2', ['X2', 'X5', 'X1'], 0.0, d),
         corridor('O1', 'O2', MA['catch'], ['X1', 'X2', 'X5'], MA['pass'], 0.0, d)],
        [ttl(['HELP ON THE ROLL.', 'FIND THE SHOOTER.'], [1], 0.0, d, size=72)], lo=0.0)
    d = dur['cmpB']
    t_ask = r3(s0('ask') - 0.1 - cuts['cmpB'])
    rm = [[0, MB['pass'] - 0.25], [d, MB['pass'] + 0.05]]
    add('cmpB', '10 COMPARISON B (same frame): X2 stays -> roller space + window; HOW WOULD YOU GUARD IT?', 'roll', rm,
        [key(0, cam_dec), key(d, cam_dec)],
        [ring('X2', 0.0, d, V1.RED), arcx('X2', [(0, 'O2')], 0.0, d), ring('O5', 0.0, d, V1.GREEN), space('O5', ['X5', 'X1', 'X2'], 0.0, d, 1.3),
         corridor('O1', 'O5', MB['catch'], ['X1', 'X2', 'X5'], MB['pass'], 0.0, d)],
        [ttl(['STAY WITH THE SHOOTER.', 'HIT THE ROLL.'], [1], 0.0, t_ask, size=72),
         ttl(['HOW WOULD YOU', 'GUARD IT?'], [1], t_ask, d, size=96)], lo=0.0)
    # ------------------------------------------------ CLOSE: the question stays over the comparison frame (both threats), CTA, ~1 s logo
    d = dur['close']
    t_lg = max(0.6, d - 1.0)
    rm = [[0, MB['pass'] + 0.05], [d, MB['pass'] + 0.05 + d * 0.15]]
    add('close', '11 CLOSE: HOW WOULD YOU GUARD IT? over both threats, CTA over the action, 1.0 s logo', 'roll', rm, [key(0, cam_dec), key(d, cam_dec)],
        [ring('O5', 0.0, t_lg, V1.GREEN), ring('O2', 0.0, t_lg, V1.GREEN), ring('X2', 0.0, t_lg, V1.RED)],
        [ttl(['HOW WOULD YOU', 'GUARD IT?'], [1], -0.6, t_lg, size=96, noIn=True),
         lab('FOLLOW FOR MORE EUROPEAN BASKETBALL', 0.1, t_lg, 44, 'white', 1560),
         {'type': 'scrim', 'opacity': 0.86, 'from': r3(t_lg), 'to': r3(d)},
         {'type': 'logo', 'big': True, 'y': 900, 'from': r3(t_lg), 'to': r3(d)}], lo=0.0)

    groups = [n for k, _ in LINES for n in GROUPS[k]]
    hide = [[0.0, r3(cuts['stack'])], [r3(s0('ask') - 0.1), t_end]]
    ep = {'id': 'e2a-stack-pick-and-roll-remastered-v2', 'title': 'STACK PICK-AND-ROLL REMASTERED V2', 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('close')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': words, 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True, 'subtitlePlate': True,
          'subtitleY': V1.SUB_Y, 'subtitleSize': 46, 'subtitleHide': hide,
          'keywords': ['rim,', 'three?', 'stack', 'shooter', 'screen', 'rolls', 'rim,', 'shooter', "shooter's", 'defender.', 'helps', 'roll,',
                       'stays', 'home,', 'big', 'two', 'threats.'],
          'gradeBottom': 0.14, 'shots': shots, 'plays': {k: json.loads(json.dumps(PL[k])) for k in PL}}
    return {'episode': ep}, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': SP, 'req': REQ}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='stkr/v2/mix.final.wav'); ap.add_argument('--req-out')
    a = ap.parse_args()
    props, meta = build(json.load(open(V1.WORDS)), a.voice)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k != 'req'}))
