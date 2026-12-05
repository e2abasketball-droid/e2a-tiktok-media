#!/usr/bin/env python3
"""E2A SPORTS - EUROLEAGUE'S NEW FOUL RULES: DISRUPTIVE VS FLAGRANT (owner brief 2026-12-04 23:47Z). English, E2A.
Two original plays (tactical/plays/nf-dis.json, nf-fla.json, generator tactical/specs/_gen-newfouls.py), composition
Tactical3DNewFouls (local copy src/t3d/newfouls/Tactical3DNF.tsx, effects nffx3d.tsx, graphics nfScreen.tsx).
 01 HOOK     the flagrant contact, freeze + punch-in, gold contact glow; UNSPORTSMANLIKE FOUL label struck out
 02 CATS     split freeze of both contacts; EUROLEAGUE 2026-27 SEASON + FIBA rulebook date chip; DISRUPTIVE / FLAGRANT
 03 DIS      fast break wide (transition arrow) -> slow approach -> grab freeze (orange glow, halo) -> replay
 04 FLA      drive -> slow approach -> high-arm freeze (red pulse, halo, music dip) -> 3/4 slow replay of the reaction
 05 PENALTY  split freeze, same scale: 2 FREE THROWS + POSSESSION, then COUNTS TOWARD DISQUALIFICATION NO / YES
 06 COUNTER  FLAGRANT 1 -> FLAGRANT 2 -> DISQUALIFIED (silhouette fades)
 07 END      DID YOU KNOW EUROLEAGUE CHANGED THIS? + EuroLeague logo + small E2A logo
  python3 tactical/episodes/_gen-newfouls.py --out props.json [--voice-mix newfouls/mix.final.wav]"""
import argparse, json, math, os

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(D))
PL = {'D': json.load(open(os.path.join(T, 'tactical', 'plays', 'nf-dis.json'))),
      'F': json.load(open(os.path.join(T, 'tactical', 'plays', 'nf-fla.json')))}
GRAB = PL['D']['marks']['grab']
HIT = PL['F']['marks']['contact']
GOLD, WHITE, ORANGE, RED = '#E9C46A', '#FFFFFF', '#F28C28', '#E5483A'
LINES = [('hook', 'EuroLeague has officially replaced the old UNSPORTSMANLIKE foul.'),
         ('cats', 'For the twenty-six, twenty-seven season, there are two new categories... DISRUPTIVE... and FLAGRANT.'),
         ('dis', 'A disruptive foul stops the play unfairly. Like grabbing a player to kill a fast break.'),
         ('fla', 'A flagrant foul goes further. Reckless, dangerous, or excessive contact.'),
         ('pen', 'In these situations, both mean TWO free throws, plus possession.'),
         ('gd', 'But only FLAGRANT fouls count toward disqualification.'),
         ('out', "Two flagrant fouls... and you're OUT."),
         ('end', 'Did you know EuroLeague changed this?')]
SUBS = [4, 4, 5, 5, 3, 3, 4, 4, 5, 5, 2, 3, 3, 5, 2, 4, 3, 3, 3, 4, 2]
norm = lambda s: ''.join(c for c in s.lower() if c.isalnum())
r3 = lambda x: round(x, 3)
orb = lambda tg, dist, pitch, yaw=0, fov=46: {'type': 'orbit', 'target': tg, 'dist': dist, 'pitch': pitch, 'yaw': yaw, 'fov': fov}
fol = lambda ids, z=1.05, win=0.6: {'follow': ids, 'z': z, 'window': win}
key = lambda at, rig, ease=None: {'at': r3(at), 'rig': rig, **({'ease': ease} if ease else {})}
ov = lambda typ, fr, to, **k: {'type': typ, 'from': r3(fr), 'to': r3(to), **k}


def line_words(words, lines):
    res, i = {}, 0
    for k, text in lines:
        n = len(text.split())
        seg = words[i:i + n]
        assert [norm(w['text']) for w in seg] == [norm(x) for x in text.split()], (k, [w['text'] for w in seg])
        res[k] = seg
        i += n
    return res, i


def speeds(remap, tag):
    out = []
    for (a, pa), (b, pb) in zip([x[:2] for x in remap], [x[:2] for x in remap[1:]]):
        if pb != pa:
            sp = (pb - pa) / (b - a)
            assert 0.08 <= sp <= 1.25, ('playback speed', tag, a, b, round(sp, 3))
            out.append(round(sp, 2))
        else:
            out.append(0)
    return out


def build(words, voice, voice_mix=None):
    W, n = line_words(words, LINES)
    assert n == len(words) and sum(SUBS) == len(words), (n, len(words), sum(SUBS))
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    we = lambda k, i: W[k][i]['end']
    t_end = r3(e0('end') + 1.25)
    # cuts (absolute): the disruptive / flagrant sections get their own wide + freeze + replay sub-shots
    c_grab = wd('dis', 8) + 0.04                       # "grabbing"
    c_hit = wd('fla', 5) - 0.12                        # just before "Reckless,"
    cuts = {'hook': 0.0, 'cats': s0('cats') - 0.18, 'disW': s0('dis') - 0.2, 'disF': c_grab - 1.15, 'disR': wd('dis', 11) - 0.05,
            'flaW': s0('fla') - 0.25, 'flaF': c_hit - 1.0, 'flaR': we('fla', 6) + 0.02, 'pen': s0('pen') - 0.2, 'out': s0('out') - 0.3,
            'end': s0('end') - 0.25}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda t, sh: r3(t - cuts[sh])                 # absolute -> shot-local
    shots, SP, EV, SFX = [], {}, {}, []
    sfx_at = lambda t_abs, name, vol: SFX.append((r3(t_abs), name, vol))

    # ---------------------------------------------------------------- 01 HOOK (flagrant contact, freeze, old label struck)
    sh, d = 'hook', dur['hook']
    tf = 0.62                                          # freeze on the contact frame (palm on the chest), 0.62 s in
    PF = r3(HIT + 0.05)
    rm = [[0, r3(PF - tf * 0.92)], [tf, PF], [d, PF]]
    SP[sh] = speeds(rm, sh)
    t_lab = tf + 0.12
    t_strike = L(wd('hook', 6) + 0.35, sh)              # during "UNSPORTSMANLIKE"
    EV.update(hook_freeze=tf, hook_strike=t_strike)
    cH0 = orb(fol(['O3', 'X3'], 1.25), 5.6, 82, 112, 44)
    cH1 = orb(fol(['O3', 'X3'], 1.35), 4.3, 84, 106, 40)
    shots.append({'id': sh, 'name': '01 HOOK: contact freeze, UNSPORTSMANLIKE struck out', 'at': 0.0, 'play': 'F', 'remap': rm,
                  'camera': [key(0, cH0), key(tf, cH1, 'out'), key(d, orb(fol(['O3', 'X3'], 1.38), 3.9, 84, 102, 39), 'linear')],
                  'ov3': [ov('nfContact', tf, d, player='X3', hand=0, at=PF, color=GOLD)],
                  'screen': [{'type': 'flash', 'from': r3(tf), 'to': r3(tf + 0.16), 'strength': 0.3},
                             {'type': 'punch', 'from': r3(tf), 'to': r3(tf + 0.25)},
                             {'type': 'nfSeason', 'y': 150, 'text': 'RULE CHANGE', 'from': 0.12, 'to': r3(d)},
                             {'type': 'nfStrike', 'y': 1460, 'strikeAt': r3(t_strike), 'from': r3(t_lab), 'to': r3(d)}]})
    sfx_at(tf, 'hook_hit', 0.6)
    sfx_at(t_strike, 'strike', 0.45)

    # ---------------------------------------------------------------- 02 CATEGORIES (split freeze of both contacts)
    sh, d = 'cats', dur['cats']
    t_season = L(wd('cats', 4), sh)                     # "season,"
    t_date = t_season + 0.75
    t_l, t_r = L(wd('cats', 10) - 0.04, sh), L(wd('cats', 12) - 0.04, sh)   # "DISRUPTIVE", "FLAGRANT"
    rmD = [[0, r3(GRAB + 0.02)], [d, r3(GRAB + 0.02)]]
    rmF = [[0, PF], [d, PF]]
    shots.append({'id': sh, 'name': '02 CATEGORIES: DISRUPTIVE / FLAGRANT over both contact freezes', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rmD,
                  'camera': [key(0, orb(fol(['O1', 'X1'], 1.1, 0.2), 4.7, 82, -128, 46)), key(d, orb(fol(['O1', 'X1'], 1.1, 0.2), 4.3, 83, -138, 46), 'linear')],
                  'ov3': [ov('nfContact', 0.0, d, player='X1', hand=1, at=r3(GRAB + 0.02), color=ORANGE, size=0.8)],
                  'split': {'play': 'F', 'remap': rmF, 'dir': 'h', 'ratio': 0.5, 'seam': 'brand',
                            'camera': [key(0, orb(fol(['O3', 'X3'], 1.3, 0.2), 4.6, 83, 112, 46)), key(d, orb(fol(['O3', 'X3'], 1.3, 0.2), 4.2, 84, 102, 46), 'linear')],
                            'ov3': [ov('nfContact', 0.0, d, player='X3', hand=0, at=PF, color=RED, size=0.8)]},
                  'screen': [{'type': 'nfSeason', 'y': 150, 'text': '2026–27 SEASON', 'date': 'FIBA RULEBOOK · EFFECTIVE OCT 1, 2026', 'dateAt': r3(t_date), 'from': r3(max(0.05, t_season - 0.35)), 'to': r3(d)},
                             {'type': 'nfCats', 'y': 1470, 'leftAt': r3(t_l), 'rightAt': r3(t_r), 'from': r3(t_l - 0.05), 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.35)
    sfx_at(cuts[sh] + t_l, 'cat_a', 0.42)
    sfx_at(cuts[sh] + t_r, 'cat_b', 0.48)

    # ---------------------------------------------------------------- 03 DISRUPTIVE
    sh, d = 'disW', dur['disW']
    p_end = r3(GRAB - 0.95)
    rm = [[0, r3(max(0.0, p_end - d * 0.98))], [d, p_end]]
    SP[sh] = speeds(rm, sh)
    shots.append({'id': sh, 'name': '03a DISRUPTIVE wide: the fast break, nobody between O1 and the basket', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rm,
                  'camera': [key(0, orb(fol(['O1', 'X1'], 1.0, 0.8), 11.5, 70, -32, 50)), key(d, orb(fol(['O1', 'X1'], 1.0, 0.8), 9.8, 72, -55, 48), 'inOut')],
                  'ov3': [ov('nfArrow', 0.25, d, player='O1', at=r3(rm[0][1] + 0.3), toward=[0.0, 2.6], len=6.5, color=ORANGE)],
                  'screen': [{'type': 'rrKicker', 'text': 'FAST BREAK', 'y': 230, 'size': 60, 'from': 0.25, 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.3)
    sh, d = 'disF', dur['disF']
    t_c = L(c_grab, sh)                                 # contact on "grabbing"
    t_sub = L(wd('dis', 12) - 0.05, sh)                 # "kill"
    p0 = r3(GRAB - 0.95)
    rm = [[0, p0], [t_c, r3(GRAB + 0.02), 'out'], [d, r3(GRAB + 0.02)]]
    SP[sh] = speeds(rm, sh)
    EV['dis_contact'] = cuts[sh] + t_c
    cF0 = orb(fol(['O1', 'X1'], 1.05, 0.5), 6.4, 80, -118, 46)
    cF1 = orb(fol(['O1', 'X1'], 1.1, 0.3), 4.2, 83, -132, 42)
    shots.append({'id': sh, 'name': '03b DISRUPTIVE: X1 closes in, grabs: freeze, orange glow, label', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rm,
                  'camera': [key(0, cF0), key(t_c, cF1, 'out'), key(d, orb(fol(['O1', 'X1'], 1.1, 0.3), 3.9, 83, -138, 41), 'linear')],
                  'ov3': [ov('nfContact', t_c, d, player='X1', hand=1, at=r3(GRAB + 0.02), color=ORANGE),
                          ov('nfHalo', t_c, d, player='X1', color=ORANGE, at=r3(GRAB + 0.02)),
                          ov('nfArrow', t_c + 0.1, d, player='O1', at=r3(GRAB + 0.02), toward=[0.0, 1.0], len=2.6, color=ORANGE)],
                  'screen': [{'type': 'freeze', 'label': '', 'from': r3(t_c), 'to': r3(d)},
                             {'type': 'flash', 'from': r3(t_c), 'to': r3(t_c + 0.14), 'strength': 0.22},
                             {'type': 'punch', 'from': r3(t_c), 'to': r3(t_c + 0.25)},
                             {'type': 'nfLabel', 'y': 200, 'text': 'DISRUPTIVE FOUL', 'tone': 'orange', 'from': r3(t_c + 0.05), 'to': r3(d)}]})
    sfx_at(cuts[sh] + t_c, 'dis_contact', 0.55)
    sfx_at(cuts[sh] + t_c + 0.02, 'freeze', 0.3)
    sh, d = 'disR', dur['disR']
    rm = [[0, r3(GRAB - 0.35)], [d, r3(min(GRAB - 0.35 + d * 0.42, PL['D']['duration']))]]
    SP[sh] = speeds(rm, sh)
    t_rc = r3((GRAB - rm[0][1]) / 0.42)
    t_sub = L(wd('dis', 12) - 0.05, sh)                 # "kill"
    shots.append({'id': sh, 'name': '03c DISRUPTIVE replay 0.42x (other angle): the grab stops his progress', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rm,
                  'camera': [key(0, orb(fol(['O1', 'X1'], 1.0, 0.4), 5.0, 82, -158, 44)), key(d, orb(fol(['O1', 'X1'], 1.0, 0.4), 4.4, 83, -170, 42), 'linear')],
                  'ov3': [ov('nfContact', t_rc, d, player='X1', hand=1, at=r3(GRAB + 0.05), color=ORANGE, size=0.75),
                          ov('nfHalo', 0.0, d, player='X1', color=ORANGE)],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3},
                             {'type': 'nfLabel', 'y': 200, 'text': 'DISRUPTIVE FOUL', 'tone': 'orange', 'sub': 'STOPS THE FAST BREAK', 'subAt': r3(t_sub), 'from': 0.0, 'to': r3(d)},
                             {'type': 'chip', 'text': 'NO PLAY ON THE BALL', 'tone': 'gold', 'align': 'center', 'size': 44, 'y': 1480, 'from': r3(t_rc - 0.1), 'to': r3(d)}]})
    sfx_at(cuts[sh], 'rewind', 0.3)
    sfx_at(cuts[sh] + t_rc, 'dis_contact', 0.3)

    # ---------------------------------------------------------------- 04 FLAGRANT
    sh, d = 'flaW', dur['flaW']
    p_end = r3(HIT - 0.55)
    rm = [[0, r3(max(0.0, p_end - d * 0.98))], [d, p_end]]
    SP[sh] = speeds(rm, sh)
    shots.append({'id': sh, 'name': '04a FLAGRANT wide: the drive from the right wing', 'at': r3(cuts[sh]), 'play': 'F', 'remap': rm,
                  'camera': [key(0, orb(fol(['O3', 'X3'], 1.0, 0.6), 9.0, 74, 58, 48)), key(d, orb(fol(['O3', 'X3'], 1.05, 0.6), 7.6, 77, 78, 46), 'inOut')],
                  'screen': [{'type': 'rrKicker', 'text': 'THE DRIVE', 'y': 230, 'size': 60, 'from': 0.2, 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.3)
    sh, d = 'flaF', dur['flaF']
    t_c = L(c_hit, sh)
    t_sub = L(wd('fla', 8) - 0.05, sh)                  # "excessive"
    p0 = r3(HIT - 0.55)
    rm = [[0, p0], [t_c, PF, 'out'], [d, PF]]
    SP[sh] = speeds(rm, sh)
    EV['fla_contact'] = cuts[sh] + t_c
    shots.append({'id': sh, 'name': '04b FLAGRANT: high arm into the upper chest: freeze, red pulse, label', 'at': r3(cuts[sh]), 'play': 'F', 'remap': rm,
                  'camera': [key(0, orb(fol(['O3', 'X3'], 1.2, 0.5), 5.8, 82, 96, 44)), key(t_c, orb(fol(['O3', 'X3'], 1.35, 0.3), 4.1, 84, 108, 40), 'out'),
                             key(d, orb(fol(['O3', 'X3'], 1.38, 0.3), 3.8, 84, 113, 39), 'linear')],
                  'ov3': [ov('nfContact', t_c, d, player='X3', hand=0, at=PF, color=RED, size=0.9),
                          ov('nfHalo', t_c, d, player='X3', color=RED, at=PF)],
                  'screen': [{'type': 'freeze', 'label': '', 'from': r3(t_c), 'to': r3(d)},
                             {'type': 'flash', 'from': r3(t_c), 'to': r3(t_c + 0.16), 'strength': 0.3, 'color': 'rgba(229,72,58,0.9)'},
                             {'type': 'punch', 'from': r3(t_c), 'to': r3(t_c + 0.25)},
                             {'type': 'tint', 'color': 'rgba(229,72,58,0.9)', 'strength': 0.35, 'from': r3(t_c), 'to': r3(min(d, t_c + 0.9))},
                             {'type': 'nfLabel', 'y': 200, 'text': 'FLAGRANT FOUL', 'tone': 'red', 'from': r3(t_c + 0.05), 'to': r3(d)}]})
    sfx_at(cuts[sh] + t_c, 'fla_contact', 0.65)
    sh, d = 'flaR', dur['flaR']
    rm = [[0, r3(HIT - 0.3)], [d, r3(min(HIT - 0.3 + d * 0.4, PL['F']['duration']))]]
    SP[sh] = speeds(rm, sh)
    t_rc = r3(0.3 / 0.4)
    t_sub = L(wd('fla', 8) - 0.05, sh)                  # "excessive"
    shots.append({'id': sh, 'name': '04c FLAGRANT replay 0.4x, 3/4 view: contact, then the reaction', 'at': r3(cuts[sh]), 'play': 'F', 'remap': rm,
                  'camera': [key(0, orb(fol(['O3', 'X3'], 1.1, 0.5), 4.9, 82, 148, 44)), key(d, orb(fol(['O3', 'X3'], 1.1, 0.5), 4.5, 83, 160, 42), 'linear')],
                  'ov3': [ov('nfContact', t_rc, d, player='X3', hand=0, at=PF, color=RED, size=0.7),
                          ov('nfHalo', 0.0, d, player='X3', color=RED)],
                  'screen': [{'type': 'rewind', 'from': 0.0, 'to': 0.3},
                             {'type': 'nfLabel', 'y': 200, 'text': 'FLAGRANT FOUL', 'tone': 'red', 'sub': 'RECKLESS / EXCESSIVE CONTACT', 'subAt': r3(t_sub), 'from': 0.0, 'to': r3(d)},
                             {'type': 'chip', 'text': 'NOT A BASKETBALL PLAY', 'tone': 'red', 'align': 'center', 'size': 44, 'y': 1480, 'from': r3(t_rc + 0.1), 'to': r3(d)}]})
    sfx_at(cuts[sh], 'rewind', 0.3)
    sfx_at(cuts[sh] + t_rc, 'fla_contact', 0.32)

    # ---------------------------------------------------------------- 05 PENALTY + DISQUALIFICATION COUNT (split, same scale)
    sh, d = 'pen', dur['pen']
    t_ft = L(wd('pen', 5) - 0.05, sh)                   # "TWO"
    t_gd = L(wd('gd', 2) - 0.05, sh)                    # "FLAGRANT"
    t_note = L(we('gd', 6) - 0.2, sh)
    camL = [key(0, orb(fol(['O1', 'X1'], 1.0, 0.2), 6.2, 82, -128, 44)), key(d, orb(fol(['O1', 'X1'], 1.0, 0.2), 5.7, 82, -134, 44), 'linear')]
    camR = [key(0, orb(fol(['O3', 'X3'], 1.1, 0.2), 6.2, 82, 112, 44)), key(d, orb(fol(['O3', 'X3'], 1.1, 0.2), 5.7, 82, 106, 44), 'linear')]
    shots.append({'id': sh, 'name': '05 PENALTY: 2 FT + possession (non-shooting, both) / counts toward disqualification NO / YES', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rmD,
                  'camera': camL,
                  'ov3': [ov('nfHalo', 0.0, d, player='X1', color=ORANGE, at=r3(GRAB + 0.02))],
                  'split': {'play': 'F', 'remap': rmF, 'dir': 'h', 'ratio': 0.5, 'seam': 'brand', 'camera': camR,
                            'ov3': [ov('nfHalo', 0.0, d, player='X3', color=RED, at=PF)]},
                  'screen': [{'type': 'scrim', 'opacity': 0.25, 'from': 0.0, 'to': r3(d)},
                             {'type': 'nfPenalty', 'y': 150, 'ftAt': r3(t_ft), 'gdAt': r3(t_gd), 'gdY': 1470,
                              'note': 'Non-shooting fouls shown · both still count as personal fouls', 'noteAt': r3(t_note), 'from': 0.0, 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.35)
    sfx_at(cuts[sh] + t_ft, 'ft_chime', 0.45)
    sfx_at(cuts[sh] + t_gd, 'gd_no', 0.35)
    sfx_at(cuts[sh] + t_gd + 0.12, 'gd_yes', 0.5)

    # ---------------------------------------------------------------- 06 COUNTER
    sh, d = 'out', dur['out']
    t1, t2, to_ = L(wd('out', 0) - 0.04, sh), L(wd('out', 2) - 0.04, sh), L(wd('out', 5) - 0.04, sh)
    rm = [[0, PF], [d, PF]]
    EV.update(dq=cuts[sh] + to_)
    shots.append({'id': sh, 'name': '06 COUNTER: FLAGRANT 1, FLAGRANT 2, DISQUALIFIED', 'at': r3(cuts[sh]), 'play': 'F', 'remap': rm,
                  'camera': [key(0, orb(fol(['O3', 'X3'], 1.3, 0.2), 4.4, 84, 120, 44)), key(d, orb(fol(['O3', 'X3'], 1.3, 0.2), 4.0, 84, 128, 42), 'linear')],
                  'screen': [{'type': 'scrim', 'opacity': 0.72, 'from': 0.0, 'to': r3(d)},
                             {'type': 'nfCounter', 'y': 330, 'ticks': [r3(t1), r3(t2)], 'outAt': r3(to_), 'rule': '2 FLAGRANTS = GAME DISQUALIFICATION', 'from': 0.0, 'to': r3(d)}]})
    sfx_at(cuts[sh], 'whoosh', 0.3)
    sfx_at(cuts[sh] + t1, 'tick_hit', 0.45)
    sfx_at(cuts[sh] + t2, 'tick_hit', 0.5)
    sfx_at(cuts[sh] + to_, 'dq_hit', 0.6)

    # ---------------------------------------------------------------- 07 END
    sh, d = 'end', dur['end']
    rm = [[0, r3(GRAB + 0.3)], [d, r3(min(PL['D']['duration'], GRAB + 0.3 + d * 0.35))]]
    SP[sh] = speeds(rm, sh)
    shots.append({'id': sh, 'name': '07 END: DID YOU KNOW EUROLEAGUE CHANGED THIS?', 'at': r3(cuts[sh]), 'play': 'D', 'remap': rm,
                  'camera': [key(0, orb(fol(['O1', 'X1'], 1.0, 0.4), 6.5, 80, -150, 46)), key(d, orb(fol(['O1', 'X1'], 1.0, 0.4), 7.2, 78, -200, 46), 'linear')],
                  'screen': [{'type': 'scrim', 'opacity': 0.45, 'from': 0.0, 'to': r3(d)},
                             {'type': 'nfEnd', 'y': 560, 'text': 'DID YOU KNOW EUROLEAGUE CHANGED THIS?', 'from': 0.05, 'to': r3(d)},
                             {'type': 'logo', 'big': False, 'y': 1180, 'width': 240, 'from': 0.4, 'to': r3(d)}]})
    sfx_at(cuts[sh], 'transition', 0.35)
    sfx_at(cuts[sh] + 0.4, 'shimmer', 0.3)

    ep = {'id': 'e2a-euroleague-new-fouls-2026-v01', 'title': "EUROLEAGUE'S NEW FOUL RULES: DISRUPTIVE VS FLAGRANT", 'fps': 30, 'voice': voice,
          'tail': r3(t_end - e0('end')), 'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': SUBS, 'rrSubs': True, 'subtitleY': 1290, 'subtitleSize': 58,
          'subtitleHide': [[r3(cuts['end']), t_end]], 'gradeBottom': 0.3, 'shots': shots, 'plays': PL}
    if voice_mix:
        ep['voiceMix'] = voice_mix
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(v) for k, v in cuts.items()}, 'dur': dur, 'speeds': SP,
                             'events': {k: r3(v) for k, v in EV.items()}, 'sfx': SFX,
                             'dip': [r3(EV['fla_contact'] - 0.05), r3(EV['fla_contact'] + 1.1)]}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', default=os.path.join(D, 'newfouls', 'words.json'))
    ap.add_argument('--voice', default='newfouls/voice.wav')
    ap.add_argument('--out', required=True)
    ap.add_argument('--voice-mix', help='e.g. newfouls/mix.final.wav')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.voice_mix)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps(meta, indent=1))
