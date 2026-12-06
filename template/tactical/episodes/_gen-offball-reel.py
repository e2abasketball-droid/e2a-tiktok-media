#!/usr/bin/env python3
"""E2A BASKETBALL - ONE SCREEN. TWO READS. (owner brief 2026-12-05 23:23Z) vertical 9:16 reel, 1080x1920, 30 fps, ~41 s.
Same reference and SAME validated plays as the 16:9 library episode "Off-ball screen to seal" (tactical/plays/obs-a-switch
= OPTION 1, the reference; obs-b-noswitch = OPTION 2, E2A addition, labelled). Identical up to marks.decide.
Composition Tactical3D (portrait). Court keeps the reference orientation: basket on the RIGHT, O2/O4 side at the TOP
(orbit yaw 90). Tactical camera from the O3/O5 sideline, ~15 m high (below the 17 m light rig), all ten players inside
the court band (y 330-1500); titles/chips in the top band, short subtitles in the bottom band.
Content frame: HOOK -> SETUP -> DECISION -> PAYOFF -> ALTERNATIVE -> COMPARISON.
  python3 tactical/episodes/_gen-offball-reel.py --words tactical/episodes/offball-reel/reel.words.json --voice offball-reel/voice.wav --out props.json"""
import argparse, importlib.util, json, os

D = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location('obs', os.path.join(D, '_gen-offball-seal.py'))
v = importlib.util.module_from_spec(_s)
_s.loader.exec_module(v)
PL, MA, MB, TD = v.PL, v.MA, v.MB, v.TD
GOLD, WHITE, RED = v.GOLD, v.WHITE, v.RED
r3, key, orb, inv, speeds = v.r3, v.key, v.orb, v.inv, v.speeds
mk, ring, route, lane, link, freeze = v.mk, v.ring, v.route, v.lane, v.link, v.freeze
SCREEN_FACING = v.SCREEN_FACING
LINES = [('hook', 'One screen. Two ways to punish the defence.'),
         ('space', 'First, two cuts to the basket, clearing the side. One passes to four and relocates towards the baseline.'),
         ('screen', 'Four passes it back and immediately sets an off-ball screen for three. Now, the defence has a decision to make.'),
         ('sw', 'If they switch, three takes the defender away.'),
         ('seal', 'Four seals inside, creating an easy passing window to the rim.'),
         ('ns', "If they stay with their players and three's defender gets caught behind, hit the cutter instead."),
         ('close', 'Same action. Different read. Follow for more European basketball.')]
TITLE_Y, CHIP_Y, CHIP2_Y, SUB_Y = 150, 300, 372, 1660
# cameras (portrait). TAC = E2A tactical vertical cam for this action (all ten in the court band)
TAC = orb([-0.8, 6.1, 0.0], 18.0, 26, 90, 64)     # E2A tactical vertical cam (court band ~430-1570 px, camera 16.2 m high)
TAC2 = orb([-0.7, 6.0, 0.0], 17.6, 26, 91, 64)
SCR = orb([1.6, 5.6, 0.6], 13.5, 42, 104, 62)        # diagonal on the screen (from the O3/O5 side)
SEAL = orb([1.2, 3.0, 1.0], 9.6, 50, 70, 60)          # interior position + catch + finish (baseline-side diagonal)
SEAL2 = orb([1.0, 2.6, 1.0], 8.8, 52, 62, 60)
CUT = orb([0.2, 3.2, 1.0], 10.5, 48, 80, 60)          # option 2: the cutter's lane
SPLIT = orb([-0.4, 5.4, 0.0], 12.6, 10, 90, 62)       # stacked comparison: identical camera and lens in both panels


def chip(text, fr, to, tone='gold', y=CHIP_Y, size=50, align='center'):
    return {'type': 'chip', 'text': text, 'tone': tone, 'align': align, 'size': size, 'from': r3(fr), 'to': r3(to), 'y': y}


def pin(p, text, fr, to, tone='white', size=34):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': -34}


def title(lines, gold, fr, to, y=TITLE_Y, size=104):
    return {'type': 'title', 'lines': lines, 'gold': gold, 'reveal': 'block', 'from': r3(fr), 'to': r3(to), 'y': y, 'size': size}


def line_words(words):
    res, i = {}, 0
    for k, text in LINES:
        n = len(text.split())
        seg = words[i:i + n]
        assert [w['text'] for w in seg] == text.split(), (k, [w['text'] for w in seg])
        res[k] = seg; i += n
    assert i == len(words)
    return res


def build(words, voice, music):
    W = line_words(words)
    s0 = lambda k: W[k][0]['start']
    e0 = lambda k: W[k][-1]['end']
    wd = lambda k, i: W[k][i]['start']
    t_end = r3(e0('close') + 2.6)
    cuts = {'hookA': 0.0, 'hookB': wd('hook', 2) - 0.12, 'space': s0('space') - 0.15, 'screen': s0('screen') - 0.15, 'opt1': s0('sw') - 0.2,
            'opt2': s0('ns') - 0.45, 'cmp': s0('close') - 0.2}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda k, i, sh: r3(wd(k, i) - cuts[sh])
    shots, SP, EV = [], {}, {}

    def add(sid, name, play, rm, cam, ov3, scr, lo=0.25, hi=1.25, split=None):
        SP[sid] = speeds(rm, lo, hi, sid)
        s = {'id': sid, 'name': name, 'at': r3(cuts[sid]), 'play': play, 'remap': [[r3(a), r3(b)] for a, b in rm], 'camera': cam,
             'ov3': ov3, 'screen': scr, 'sfx': []}
        if split:
            s['split'] = split
        shots.append(s)

    # 01a HOOK "One screen.": OPTION 1 payoff, O4 sealed inside catches -----------------------------------------------
    d = dur['hookA']
    rm = [[0, MA['catch'] - 0.75], [d, MA['catch'] + 0.25]]
    add('hookA', '01a HOOK: seal inside (option 1)', 'A', rm, [key(0, SEAL), key(d, SEAL2, 'linear')],
        [ring('O4', 0.0, d, GOLD, 0.95, True), ring('X3', 0.0, d, WHITE, 0.8), lane('O1', 'O4', 0.0, d, WHITE, 1.2)],
        [title(['ONE SCREEN.'], [], 0.0, d)], lo=0.2)
    # 01b HOOK "Two ways...": OPTION 2 payoff, O3 on the cut ------------------------------------------------------------
    d = dur['hookB']
    rm = [[0, MB['pass'] - 0.55], [d, MB['catch'] + 0.35]]
    add('hookB', '01b HOOK: hit the cutter (option 2)', 'B', rm, [key(0, CUT), key(d, orb([0.2, 3.0, 1.0], 9.8, 50, 76, 60), 'linear')],
        [ring('O3', 0.0, d, GOLD, 0.95, True), ring('X3', 0.0, d, RED, 0.8), lane('O1', 'O3', 0.0, d, WHITE, 1.2)],
        [{'type': 'flash', 'from': 0.0, 'to': 0.12}, title(['ONE SCREEN.', 'TWO READS.'], [1], 0.0, d)], lo=0.2)

    # 02 CREATING SPACE: O2 cut (X2 follows), vacated side, O1 advances, passes to O4, relocates; O3/O5 at the same time ----
    d = dur['space']
    t_cl, t_p = L('space', 6, 'space'), L('space', 9, 'space')       # "clearing", "One passes"
    rm = [[0, 0.5], [t_cl + 0.2, MA['o2arrive'] - 0.1], [t_p - 0.1, MA['pass1'] - 0.2], [d, MA['o1baseline'] + 0.15]]
    tA = inv(rm, MA['o2arrive'] - 0.1)
    t_p1 = inv(rm, MA['pass1'])
    o3 = [route('O3', 2.9, MA['o1baseline'] + 0.1, inv(rm, 2.9), d, WHITE, True), route('O5', 2.9, MA['o1baseline'] + 0.1, inv(rm, 2.9), d, WHITE, True)]
    add('space', '02 CREATING SPACE: clear the side, pass and relocate', 'A', rm, [key(0, TAC), key(d, TAC2, 'linear')],
        [mk('O2', 0.0, tA + 0.6), route('O2', 0.6, MA['o2arrive'], 0.1, tA + 0.8, GOLD, False), route('X2', 0.6, MA['o2arrive'], 0.3, tA + 0.8, WHITE, True),
         {'type': 'ghost', 'player': 'O2', 't': 0.62, 'color': GOLD, 'link': True, 'from': r3(tA - 0.3), 'to': r3(t_p1 + 0.4)},
         {'type': 'openSpace', 'at': [4.6, 6.7], 'r': 1.2, 'rx': 1.6, 'angle': 0.6, 'color': GOLD, 'from': r3(tA - 0.4), 'to': r3(t_p1)},
         mk('O1', 0.0, d), route('O1', MA['o2arrive'] - 0.2, MA['o1baseline'], tA - 0.2, d, GOLD, False),
         lane('O1', 'O4', t_p1 - 0.4, inv(rm, MA['catch1']) + 0.4, WHITE, 1.1), mk('O4', t_p1 - 0.3, d), *o3],
        [chip('CLEAR THE SIDE', 0.2, t_p - 0.2), chip('PASS & RELOCATE', t_p - 0.1, d),
         pin('O2', 'O2', 0.2, tA + 0.4, 'gold', 30), pin('O1', 'O1', 0.4, d, 'gold', 30)], lo=0.2)

    # 03 SETTING THE SCREEN: return pass, O4 sets the off-ball screen on X3 at the reference angle; freeze: READ THE DEFENCE
    d = dur['screen']
    t_sets, t_now = L('screen', 6, 'screen'), L('screen', 12, 'screen')   # "sets", "Now,"
    pa = MA['o1baseline'] + 0.15
    rm = [[0, pa], [t_sets, MA['catch2'] + 0.2], [t_now - 0.2, TD - 0.06], [d - 0.5, TD - 0.06], [d, TD - 0.03]]
    tss = inv(rm, MA['screenSet'])
    tfz = t_now - 0.2
    add('screen', '03 SETTING THE SCREEN + DECISION', 'A', rm, [key(0, TAC2), key(t_sets, TAC2), key(tss, SCR, 'inOut'), key(d, SCR)],
        [mk('O4', 0.0, d), mk('O1', 0.0, d), mk('O3', t_sets - 0.4, d), mk('X3', tss - 0.2, d), mk('X4', tss - 0.2, d),
         lane('O4', 'O1', inv(rm, MA['pass2']) - 0.35, inv(rm, MA['catch2']) + 0.3, WHITE, 1.0),
         route('O4', MA['catch2'] - 0.4, MA['screenSet'], t_sets - 0.4, tss + 0.6, GOLD, False),
         route('O2', MA['pass2'], MA['screenSet'] + 0.2, t_sets - 0.4, tss + 0.6, WHITE, True),
         {'type': 'screen', 'player': 'O4', 'n': 1, 'facing': SCREEN_FACING, 'from': r3(tss - 0.25), 'to': r3(d)},
         ring('X3', tss - 0.1, d, RED, 0.85), ring('X4', tfz, d, WHITE, 0.85),
         link('X3', 'O3', tfz + 0.2, d, WHITE), link('X4', 'O4', tfz + 0.35, d, WHITE)],
        [chip('OFF-BALL SCREEN', tss - 0.25, tfz), pin('X3', 'X3', tss, d, 'red', 30), pin('X4', 'X4', tfz + 0.1, d, 'white', 30),
         freeze(tfz, d, 'READ'), chip('READ THE DEFENCE', tfz, d, 'gold', CHIP_Y, 56)], lo=0.0)

    # 04 OPTION 1 - SWITCH: assignments swap (slow), O3 drags X4 away, O4 seals X3, window, pass, finish ---------------
    d = dur['opt1']
    t_aw, t_se, t_win = L('sw', 7, 'opt1'), L('seal', 0, 'opt1'), L('seal', 6, 'opt1')   # "away.", "Four seals", "passing"
    rm = [[0, TD - 0.03], [0.35, TD], [t_aw + 0.25, MA['o3low'] - 0.4], [t_se + 0.6, MA['sealGo'] + 0.3], [t_win - 0.1, MA['pass'] - 0.02],
          [t_win + 0.45, MA['pass'] - 0.02], [t_win + 1.25, MA['catch'] + 0.1], [d, min(PL['A']['duration'] - 0.05, MA['make'] + 0.25)]]
    tsw = inv(rm, MA['switch'])
    tpz = t_win - 0.1
    tct = inv(rm, MA['catch'])
    EV['opt1_switch_speed'] = r3((MA['o3low'] - 0.4 - TD) / (t_aw + 0.25 - 0.35))
    add('opt1', '04 OPTION 1: switch -> seal inside -> pass -> finish', 'A', rm,
        [key(0, SCR), key(t_aw, TAC2, 'inOut'), key(t_se + 0.3, SEAL, 'inOut'), key(d, SEAL2, 'linear')],
        [mk('O3', 0.0, t_se + 0.6), mk('O4', 0.0, d), ring('X3', 0.0, tct, RED, 0.85), ring('X4', 0.0, t_se + 0.6, WHITE, 0.85),
         link('X3', 'O3', 0.0, tsw), link('X4', 'O4', 0.0, tsw),
         link('X4', 'O3', tsw + 0.1, t_se + 0.8, GOLD), link('X3', 'O4', tsw + 0.1, tct, GOLD),
         route('O3', TD, MA['o3low'], 0.3, t_se + 0.6, GOLD, False), route('X4', TD + 0.2, MA['o3low'], 0.45, t_se + 0.6, WHITE, True),
         ring('O4', t_se, d, GOLD, 0.95, True), route('O4', MA['sealGo'] - 0.2, MA['catch'], t_se + 0.2, tct, GOLD, False),
         {'type': 'openSpace', 'at': [1.05, 3.35], 'r': 0.7, 'rx': 1.0, 'angle': 0.4, 'color': GOLD, 'from': r3(t_se + 0.5), 'to': r3(tct + 0.2)},
         lane('O1', 'O4', tpz, tct + 0.3, WHITE, 1.25)],
        [chip('OPTION 1 — SWITCH', 0.0, d, 'gold', CHIP_Y, 50), chip('IF THEY SWITCH', 0.1, t_se, 'white', CHIP2_Y, 44),
         pin('X4', 'X4 → O3', tsw + 0.2, t_se + 0.5, 'white', 30), pin('X3', 'X3 → O4', tsw + 0.3, t_se + 0.5, 'red', 30),
         {'type': 'micro', 'text': 'SLOW MOTION', 'y': 1540, 'from': 0.35, 'to': r3(t_aw + 0.25)},
         chip('SEAL INSIDE', t_se + 0.1, d, 'white', CHIP2_Y, 50), freeze(tpz, t_win + 0.45, 'WINDOW')], lo=0.0)

    # 05 OPTION 2 - NO SWITCH: tactical rewind to the screen, X3 caught behind, X4 stays, O1 hits the cutter -------------
    d = dur['opt2']
    t_beh, t_hit = L('ns', 11, 'opt2'), L('ns', 12, 'opt2')   # "behind,", "hit"
    rm = [[0, MA['make'] + 0.2], [0.4, TD - 0.4], [0.75, TD - 0.4], [t_beh + 0.2, MB['trail'] + 0.05], [t_hit + 0.1, MB['pass'] - 0.02],
          [t_hit + 0.5, MB['pass'] - 0.02], [d - 0.25, MB['make'] + 0.35], [d, MB['make'] + 0.45]]
    # the first segment is the tactical rewind (reverse motion, A's end back to the screen); it plays play B from 0.4 s
    rm_b = [[0, TD - 0.4]] + rm[2:]
    rm_b = [[0, TD - 0.4], [0.75, TD - 0.4]] + rm[3:]
    tct2 = inv(rm_b, MB['catch'])
    add('opt2', '05 OPTION 2: no switch -> X3 caught behind -> hit the cutter', 'B', rm_b,
        [key(0, TAC2), key(t_beh, TAC2), key(t_hit + 0.3, CUT, 'inOut'), key(d, orb([0.2, 3.0, 1.0], 9.8, 50, 76, 60), 'linear')],
        [mk('O3', 0.0, d), mk('O4', 0.0, d), ring('X3', 0.3, d, RED, 0.85), ring('X4', 0.3, tct2, WHITE, 0.85),
         link('X3', 'O3', 0.4, tct2), link('X4', 'O4', 0.5, tct2),
         {'type': 'ghost', 'player': 'O3', 't': TD, 'color': GOLD, 'link': True, 'from': 0.0, 'to': 0.9},
         route('O3', TD, MB['catch'], 0.8, tct2 + 0.3, GOLD, False), route('X3', TD, MB['catch'], 0.9, tct2 + 0.3, RED, True),
         {'type': 'openSpace', 'at': [-0.3, 3.9], 'r': 0.7, 'rx': 1.3, 'angle': 0.9, 'color': GOLD, 'from': r3(t_beh - 0.4), 'to': r3(tct2)},
         lane('O1', 'O3', t_hit + 0.1, tct2 + 0.3, WHITE, 1.25), ring('X5', t_hit + 0.4, d, WHITE, 0.8)],
        [{'type': 'rewind', 'label': 'REWIND', 'from': 0.0, 'to': 0.7}, chip('OPTION 2 — NO SWITCH', 0.2, d, 'blue', CHIP_Y, 50),
         chip("IF THEY DON'T SWITCH", 0.3, t_hit, 'white', CHIP2_Y, 44), pin('X3', 'CAUGHT BEHIND', inv(rm_b, MB['trail']) - 0.3, tct2, 'red', 30),
         pin('X4', 'STAYS', 0.9, tct2, 'white', 30), chip('HIT THE CUTTER', t_hit, d, 'white', CHIP2_Y, 50), freeze(t_hit + 0.1, t_hit + 0.5, 'WINDOW')], lo=0.0)

    # 06 COMPARISON (stacked, same camera): SWITCH -> FIND FOUR (top) / NO SWITCH -> FIND THREE (bottom); E2A close -------
    d = dur['cmp']
    t_dr = L('close', 2, 'cmp')     # "Different"
    endc = d - 1.7
    rmA = [[0, TD - 0.3], [endc * 0.55, MA['sealGo'] + 0.1], [endc, MA['catch'] + 0.15], [d, MA['catch'] + 0.25]]
    rmB = [[0, TD - 0.3], [endc * 0.55, MB['pass'] - 0.4], [endc, MB['catch'] + 0.15], [d, MB['catch'] + 0.25]]
    for r in (rmA, rmB):
        speeds(r, 0.0, 1.4, 'cmp')
    split = {'play': 'B', 'remap': [[r3(a), r3(b)] for a, b in rmB], 'camera': [key(0, SPLIT), key(d, SPLIT)], 'seam': 'brand',
             'ov3': [ring('O3', 0.3, d, GOLD, 0.95), ring('X3', 0.3, d, RED, 0.85), link('X4', 'O4', 0.3, d, WHITE),
                     lane('O1', 'O3', inv(rmB, MB['pass']) - 0.3, d, WHITE, 1.2)]}
    add('cmp', '06 COMPARISON: same action, different read (stacked, same camera) + E2A close', 'A', rmA, [key(0, SPLIT), key(d, SPLIT)],
        [ring('O4', 0.3, d, GOLD, 0.95), ring('X3', 0.3, d, RED, 0.85), link('X4', 'O3', 0.3, d, WHITE),
         lane('O1', 'O4', inv(rmA, MA['pass']) - 0.3, d, WHITE, 1.2) if MA['pass'] < rmA[-1][1] else ring('O4', 0, 0.01)],
        [chip('SWITCH → FIND FOUR', 0.15, endc, 'gold', 70, 48), chip('NO SWITCH → FIND THREE', 0.3, endc, 'blue', 1030, 48),
         {'type': 'scrim', 'opacity': 0.72, 'from': r3(endc - 0.05), 'to': r3(d)},
         dict(title(['SAME ACTION.', 'DIFFERENT READ.'], [1], r3(endc), d, 600, 96), sub='Follow for more European basketball.'),
         {'type': 'logo', 'big': True, 'y': 1120, 'from': r3(endc + 0.1), 'to': r3(d)}], lo=0.0, hi=1.4, split=split)

    kw = ['screen.', 'screen', 'switch,', 'switch.', 'seals', 'side.', 'cutter', 'read.', 'Read.', 'defence.', 'inside,']
    groups = []
    for _, t in LINES:
        n = len(t.split()); k = -(-n // 4); base, extra = divmod(n, k)
        groups += [base + (1 if i < extra else 0) for i in range(k)]
    hide = [[r3(cuts['cmp']), t_end]]     # the comparison panels fill the frame: the closing line is carried by the title
    ep = {'id': 'e2a-offball-reel-v1', 'title': 'ONE SCREEN. TWO READS.', 'fps': 30, 'voice': voice, 'tail': r3(t_end - e0('close')),
          'autoSfx': False, 'pinV2': True, 'env': 'cinema', 'athleteRenderer': 'v33',
          'words': [w for k, _ in LINES for w in W[k]], 'subtitleGroups': groups, 'subtitleBlock': True, 'subtitleCommas': True,
          'subtitleY': SUB_Y, 'subtitleSize': 50, 'subtitleHide': hide,
          'keywords': kw, 'gradeBottom': 0.15, 'shots': shots, 'plays': PL}
    if music:
        ep['music'] = {'src': music, 'volume': 1}
    return {'episode': ep}, {'duration': t_end, 'cuts': {k: r3(x) for k, x in cuts.items()}, 'dur': dur, 'speeds': SP, 'events': EV}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--words', required=True); ap.add_argument('--voice', default='offball-seal/silence.wav')
    ap.add_argument('--music'); ap.add_argument('--out', required=True); ap.add_argument('--nosubs', action='store_true')
    ap.add_argument('--fit')
    a = ap.parse_args()
    props, meta = build(json.load(open(a.words)), a.voice, a.music)
    if a.nosubs:
        props['episode']['noSubtitles'] = True
    json.dump(props, open(a.out, 'w'))
    if a.fit:
        ep = dict(props['episode']); ep['plays'] = {k: x['id'] for k, x in PL.items()}
        json.dump(ep, open(a.fit, 'w')); json.dump(ep['words'], open(a.fit.replace('.json', '.words.json'), 'w'))
    print(json.dumps(meta))
