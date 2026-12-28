#!/usr/bin/env python3
"""E2A SPORTS - EUROLEAGUE'S NEW FOUL RULES V02 REPAIR (owner brief 2026-12-05 18:50Z). Same Nathaniel take, same script
and subtitles groups as V01 (_gen-newfouls.py stays untouched for V01). New plays nf2-dis / nf2-fla
(tactical/specs/_gen-newfouls-v2.py: full-court fast break, contacts solved on the rendered skeleton).
 01 HOOK     flagrant at real speed -> contact freeze (0.5 s); THE OLD RULE / UNSPORTSMANLIKE FOUL struck, then it splits
             into DISRUPTIVE + FLAGRANT; EuroLeague logo plate from 0.1 s
 02 CATS     stacked freeze of both contacts; 2026-27 SEASON + FIBA date; category cards on the words
 03 DIS      full-court fast break at REAL speed -> grab -> short freeze + label -> rewind, 0.4x replay (contact on
             "grabbing"), outline on the offender
 04 FLA      drive at REAL speed through the contact -> rewind, 0.35x replay: red outline, contact glow, one short red
             pulse, freeze + FLAGRANT FOUL label, then the slow reaction
 05 COMPARE  left DISRUPTIVE / right FLAGRANT: short clean animation of each to the contact, freeze; 2 FT + BALL on both,
             disqualification count (does not count / counts)
 06 COUNTER  FLAGRANT 1 -> FLAGRANT 2 -> DISQUALIFIED over the flagrant freeze
 07 END      medium shot; both classifications, DIFFERENT FOULS. DIFFERENT CONSEQUENCES., E2A logo
  python3 tactical/episodes/_gen-newfouls-v2.py --out props.json [--voice-mix newfouls2/mix.final.wav]"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
_s = importlib.util.spec_from_file_location('nf_v1', os.path.join(D, '_gen-newfouls.py'))
v1 = importlib.util.module_from_spec(_s); _s.loader.exec_module(v1)
LINES, SUBS, line_words, speeds = v1.LINES, v1.SUBS, v1.line_words, v1.speeds
r3, orb, fol, key, ov = v1.r3, v1.orb, v1.fol, v1.key, v1.ov
PL = {'D': json.load(open(os.path.join(T, 'tactical', 'plays', 'nf2-dis.json'))),
      'F': json.load(open(os.path.join(T, 'tactical', 'plays', 'nf2-fla.json')))}
GRAB = PL['D']['marks']['grab']          # 2.30: palm on the jersey (QC first contact 2.25-2.30)
HIT = PL['F']['marks']['contact']        # 1.45: forearm / palm on the chest (QC first contact 1.433)
PD = r3(GRAB + 0.03)                     # disruptive freeze frame (hold established)
PF = r3(HIT + 0.015)                     # flagrant freeze frame (maximum contact, before the knock-back)
GOLD, ORANGE, RED = '#E9C46A', '#F28C28', '#E5483A'
CAM_FS = (40, 4.4)                       # flagrant side view (yaw, dist): arm, chest and both faces readable
CAM_FF = (-140, 4.4)                     # flagrant front view (defender's face, the forearm into the chest)
CAM_DS = (-100, 4.2)                     # disruptive side view: the hand on the back of the jersey


def build(words, voice, voice_mix=None):
    W, n = line_words(words, LINES)
    assert n == len(words) and sum(SUBS) == len(words), (n, len(words), sum(SUBS))
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('end') + 1.25)
    cuts = {'hook': 0.0, 'cats': s0('cats') - 0.18, 'disW': s0('dis') - 0.2}
    cuts['disR'] = cuts['disW'] + (GRAB - 0.0) + 0.45            # real-speed run, grab, 0.45 s freeze
    cuts['flaW'] = s0('fla') - 0.25
    cuts['flaR'] = wd('fla', 5) - 0.17                          # just before "Reckless,"
    cuts['pen'] = s0('pen') - 0.2
    cuts['out'] = s0('out') - 0.3
    cuts['end'] = s0('end') - 0.25
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda t, sh: r3(t - cuts[sh])
    shots, SP, EV, SFX = [], {}, {}, []
    sfx_at = lambda t_abs, name, vol: SFX.append((r3(t_abs), name, vol))
    pair = lambda ids, z=1.15, win=0.3: fol(ids, z, win)

    # ------------------------------------------------------------ 01 HOOK: real-speed flagrant -> freeze -> label morph
    sh, d = 'hook', dur['hook']
    tf = 0.5
    rm = [[0, r3(PF - tf)], [tf, PF], [d, PF]]
    SP[sh] = speeds(rm, sh)
    t_strike = L(wd('hook', 6) + 0.34, sh)           # during "UNSPORTSMANLIKE"
    t_split = L(we('hook', 7) + 0.02, sh)            # right after "foul."
    EV.update(hook_freeze=tf, hook_strike=t_strike, hook_split=t_split)
    y0, ds = CAM_FS
    shots.append({'id': sh, 'name': '01 HOOK: flagrant at real speed, contact freeze, UNSPORTSMANLIKE -> DISRUPTIVE + FLAGRANT', 'at': 0.0, 'play': 'F', 'remap': rm,
                  'camera': [key(0, orb(pair(['O3', 'X3'], 1.15, 0.4), ds + 1.6, 82, y0 + 10, 44)), key(tf, orb(pair(['O3', 'X3'], 1.2), ds + 0.7, 83, y0 + 2, 42), 'out'),
                             key(d, orb(pair(['O3', 'X3'], 1.22), ds + 0.3, 83, y0 - 4, 41), 'linear')],
                  'ov3': [ov('nfContact', tf, d, player='X3', hand=0, at=PF, color=RED, size=0.85)],
                  'screen': [{'type': 'flash', 'from': r3(tf), 'to': r3(tf + 0.14), 'strength': 0.26, 'color': 'rgba(229,72,58,0.9)'},
                             {'type': 'nfSeason', 'y': 150, 'text': 'RULE CHANGE', 'from': 0.08, 'to': r3(d)},
                             {'type': 'nfMorph', 'y': 1490, 'strikeAt': r3(t_strike), 'splitAt': r3(t_split), 'from': r3(tf + 0.08), 'to': r3(d)}]})
    sfx_at(tf, 'hook_hit', 0.6)
    sfx_at(t_strike, 'strike', 0.45)
    sfx_at(t_split, 'cat_a', 0.32)
    sfx_at(t_split + 0.05, 'cat_b', 0.36)

    # ------------------------------------------------------------ 02 CATEGORIES (stacked freeze of both contacts)
    sh, d = 'cats', dur['cats']
    t_season = L(wd('cats', 4), sh)
    t_l, t_r = L(wd('cats', 10) - 0.04, sh), L(wd('cats', 12) - 0.04, sh)
    rmD, rmF = [[0, PD], [d, PD]], [[0, PF], [d, PF]]
    yd, dd = CAM_DS
    shots.append({'id': sh, 'name': '02 CATEGORIES: DISRUPTIVE / FLAGRANT over both contact freezes', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rmD,
                  'camera': [key(0, orb(pair(['O1', 'X1'], 1.2, 0.2), dd + 0.4, 83, yd + 6, 44)), key(d, orb(pair(['O1', 'X1'], 1.2, 0.2), dd - 0.1, 84, yd - 4, 44), 'linear')],
                  'ov3': [ov('nfContact', 0.0, d, player='X1', hand=1, at=PD, color=ORANGE, size=0.8)],
                  'split': {'play': 'F', 'remap': rmF, 'ratio': 0.5, 'seam': 'brand',
                            'camera': [key(0, orb(pair(['O3', 'X3'], 1.45, 0.2), ds - 0.2, 74, y0 + 6, 44)), key(d, orb(pair(['O3', 'X3'], 1.45, 0.2), ds - 0.5, 75, y0 - 4, 44), 'linear')],
                            'ov3': [ov('nfContact', 0.0, d, player='X3', hand=0, at=PF, color=RED, size=0.8)]},
                  'screen': [{'type': 'nfSeason', 'y': 150, 'text': '2026–27 SEASON', 'date': 'FIBA RULEBOOK · EFFECTIVE OCT 1, 2026', 'dateAt': r3(t_season + 0.75), 'from': r3(max(0.05, t_season - 0.35)), 'to': r3(d)},
                             {'type': 'nfCats', 'y': 868, 'leftAt': r3(t_l), 'rightAt': r3(t_r), 'from': r3(t_l - 0.05), 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.3)
    sfx_at(cuts[sh] + t_l, 'cat_a', 0.4)
    sfx_at(cuts[sh] + t_r, 'cat_b', 0.45)

    # ------------------------------------------------------------ 03 DISRUPTIVE: real speed, freeze, replay
    sh, d = 'disW', dur['disW']
    t_c = r3(GRAB)                                   # real speed from play 0: contact at local GRAB
    rm = [[0, 0.0], [r3(PD), PD], [d, PD]]
    SP[sh] = speeds(rm, sh)
    EV['dis_contact'] = cuts[sh] + t_c
    shots.append({'id': sh, 'name': '03a DISRUPTIVE at real speed: full-court fast break, the jersey grab, short freeze', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rm,
                  'camera': [key(0, orb(pair(['O1', 'X1'], 1.0, 0.6), 8.6, 74, -58, 46)), key(r3(t_c - 0.6), orb(pair(['O1', 'X1'], 1.05, 0.5), 6.4, 78, -78, 45), 'inOut'),
                             key(r3(PD), orb(pair(['O1', 'X1'], 1.15, 0.3), 4.9, 82, -92, 43), 'out'), key(d, orb(pair(['O1', 'X1'], 1.15, 0.3), 4.6, 82, -95, 42), 'linear')],
                  'ov3': [ov('nfArrow', 0.2, r3(t_c - 0.1), player='O1', at=0.3, toward=[0.0, 2.6], len=6.0, color=ORANGE),
                          ov('nfContact', r3(PD), d, player='X1', hand=1, at=PD, color=ORANGE, size=0.9)],
                  'screen': [{'type': 'rrKicker', 'text': 'FAST BREAK', 'y': 230, 'size': 60, 'from': 0.2, 'to': r3(t_c - 0.05)},
                             {'type': 'flash', 'from': r3(PD), 'to': r3(PD + 0.12), 'strength': 0.2},
                             {'type': 'nfLabel', 'y': 200, 'text': 'DISRUPTIVE FOUL', 'tone': 'orange', 'from': r3(PD + 0.03), 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.28)
    sfx_at(cuts[sh] + t_c, 'dis_contact', 0.55)
    sfx_at(cuts[sh] + PD + 0.02, 'freeze', 0.28)
    sh, d = 'disR', dur['disR']
    t_rc = L(wd('dis', 8), sh)                       # replay contact on "grabbing"
    p0 = r3(GRAB - t_rc * 0.4)
    rm = [[0, p0], [d, r3(min(p0 + d * 0.4, PL['D']['duration']))]]
    SP[sh] = speeds(rm, sh)
    t_sub = L(wd('dis', 12) - 0.05, sh)              # "kill"
    shots.append({'id': sh, 'name': '03b DISRUPTIVE replay 0.4x, side: reach, hold, the pull back, release', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rm,
                  'camera': [key(0, orb(pair(['O1', 'X1'], 1.15, 0.4), dd + 0.5, 82, yd + 10, 42)), key(r3(t_rc), orb(pair(['O1', 'X1'], 1.15, 0.4), dd - 0.2, 83, yd, 40), 'inOut'),
                             key(d, orb(pair(['O1', 'X1'], 1.1, 0.5), dd + 0.3, 83, yd - 10, 41), 'linear')],
                  'ov3': [ov('nfOutline', 0.1, d, player='X1', color=ORANGE, pulse=r3(t_rc - 0.1)),
                          ov('nfContact', r3(t_rc), r3(min(d, t_rc + 1.5)), player='X1', hand=1, at=PD, color=ORANGE, size=0.75)],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3},
                             {'type': 'nfLabel', 'y': 200, 'text': 'DISRUPTIVE FOUL', 'tone': 'orange', 'sub': 'STOPS THE FAST BREAK', 'subAt': r3(t_sub), 'from': 0.0, 'to': r3(d)},
                             {'type': 'chip', 'text': 'NO PLAY ON THE BALL', 'tone': 'gold', 'align': 'center', 'size': 44, 'y': 1480, 'from': r3(t_rc + 0.1), 'to': r3(d)}]})
    sfx_at(cuts[sh], 'rewind', 0.3)
    sfx_at(cuts[sh] + t_rc, 'dis_contact', 0.3)

    # ------------------------------------------------------------ 04 FLAGRANT: real speed, then slow replay with outline
    sh, d = 'flaW', dur['flaW']
    rm = [[0, 0.0], [d, r3(d)]]
    SP[sh] = speeds(rm, sh)
    EV['fla_contact'] = cuts[sh] + HIT
    shots.append({'id': sh, 'name': '04a FLAGRANT at real speed: the drive, the forearm into the chest, the knock-back', 'at': r3(cuts[sh]), 'play': 'F', 'remap': rm,
                  'camera': [key(0, orb(fol(['O3'], 1.0, 0.5), 6.4, 78, y0 + 30, 46)), key(0.6, orb(pair(['O3', 'X3'], 1.05, 0.5), 6.6, 78, y0 + 22, 46), 'inOut'), key(r3(HIT), orb(pair(['O3', 'X3'], 1.2, 0.4), ds + 0.6, 82, y0 + 6, 44), 'inOut'),
                             key(d, orb(pair(['O3', 'X3'], 1.2, 0.4), ds + 0.4, 82, y0, 44), 'linear')],
                  'screen': [{'type': 'rrKicker', 'text': 'THE DRIVE', 'y': 230, 'size': 60, 'from': 0.15, 'to': r3(HIT - 0.05)}]})
    sfx_at(cuts[sh], 'whoosh', 0.28)
    sfx_at(cuts[sh] + HIT, 'fla_contact', 0.62)
    sh, d = 'flaR', dur['flaR']
    SPD = 0.35
    pr0 = 1.08
    kF = r3((PF - pr0) / SPD)                        # freeze on the contact
    kE = r3(kF + 0.85)                               # 0.85 s held
    rm = [[0, pr0], [kF, PF], [kE, PF], [d, r3(PF + (d - kE) * SPD)]]
    SP[sh] = speeds(rm, sh)
    t_sub = L(wd('fla', 8) - 0.05, sh)               # "excessive"
    EV['fla_freeze'] = cuts[sh] + kF
    yf, df = CAM_FF
    shots.append({'id': sh, 'name': '04b FLAGRANT replay 0.35x, front: red outline, contact glow, red pulse, freeze, label, reaction', 'at': r3(cuts[sh]), 'play': 'F', 'remap': rm,
                  'camera': [key(0, orb(pair(['O3', 'X3'], 1.2, 0.4), df + 1.4, 83, yf - 8, 44)), key(kF, orb(pair(['O3', 'X3'], 1.3, 0.3), df + 0.1, 84, yf, 41), 'inOut'),
                             key(kE, orb(pair(['O3', 'X3'], 1.3, 0.3), df - 0.1, 84, yf + 3, 41), 'linear'), key(d, orb(pair(['O3', 'X3'], 1.15, 0.5), df + 0.9, 83, yf + 10, 44), 'inOut')],
                  'ov3': [ov('nfOutline', 0.12, d, player='X3', color=RED, pulse=r3(kF)),
                          ov('nfContact', kF, d, player='X3', hand=0, at=PF, color=RED, size=0.85)],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3},
                             {'type': 'flash', 'from': r3(kF), 'to': r3(kF + 0.14), 'strength': 0.24, 'color': 'rgba(229,72,58,0.9)'},
                             {'type': 'tint', 'color': 'rgba(229,72,58,0.9)', 'strength': 0.22, 'from': r3(kF), 'to': r3(kF + 0.45)},
                             {'type': 'nfLabel', 'y': 200, 'text': 'FLAGRANT FOUL', 'tone': 'red', 'sub': 'RECKLESS · DANGEROUS · EXCESSIVE', 'subAt': r3(t_sub), 'from': r3(kF + 0.04), 'to': r3(d)},
                             {'type': 'chip', 'text': 'NOT A BASKETBALL PLAY', 'tone': 'red', 'align': 'center', 'size': 44, 'y': 1480, 'from': r3(kE), 'to': r3(d)}]})
    sfx_at(cuts[sh], 'rewind', 0.3)
    sfx_at(cuts[sh] + kF, 'fla_contact', 0.4)
    sfx_at(cuts[sh] + kF + 0.03, 'freeze', 0.3)

    # ------------------------------------------------------------ 05 COMPARISON (left DISRUPTIVE / right FLAGRANT)
    sh, d = 'pen', dur['pen']
    ka = 0.75
    rmD = [[0, r3(PD - ka * 0.75)], [ka, PD], [d, PD]]
    rmF = [[0, r3(PF - ka * 0.75)], [ka, PF], [d, PF]]
    SP[sh] = speeds(rmD, sh) + speeds(rmF, sh)
    t_ft = L(wd('pen', 5) - 0.05, sh)                # "TWO"
    t_gd = L(wd('gd', 2) - 0.05, sh)                 # "FLAGRANT"
    t_note = L(we('gd', 6) + 0.1, sh)
    EV['cmp_contact'] = cuts[sh] + ka
    camL = [key(0, orb(pair(['O1', 'X1'], 1.1, 0.2), 4.9, 83, yd + 8, 50)), key(ka, orb(pair(['O1', 'X1'], 1.1, 0.2), 4.5, 83, yd, 50), 'out'), key(d, orb(pair(['O1', 'X1'], 1.1, 0.2), 4.3, 83, yd - 6, 50), 'linear')]
    camR = [key(0, orb(pair(['O3', 'X3'], 1.2, 0.2), 4.9, 83, y0 + 8, 50)), key(ka, orb(pair(['O3', 'X3'], 1.2, 0.2), 4.5, 83, y0, 50), 'out'), key(d, orb(pair(['O3', 'X3'], 1.2, 0.2), 4.3, 83, y0 - 6, 50), 'linear')]
    shots.append({'id': sh, 'name': '05 COMPARISON: left DISRUPTIVE / right FLAGRANT to the contact, freeze; 2 FT + ball both; DQ count', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rmD,
                  'camera': camL,
                  'ov3': [ov('nfContact', ka, d, player='X1', hand=1, at=PD, color=ORANGE, size=0.75), ov('nfOutline', ka, d, player='X1', color=ORANGE, at=PD)],
                  'split': {'play': 'F', 'remap': rmF, 'dir': 'h', 'ratio': 0.5, 'seam': 'brand', 'camera': camR,
                            'ov3': [ov('nfContact', ka, d, player='X3', hand=0, at=PF, color=RED, size=0.75), ov('nfOutline', ka, d, player='X3', color=RED, at=PF)]},
                  'screen': [{'type': 'nfCompare', 'y': 150, 'ftAt': r3(t_ft), 'gdAt': r3(t_gd), 'gdY': 1478,
                              'note': 'Both still count as personal fouls · non-shooting fouls shown', 'noteAt': r3(t_note), 'from': 0.0, 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.32)
    sfx_at(cuts[sh] + ka, 'dis_contact', 0.3)
    sfx_at(cuts[sh] + ka + 0.03, 'fla_contact', 0.3)
    sfx_at(cuts[sh] + t_ft, 'ft_chime', 0.45)
    sfx_at(cuts[sh] + t_gd, 'gd_no', 0.32)
    sfx_at(cuts[sh] + t_gd + 0.14, 'gd_yes', 0.5)

    # ------------------------------------------------------------ 06 COUNTER
    sh, d = 'out', dur['out']
    t1, t2, to_ = L(wd('out', 0) - 0.04, sh), L(wd('out', 2) - 0.04, sh), L(wd('out', 5) - 0.04, sh)
    EV.update(dq=cuts[sh] + to_)
    shots.append({'id': sh, 'name': '06 COUNTER: FLAGRANT 1, FLAGRANT 2, DISQUALIFIED', 'at': r3(cuts[sh]), 'play': 'F', 'remap': [[0, PF], [d, PF]],
                  'camera': [key(0, orb(pair(['O3', 'X3'], 1.3, 0.2), ds, 84, y0 - 10, 44)), key(d, orb(pair(['O3', 'X3'], 1.3, 0.2), ds - 0.4, 84, y0 - 18, 42), 'linear')],
                  'ov3': [ov('nfOutline', 0.0, d, player='X3', color=RED, at=PF)],
                  'screen': [{'type': 'scrim', 'opacity': 0.6, 'from': 0.0, 'to': r3(d)},
                             {'type': 'nfCounter', 'y': 330, 'ticks': [r3(t1), r3(t2)], 'outAt': r3(to_), 'rule': '2 FLAGRANTS = GAME DISQUALIFICATION', 'from': 0.0, 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.28)
    sfx_at(cuts[sh] + t1, 'tick_hit', 0.45)
    sfx_at(cuts[sh] + t2, 'tick_hit', 0.5)
    sfx_at(cuts[sh] + to_, 'dq_hit', 0.6)

    # ------------------------------------------------------------ 07 END (medium shot of the flagrant freeze, side)
    sh, d = 'end', dur['end']
    t_line = 0.75
    t_logo = r3(d - 1.25)
    shots.append({'id': sh, 'name': '07 END: both classifications, DIFFERENT FOULS. DIFFERENT CONSEQUENCES., E2A logo', 'at': r3(cuts[sh]), 'play': 'F', 'remap': [[0, PF], [d, PF]],
                  'camera': [key(0, orb(pair(['O3', 'X3'], 1.2, 0.2), 5.6, 82, y0 + 22, 46)), key(d, orb(pair(['O3', 'X3'], 1.2, 0.2), 5.0, 82, y0 + 8, 46), 'linear')],
                  'screen': [{'type': 'scrim', 'opacity': 0.5, 'from': 0.0, 'to': r3(d)},
                             {'type': 'nfEnd2', 'y': 190, 'lineAt': t_line, 'from': 0.05, 'to': r3(d)},
                             {'type': 'logo', 'big': False, 'y': 1500, 'width': 250, 'from': t_logo, 'to': r3(d)}]})
    sfx_at(cuts[sh], 'transition', 0.32)
    sfx_at(cuts[sh] + t_line, 'cat_a', 0.25)
    sfx_at(cuts[sh] + t_logo, 'shimmer', 0.3)

    ep = {'id': 'e2a-euroleague-new-fouls-2026-v02', 'title': "EUROLEAGUE'S NEW FOUL RULES: DISRUPTIVE VS FLAGRANT (V02)", 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('end')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': SUBS, 'rrSubs': True, 'subtitleY': 1290, 'subtitleSize': 58,
          'subtitleHide': [], 'subtitleYAt': [[r3(cuts['cats']), r3(cuts['disW']), 1010]], 'gradeBottom': 0.3, 'shots': shots, 'plays': PL}
    if voice_mix:
        ep['voiceMix'] = voice_mix
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(v) for k, v in cuts.items()}, 'dur': dur, 'speeds': SP,
                             'events': {k: r3(v) for k, v in EV.items()}, 'sfx': SFX,
                             'dip': [r3(EV['fla_freeze'] - 0.05), r3(EV['fla_freeze'] + 1.0)]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'newfouls', 'words.json'))
    ap.add_argument('--voice', default='newfouls/voice.wav')
    ap.add_argument('--out', required=True)
    ap.add_argument('--voice-mix', help='e.g. newfouls2/mix.final.wav')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.voice_mix)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta, indent=1))
