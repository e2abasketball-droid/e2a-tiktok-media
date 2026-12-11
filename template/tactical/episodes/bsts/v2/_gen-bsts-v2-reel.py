#!/usr/bin/env python3
"""BOX SCREEN THE SCREENER V2 - 9:16 master (owner brief V2 2026-12-11 18:26Z). V1 stays intact (bsts.json, _gen-bsts-reel.py).

AUDIO FIRST: cuts and graphics anchored to the REAL spoken words (Scribe transcript of the ONE V2 Nathaniel take,
bsts-v2-main.words.json). No silence added, no voice speed change; the reel ends END s after the last word (visual close + CTA).
Play: tactical/specs/_gen-bsts-v2.py -> tactical/plays/bsts-v2.json (gates 23/23, validator 72/72, test-play 30/30).

Storyboard (reel s, from the words):
  h1-h3 0.00 TRANSFORMATION HOOK: O5 sets a screen -> match cut: O5 receives a screen -> match cut: O5 scores (gold outline)
  s2    3.95 BOX reveal (links, PG with the ball), box removed when movement starts, screens 1 / 2, players to opposite sides
  s3    9.00 wing entry + E2A HANDOFF TRANSFER REVEAL + explosive exit, REAL TIME (no slow motion on the hand-off), clear-out
  s4   12.85 SECOND HOOK "But watch the player who set the screen": O5 gold + SCREENER, teammate O2 coming, O5's path anticipated
  s5   15.35 SCREEN THE SCREENER (O2 sets on X5's blind side, O5 sets up) - O5 label GETS THE SCREEN
  s6   17.45 the cut (CUTTER) + Screen Impact V5 (X5's real path) + dynamic passing window, lob released on "Deliver"
  s7   19.80 lob flight + catch (window line removed after the catch), s8 finish at the rim (FINISHER), help late
  e1-e4 22.2 ENDING: O5 sets the screen -> match cut: gets the screen -> match cut: finishes -> THE SCREENER BECOMES THE
             SCORER + CTA FOLLOW FOR MORE EUROPEAN BASKETBALL + logo (moving picture to the last frame)
  python3 tactical/episodes/bsts/v2/_gen-bsts-v2-reel.py --out /tmp/bsts2/props.json   (run from template/)"""
import argparse, json, math, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..', '..'))
TI = os.path.join(D, '..', '..', 'ti')
sys.path.insert(0, TI); sys.path.insert(0, os.path.join(TI, 'v2'))
import ti_lib  # noqa: E402
from ti_lib import (GOLD, GREEN, WHITE, YEL, CYAN, DEF, ALL, Edit, area, chip, cta, key, logo, pdash, pin, r3, title,  # noqa: E402
                    yroute, glow, trail, pos, episode, inv)

ti_lib.PL.clear(); ti_lib.M.clear()
ti_lib.PL['sts'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'bsts-v2.json')))
ti_lib.M['sts'] = ti_lib.PL['sts']['marks']
import v2_lib as V  # noqa: E402
from v2_lib import droute, mcam, ring, sub_groups, widx, pass_win  # noqa: E402

MK = ti_lib.M['sts']
TY = 135
TIGHT = (0.03, 0.10, 0.15, 0.17)
HIGH = (0.04, 0.10, 0.25, 0.19)
FIN = (0.05, 0.10, 0.16, 0.18)
END = float(os.environ.get('BSTS2_END', '3.4'))
O5RING = 1.2          # one consistent gold outline on O5 everywhere


def words():
    return json.load(open(os.path.join(D, 'bsts-v2-main.words.json')))


def P(pid, t):
    return pos('sts', pid, t)


def stag(player, vs, plant, n, label, fr, to, size=0.42, off=(0.0, 0.0)):
    return {'type': 'screenTag', 'player': player, 'vs': vs, 'plantAt': r3(plant), 'n': n, 'label': label, 'size': size,
            'labelOffset': [r3(off[0]), r3(off[1])], 'yaw': 0, 'from': r3(fr), 'to': r3(to)}


def box(fr, to):
    return {'type': 'zoneLinks', 'chains': [['O4', 'O2', 'O3', 'O5', 'O4']], 'links2': [], 'color': GOLD, 'width': 0.1, 'gap': 0.55,
            'opacity': 0.95, 'nodes': False, 'from': r3(fr), 'to': r3(to)}


def o5(fr, to):
    return ring('O5', fr, to, GOLD, False, O5RING)


def role(text, fr, to):
    """E2A SCREEN-TO-SCORE TRANSFORMATION label: pinned ON O5 (pinV2 = head, or below the feet when the head spot covers
    another player), gold, one at a time"""
    return pin('O5', text, fr, to, 'gold', 40)


def sub_groups3(W):
    g = []
    for k in sub_groups(W):
        if k == 1 and g and g[-1] <= 4:
            g[-1] += 1
        else:
            g.append(k)
    return g


def lane(fr, to, t_at):
    a = P('O5', t_at); b = (0.0, 1.575)
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    return area(c, 0.75, fr, to, GREEN, rx=max(0.9, L / 2 + 0.2), angle=r3(ang))


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = r3(we(len(W) - 1) + END)
    E = Edit()
    hold = lambda d, c: [key(0, c), key(d, c)]
    cuts = {'h1': 0.0, 'h2': r3(w(ix('screener')) - 0.02), 'h3': r3(w(ix('Make')) - 0.02), 's2': r3(w(ix('Start')) - 0.1),
            's3': r3(w(ix('Pass')) - 0.12), 's4': r3(we(ix('space')) + 0.03), 's5': r3(w(ix('Now')) - 0.09),
            's6': r3(w(ix('freeing')) - 0.07), 's7': r3(w(ix('Deliver')) - 0.02), 's8': r3(w(ix('before')) + 0.15),
            'e1': r3(w(ix('started')) - 0.62), 'e2': r3(w(ix('setting')) + 0.25),
            'e3': r3(w(ix('finishes')) - 0.05), 'e4': r3(w(ix('That\'s')) - 0.12)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=DEF: {'ids': ids, 'from': 0.0, 'to': d}

    # ------------------------------------------------------------------ cameras (Mobile-First, basket at the top)
    H1 = mcam('HOOK 1 O5 sets the screen', [('sts', [2.5, 3.1, 3.7])], ['O5', 'X3', 'O3'], c2=(0, 42, 32), safe=HIGH)
    H2 = mcam('HOOK 2 O5 gets the screen', [('sts', [9.45, 9.8, 10.15])], ['O5', 'O2', 'X5'], c2=(0, 42, 32), safe=HIGH)
    H3 = mcam('HOOK 3 O5 scores', [('sts', [10.6, 11.2, 11.9])], ['O5', 'X5', 'X3'], c2=(0, 40, 32), safe=HIGH)
    WIDE = mcam('BOX + two screens (all ten)', [('sts', [0.0, 1.5, 2.9, 4.2])], ALL, c2=(0, 46, 40), safe=TIGHT)
    WING = mcam('WING entry + HANDOFF + exit', [('sts', [3.6, 4.4, 5.9, 6.6, 7.3])], ['O1', 'O4', 'X1', 'X4'], c2=(0, 44, 34), safe=TIGHT)
    SH = mcam('SECOND HOOK O5 + O2 + X5 + O1', [('sts', [7.4, 8.0, 8.55])], ['O5', 'O2', 'X5', 'O1', 'X1'], c2=(0, 44, 34), safe=HIGH)
    STS = mcam('SCREEN THE SCREENER', [('sts', [8.55, 9.0, 9.4])], ['O5', 'O2', 'X5', 'X2'], c2=(0, 42, 30), safe=HIGH)
    CUT = mcam('CUT + window', [('sts', [9.3, 9.8, 10.2])], ['O5', 'O2', 'X5', 'O1', 'X1'], c2=(0, 44, 36), safe=HIGH)
    LOB = mcam('LOB flight + catch', [('sts', [10.2, 10.6, 11.0])], ['O1', 'O5', 'X5'], c2=(0, 44, 36), safe=HIGH)  # X3 (far corner) left out: mobile size
    FINC = mcam('FINISH at the rim', [('sts', [11.0, 11.5, 12.0])], ['O5', 'X5', 'X3'], c2=(0, 40, 30), safe=FIN)
    REC = mcam('ENDING finish + celebration', [('sts', [11.4, 12.4, 13.5])], ['O5', 'X5', 'X3', 'O2'], c2=(0, 42, 34), safe=(0.04, 0.10, 0.25, 0.24))

    # ---- TRANSFORMATION HOOK (three match cuts, O5 gold outline on every frame)
    d = dur['h1']
    E.add('h1', 'HOOK 1: O5 SETS A SCREEN (gold)', 0.0, 'sts', [[0, 2.45], [d, 3.75]], hold(d, H1),
          [o5(-0.5, d), stag('O5', 'X3', MK['scr2Set'], 2, '', -0.5, d, 0.45)],
          [title(['THIS PLAYER', 'SETS THE SCREEN.'], [1], -0.6, d, TY, 96, noIn=True, noOut=True)], lo=0.3, req=req(d, ['O5', 'X3']))
    d = dur['h2']
    E.add('h2', 'HOOK 2 match cut: O5 GETS A SCREEN', cuts['h2'], 'sts', [[0, 9.45], [d, 10.15]], hold(d, H2),
          [o5(0.0, d), stag('O2', 'X5', MK['bsSet'], 3, '', 0.0, d, 0.45)],
          [title(['THIS PLAYER', 'SETS THE SCREEN.'], [1], 0.0, d, TY, 96, noIn=True, noOut=True)], lo=0.3, req=req(d, ['O5', 'O2', 'X5']))
    d = dur['h3']; rm = [[0, 10.6], [d, 12.1]]
    E.add('h3', 'HOOK 3 match cut: O5 SCORES', cuts['h3'], 'sts', rm, hold(d, H3),
          [o5(0.0, d), glow(r3(inv(rm, MK['make'])), d)],
          [title(['THEN HE', 'SCORES.'], [1], 0.0, d, TY, 104, noIn=True, noOut=True)], lo=0.3, req=req(d, ['O5', 'X5']))
    # ---- 02 BOX reveal -> two screens -> opposite sides
    d = dur['s2']; tbox = L(ix('box'), 's2'); ttwo = L(ix('two'), 's2'); tsend = L(ix('send'), 's2'); topp = L(ix('opposite'), 's2')
    rm2 = [[0, 0.0], [1.2, 0.45], [d, 4.25]]
    lt = lambda pt: r3(inv(rm2, pt))
    E.add('s2', '02 BOX reveal (links + PG), box removed when movement starts, screens 1 / 2, opposite sides', cuts['s2'], 'sts', rm2, hold(d, WIDE),
          [box(r3(max(0.0, tbox - 0.15)), lt(MK['o4go'] - 0.25)), ring('O1', 0.0, lt(MK['o4go']), YEL, False, 1.05),
           stag('O2', 'X4', MK['scr1Set'], 1, '', r3(ttwo - 0.1), d, 0.5), stag('O5', 'X3', MK['scr2Set'], 2, '', r3(ttwo - 0.1), d, 0.5),
           o5(r3(ttwo - 0.1), d),
           yroute('O4', MK['o4go'], MK['o4wing'], r3(tsend - 0.2), d), yroute('O3', MK['o3go'], MK['o3wing'], r3(tsend - 0.2), d)],
          [title(['BOX SET'], [0], r3(tbox - 0.1), r3(ttwo - 0.1), TY, 120),
           chip('POINT GUARD · BALL', r3(tbox + 0.1), lt(MK['o4go']), 44, 'white', 1460),
           title(['TWO', 'SCREENS'], [1], r3(ttwo - 0.1), r3(topp - 0.05), TY, 104, noIn=True),
           role('SCREENER', r3(ttwo + 0.3), d),
           title(['OPPOSITE', 'SIDES'], [1], r3(topp - 0.05), d, TY, 104, noIn=True, noOut=True)], lo=0.3, req=req(d, ALL))
    # ---- 03 wing entry + HANDOFF TRANSFER REVEAL + explosive exit (REAL TIME) + clear-out
    d = dur['s3']; p0 = 3.55; rm3 = [[0, p0], [d, r3(p0 + d)]]
    lt = lambda pt: r3(inv(rm3, pt)); tcl = L(ix('clear'), 's3'); tho = L(ix('handoff'), 's3')
    E.add('s3', '03 WING ENTRY + HANDOFF TRANSFER REVEAL + exit, real time, clear-out', cuts['s3'], 'sts', rm3, hold(d, WING),
          [pdash('O1', 'O4', MK['pass1'], MK['catch1'], 0.0, lt(MK['catch1'] + 0.35)),
           ring('O4', lt(MK['hoT0'] - 0.6), lt(MK['hoT1'] + 0.25), WHITE, False, 1.05),
           ring('O1', lt(MK['hoT0'] - 0.6), d, YEL, False, 1.05),
           yroute('O1', MK['hoT1'], MK['o1stop'], lt(MK['hoT1'] - 0.05), d, 0.11),
           droute('X1', MK['hoT1'], MK['o1stop'] + 0.2, lt(MK['hoT1']), d, CYAN, 0.8, 0.06)],
          [title(['PASS TO', 'THE WING'], [1], 0.0, r3(tho - 0.75), TY, 100, noOut=True),
           title(['TAKE IT', 'BACK'], [1], r3(tho - 0.75), r3(tcl - 0.1), TY, 100, noIn=True, noOut=True),
           chip('HANDOFF', lt(MK['hoT0'] - 0.25), lt(MK['hoT1'] + 0.55), 46, 'white', 1460),
           title(['CLEAR THE', 'SPACE'], [1], r3(tcl - 0.1), d, TY, 100, noIn=True, noOut=True)], lo=0.9, hi=1.05,
          req=req(d, ['O1', 'O4', 'X1', 'X4']))
    p_end3 = r3(p0 + d)
    # ---- 04 SECOND HOOK: the player who set the screen (O5), his teammate O2 is coming, O5's path anticipated
    d = dur['s4']; rm4 = [[0, p_end3], [d, 8.55]]
    lt = lambda pt: r3(inv(rm4, pt))
    E.add('s4', '04 SECOND HOOK: O5 + O2 coming + anticipated path', cuts['s4'], 'sts', rm4, hold(d, SH),
          [o5(0.0, d), ring('O2', 0.5, d, WHITE, False, 1.05),
           {**yroute('O5', MK['o5cut'], MK['catch5'], 0.9, d, 0.09), 'color': GOLD, 'dashed': True, 'trail': False}],
          [title(['WATCH THE', 'SCREENER'], [1], 0.0, d, TY, 104, noOut=True), role('SCREENER', 0.2, d)], lo=0.3,
          req=req(d, ['O5', 'O2', 'X5']))
    # ---- 05 SCREEN THE SCREENER: O2 sets on X5's blind side, O5 sets up (label GETS THE SCREEN)
    d = dur['s5']; rm5 = [[0, 8.55], [d, 9.3]]
    lt = lambda pt: r3(inv(rm5, pt))
    E.add('s5', '05 SCREEN THE SCREENER (blind back screen)', cuts['s5'], 'sts', rm5, hold(d, STS),
          [o5(0.0, d), stag('O2', 'X5', MK['bsSet'], 3, '', max(0.0, lt(MK['bsSet'] - 0.05)), d, 0.5)],
          [title(['SCREEN THE', 'SCREENER'], [1], 0.0, d, TY, 104, noOut=True), role('GETS THE SCREEN', 0.15, d)], lo=0.3,
          req=req(d, ['O5', 'O2', 'X5', 'X2']))
    # ---- 06 the cut: Screen Impact V5 (X5's real path) + dynamic passing window (potential), lob released on "Deliver"
    d = dur['s6']; rm6 = [[0, 9.3], [d, r3(MK['lob'] + 0.03)]]
    lt = lambda pt: r3(inv(rm6, pt))
    E.add('s6', '06 THE CUT + Screen Impact V5 + passing window', cuts['s6'], 'sts', rm6, hold(d, CUT),
          [o5(0.0, d), stag('O2', 'X5', MK['bsSet'], 3, '', 0.0, d, 0.45), yroute('O5', MK['o5cut'], 10.2, 0.0, d),
           droute('X5', MK['bsHit'] - 0.15, 10.2, lt(MK['bsHit'] - 0.15), d, CYAN, 0.8, 0.08),
           lane(lt(MK['window']), d, MK['window']), pass_win('O1', 'O5', ['X5', 'X1', 'X2'], MK['catch5'], lt(MK['window']), d, dst_t=MK['catch5'])],
          [title(['STRAIGHT TO', 'THE RIM'], [1], 0.0, d, TY, 100, noOut=True), role('CUTTER', 0.15, d)], lo=0.3,
          req=req(d, ['O5', 'O2', 'X5', 'X2']))
    # ---- 07 LOB flight + catch (the window line goes away at the catch)
    d = dur['s7']; rm7 = [[0, r3(MK['lob'] + 0.03)], [d, 11.05]]
    lt = lambda pt: r3(inv(rm7, pt))
    E.add('s7', '07 LOB over the top + catch, help late', cuts['s7'], 'sts', rm7, hold(d, LOB),
          [o5(0.0, d), pass_win('O1', 'O5', ['X5', 'X1', 'X2'], MK['catch5'], 0.0, lt(MK['catch5']), dst_t=MK['catch5']),
           pdash('O1', 'O5', MK['lob'], MK['catch5'], 0.0, d), trail(0.0, d), droute('X3', MK['lob'], 11.05, 0.0, d, WHITE, 0.8, 0.07)],
          [title(['BEFORE THE', 'HELP ARRIVES'], [1], 0.0, d, TY, 96, noOut=True), role('CUTTER', 0.0, d)], lo=0.3,
          req=req(d, ['O1', 'O5', 'X5']))
    # ---- 08 FINISH at the rim (layup: the reference resolution does not prove a dunk), defenders contest
    d = dur['s8']; rm8 = [[0, 11.05], [d, 12.25]]
    lt = lambda pt: r3(inv(rm8, pt))
    E.add('s8', '08 FINISH layup, contested', cuts['s8'], 'sts', rm8, hold(d, FINC),
          [o5(0.0, d), glow(lt(MK['make']), d)], [role('FINISHER', 0.0, d)], lo=0.3, req=req(d, ['O5', 'X5', 'X3']))
    # ---- ENDING: match cuts sets -> gets -> finishes, then the payoff + CTA on a moving picture
    d = dur['e1']
    E.add('e1', 'END 1 match cut: O5 sets the screen', cuts['e1'], 'sts', [[0, 2.6], [d, r3(2.6 + d * 0.85)]], hold(d, H1),
          [o5(0.0, d), stag('O5', 'X3', MK['scr2Set'], 2, '', 0.0, d, 0.45)], [role('SCREENER', 0.0, d)], lo=0.3)
    d = dur['e2']
    E.add('e2', 'END 2 match cut: O5 gets the screen', cuts['e2'], 'sts', [[0, 9.5], [d, r3(9.5 + d * 0.9)]], hold(d, H2),
          [o5(0.0, d), stag('O2', 'X5', MK['bsSet'], 3, '', 0.0, d, 0.45)], [role('GETS THE SCREEN', 0.0, d)], lo=0.3)
    d = dur['e3']
    E.add('e3', 'END 3 match cut: O5 finishes', cuts['e3'], 'sts', [[0, 10.45], [d, 11.45]], hold(d, H3),
          [o5(0.0, d)], [role('FINISHER', 0.0, d)], lo=0.3)
    d = dur['e4']; rm = [[0, 11.45], [d, 13.55]]
    E.add('e4', 'END 4 payoff: THE SCREENER BECOMES THE SCORER + CTA + logo', cuts['e4'], 'sts', rm, [key(0, H3), key(d, REC)],
          [o5(0.0, d), glow(r3(inv(rm, MK['make'])), d)],
          [title(['THE SCREENER', 'BECOMES THE SCORER'], [1], 0.0, d, TY, 88, noOut=True), cta(1.9, d, 1560), logo(1.9, d, 1680, 120)],
          lo=0.3)
    hide = [[r3(cuts['e4'] + 1.85), t_end]]
    kw = ['screener!', 'scorer.', 'box', 'two', 'opposite', 'wing,', 'handoff,', 'clear', 'screen.', 'teammate', 'cut', 'basket.',
          'pass', 'help', 'finishes', 'screener.']
    props = episode('e2a-box-screen-the-screener-v2', 'BOX SCREEN THE SCREENER V2', voice, W, sub_groups3(W), E.shots, t_end, hide, kw,
                    plays=['sts'])
    props['episode']['pinV2'] = True                     # label collision avoidance (Transformation labels on O5)
    props['episode']['words'][4]['text'] = 'screener!'     # the script's punctuation (STT writes a full stop)
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': V.CAMERA_REPORT}


HOOKS = {'A': (['SCREEN THE', 'SCREENER!'], (0, 6)), 'B': (['STOP FORGETTING', 'THE SCREENER!'], (6, 15)),
         'C': (['THIS PLAYER', 'SETS THE SCREEN...'], (15, 23))}


def hook_words(letter):
    a, b = HOOKS[letter][1]
    W = [w for w in json.load(open(os.path.join(D, 'bsts-v2-hooks.scribe-words.json')))['words'] if w.get('type', 'word') == 'word'][a:b]
    sh = W[0]['start'] - 0.10
    return [{'text': w['text'], 'start': r3(w['start'] - sh), 'end': r3(w['end'] - sh)} for w in W], r3(sh)


def build_hook(letter, voice):
    """HOOK PREVIEW (3-4 s): the transformation hook (O5 sets -> gets -> scores) with this hook's line (preview, not a version)"""
    W, _ = hook_words(letter)
    t_end = r3(max(3.3, W[-1]['end'] + 0.5))
    E = Edit()
    H1 = mcam('HOOK 1 O5 sets the screen', [('sts', [2.5, 3.1, 3.7])], ['O5', 'X3', 'O3'], c2=(0, 42, 32), safe=HIGH)
    H2 = mcam('HOOK 2 O5 gets the screen', [('sts', [9.45, 9.8, 10.15])], ['O5', 'O2', 'X5'], c2=(0, 42, 32), safe=HIGH)
    H3 = mcam('HOOK 3 O5 scores', [('sts', [10.6, 11.2, 11.9])], ['O5', 'X5', 'X3'], c2=(0, 40, 32), safe=HIGH)
    a, b = r3(t_end * 0.36), r3(t_end * 0.62)
    for sid, at, d, rm, cam in [('a', 0.0, a, [[0, 2.45], [a, r3(2.45 + a * 0.95)]], H1), ('b', a, r3(b - a), [[0, 9.45], [r3(b - a), r3(9.45 + (b - a) * 0.75)]], H2),
                                ('c', b, r3(t_end - b), [[0, 10.6], [r3(t_end - b), r3(10.6 + (t_end - b) * 0.9)]], H3)]:
        E.add(sid, f'HOOK {letter} {sid}', at, 'sts', rm, [key(0, cam), key(d, cam)],
              [o5(-0.5, d)], [title(HOOKS[letter][0], [1], -0.6, d, TY, 96, noIn=True, noOut=True)], lo=0.3)
    kw = ['screener!', 'happens!', 'scorer!', 'HE', 'scores!']
    return episode(f'e2a-bsts-v2-hook-{letter.lower()}', f'BSTS V2 HOOK {letter}', voice, W, sub_groups3(W), E.shots, t_end, [], kw,
                   plays=['sts']), t_end


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='bsts/v2/main/mix.final.wav'); ap.add_argument('--req-out')
    ap.add_argument('--nosubs', action='store_true'); ap.add_argument('--cams-out'); ap.add_argument('--hook')
    a = ap.parse_args()
    if a.hook:
        props, t_end = build_hook(a.hook, a.voice)
        json.dump(props, open(a.out, 'w')); print(json.dumps({'hook': a.hook, 'duration': t_end})); sys.exit(0)
    props, meta = build(words(), a.voice, a.nosubs)
    if a.req_out:
        json.dump(meta['req'], open(a.req_out, 'w'), indent=1)
    if a.cams_out:
        json.dump(meta['camera_report'], open(a.cams_out, 'w'), indent=1)
    json.dump(props, open(a.out, 'w'))
    print(json.dumps({k: v for k, v in meta.items() if k not in ('req', 'camera_report')}))
