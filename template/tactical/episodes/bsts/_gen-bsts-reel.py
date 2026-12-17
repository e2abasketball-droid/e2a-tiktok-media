#!/usr/bin/env python3
"""BOX SCREEN THE SCREENER - "THE HIDDEN FINISHER", 9:16 master (owner brief 2026-12-11 15:42Z). ONE definitive reel.

AUDIO FIRST: every cut and graphic is anchored to the REAL spoken words (Scribe transcript of the ONE verified Nathaniel take,
bsts-main.words.json; see TAKES.md). No silence added, no speed change of the voice; the reel ends 2.6 s after the close.
Play: tactical/specs/_gen-bsts.py -> tactical/plays/bsts.json (tools/bsts_validate.py 72/72, scripts/test-play.mts 30/30).
Edit grammar: Triple Impact ti_lib + VISUAL SYSTEM V2 (v2_lib.mcam Mobile-First cameras), registry pointed at the bsts play.

Storyboard (reel s, from the words):
  s1   0.00 HOOK flash-forward: O5 gold, O2 back screen, X5 caught, lane to the rim ("Screen the screener! Watch what happens.")
  s2   2.9  BOX SET reveal (frozen box), SEQUENTIAL SCREEN REVEAL low 1 then high 2, O4 / O3 to opposite wings
  s3   8.1  wing entry O1->O4 + HANDOFF back (hand to hand)
  s4  11.5  CLEAR: O5 screens O4 away, O4 clears the side
  s5  13.2  "the defence has to follow": overhead replay with the five defenders' trails (fast recap)
  s6  16.0  SECOND HOOK "But watch the original screener": O5 gold, label ORIGINAL SCREENER
  s7  17.8  SCREEN THE SCREENER: O2 back-screens X5 (blind side), recovery trail, O5 cuts, lane opens (green)
  s8  21.5  LOB: passing window + ball flight, X3 help late
  s9  23.6  FINISH (layup, +2 only after the make), role reversal SCREENER -> CUTTER -> FINISHER
  s10 27.5  takeaway THE SCREENER BECOMES THE SCORER (replay overhead), visual CTA + logo; no static end
  python3 tactical/episodes/bsts/_gen-bsts-reel.py --out /tmp/bsts/props.json   (run from template/)"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..'))
TI = os.path.join(D, '..', 'ti')
sys.path.insert(0, TI); sys.path.insert(0, os.path.join(TI, 'v2'))
import ti_lib  # noqa: E402
from ti_lib import (CYAN, GOLD, GREEN, RED, WHITE, YEL, DEF, OFF, ALL, RIM3, Edit, area, chip, cta, key, logo, pdash, r3, title,  # noqa: E402
                    yroute, glow, trail, pos, episode, inv)

ti_lib.PL.clear(); ti_lib.M.clear()
ti_lib.PL['sts'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'bsts.json')))
ti_lib.M['sts'] = ti_lib.PL['sts']['marks']
PL, M = ti_lib.PL, ti_lib.M
import v2_lib as V  # noqa: E402
from v2_lib import droute, mcam, ring, sub_groups, widx, pass_win, threat  # noqa: E402

MK = M['sts']
TY, TS = 135, 92
TIGHT = (0.03, 0.10, 0.15, 0.17)
HIGH = (0.04, 0.10, 0.25, 0.19)       # one more title line of air: the backboard never under a title
FIN = (0.05, 0.10, 0.16, 0.18)


def words():
    return json.load(open(os.path.join(D, 'bsts-main.words.json')))


def P(pid, t):
    return pos('sts', pid, t)


def score(text, fr, to, y=600, size=150):
    return {'type': 'score', 'text': text, 'size': size, 'y': y, 'from': r3(fr), 'to': r3(to)}


def stag(player, vs, plant, n, label, fr, to, size=0.42, off=(0.0, 0.0)):
    """E2A screen marker (bar + facing arrow + number + label) on the REAL screen spot (plant = play time)"""
    return {'type': 'screenTag', 'player': player, 'vs': vs, 'plantAt': r3(plant), 'n': n, 'label': label, 'size': size,
            'labelOffset': [r3(off[0]), r3(off[1])], 'yaw': 0, 'from': r3(fr), 'to': r3(to)}


def pin(p, text, fr, to, tone='gold', size=30, dy=-34):
    return {'type': 'pin', 'player': p, 'text': text, 'tone': tone, 'from': r3(fr), 'to': r3(to), 'size': size, 'z': 2.0, 'dy': dy}


def box(fr, to):
    """BOX FORMATION REVEAL: gold links O4-O2-O3-O5-O4 live on the four box players (only while the box is frozen)"""
    return {'type': 'zoneLinks', 'chains': [['O4', 'O2', 'O3', 'O5', 'O4']], 'links2': [], 'color': GOLD, 'width': 0.11, 'gap': 0.55,
            'opacity': 0.95, 'nodes': False, 'from': r3(fr), 'to': r3(to)}


def flash(fr, to, color='#FFFFFF', strength=0.35):
    return {'type': 'flash', 'color': color, 'strength': strength, 'from': r3(fr), 'to': r3(to)}


def sub_groups3(W):
    g = []
    for k in sub_groups(W):
        if k == 1 and g and g[-1] <= 4:
            g[-1] += 1
        else:
            g.append(k)
    return g


def lane(fr, to, t_at):
    """DYNAMIC SPACE REVEAL: the real empty lane between O5 (at the window) and the rim, only once X5 is screened off"""
    a = P('O5', t_at); b = (0.0, 1.575)
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    import math
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    return area(c, 0.75, fr, to, GREEN, rx=max(0.9, L / 2 + 0.2), angle=r3(ang))


def build(W, voice, nosubs=False):
    w = lambda i: W[i]['start']
    we = lambda i: W[i]['end']
    ix = lambda t, o=0: widx(W, t, o)
    t_end = r3(we(len(W) - 1) + 2.6)
    E = Edit()
    hold = lambda d, c: [key(0, c), key(d, c)]
    cuts = {'s1': 0.0, 's2': r3(w(ix('Start')) - 0.1), 's3': r3(w(ix('Enter')) - 0.1), 's4': r3(w(ix('Then')) - 0.1),
            's5': r3(w(ix('Now')) - 0.1), 's6': r3(w(ix('but')) - 0.1), 's7': r3(w(ix('His')) - 0.1), 's8': r3(w(ix('Find')) - 0.1),
            's9': r3(w(ix('The', 0)) - 0.1), 'close': r3(w(ix('That\'s')) - 0.1)}
    order = list(cuts)
    dur = {k: r3((cuts[order[i + 1]] if i + 1 < len(order) else t_end) - cuts[k]) for i, k in enumerate(order)}
    L = lambda i, sh: r3(w(i) - cuts[sh])
    req = lambda d, ids=DEF: {'ids': ids, 'from': 0.0, 'to': d}

    # ------------------------------------------------------------------ cameras (Mobile-First, basket at the top)
    HOOK = mcam('A HOOK screen-the-screener (O5, O2, X5, X2, rim)', [('sts', [6.75, 7.3, 7.9])], ['O5', 'O2', 'X5', 'X2'],
                c2=(0, 44, 36), safe=HIGH)
    WIDE = mcam('A WIDE box + cross screens (all ten)', [('sts', [0.0, 1.5, 2.6, 3.4])], ALL, c2=(0, 46, 40), safe=TIGHT)
    WING = mcam('B WING entry + handoff', [('sts', [3.4, 4.2, 5.26, 5.75])], ['O1', 'O4', 'X1', 'X4', 'O5', 'X5'], c2=(0, 44, 38), safe=TIGHT)
    CLR = mcam('A CLEAR (O5 screens O4 away)', [('sts', [5.75, 6.2, 6.75])], ['O1', 'O4', 'O5', 'X4', 'X5', 'O2', 'X1'], c2=(0, 44, 38), safe=TIGHT)
    OVR = mcam('A ELEVATED replay (all ten)', [('sts', [0.3, 2.6, 4.5, 6.75])], ALL, c2=(0, 50, 44), pick='C2', safe=TIGHT)
    SCR = mcam('B DETAIL original screener', [('sts', [6.45, 6.95])], ['O5', 'O2', 'X5', 'X2'], c2=(0, 44, 36), safe=(0.12, 0.16, 0.26, 0.22))
    STS = mcam('A SCREEN THE SCREENER + cut', [('sts', [6.95, 7.5, 7.95])], ['O5', 'O2', 'X5', 'X2', 'O1'], c2=(0, 44, 38), safe=HIGH)
    LOB = mcam('A LOB window (passer + cutter + help)', [('sts', [7.95, 8.4, 9.0])], ['O1', 'O5', 'X5'], c2=(0, 44, 36), safe=HIGH)
    FINC = mcam('C FINISH at the rim', [('sts', [9.0, 9.4, 9.9])], ['O5', 'X5', 'X3'], c2=(0, 40, 34), safe=FIN)
    REC = mcam('A RECAP overhead (O5 path)', [('sts', [6.8, 7.6, 8.4, 9.2])], ['O5', 'O2', 'X5', 'O1', 'X2'], c3=(0, 22, 40), pick='C3', safe=(0.04, 0.10, 0.25, 0.22))

    # 01 HOOK (flash-forward): frame 0 = O2 arriving at the back screen, O5 gold, X5 caught watching O4, lane to the rim
    d = dur['s1']; rm1 = [[0, 6.8], [d, 7.8]]
    lt = lambda pt: r3(inv(rm1, pt))
    E.add('s1', '01 HOOK flash-forward: screen the screener (O5 gold, O2 back screen, X5)', 0.0, 'sts', rm1, hold(d, HOOK),
          [ring('O5', -0.5, d, GOLD, False, 1.2), stag('O2', 'X5', MK['bsSet'], 3, '', -0.5, d), lane(lt(7.5), d, MK['window'])],
          [title(['SCREEN THE', 'SCREENER!'], [1], -0.6, d, TY, 108, noIn=True, noOut=True)], lo=0.3, req=req(d, ['O5', 'O2', 'X5']))
    # 02 BOX SET (frozen) -> two cross screens, low 1 then high 2, players to opposite wings
    d = dur['s2']; tbox = L(ix('box'), 's2'); tcross = L(ix('cross'), 's2'); tsend = L(ix('send'), 's2'); topp = L(ix('opposite'), 's2')
    frz = r3(L(ix('formation'), 's2') + 0.55)
    rm2 = [[0, 0.0], [frz, 0.0], [d, 3.4]]
    lt = lambda pt: r3(inv(rm2, pt)) if pt > 0 else 0.0
    E.add('s2', '02 BOX SET reveal + SEQUENTIAL SCREEN REVEAL (low 1, high 2), O4 / O3 to opposite wings', cuts['s2'], 'sts', rm2, hold(d, WIDE),
          [box(r3(tbox - 0.1), r3(frz + 0.25)), ring('O5', 0.0, d, GOLD, False, 1.15),
           stag('O2', 'X4', MK['scr1Set'], 1, 'LOW', r3(tcross - 0.1), d, 0.6, (-1.2, -0.6)),
           stag('O5', 'X3', MK['scr2Set'], 2, 'HIGH', r3(tcross - 0.1), d, 0.6, (1.3, 0.7)),
           yroute('O4', MK['o4go'], MK['o4wing'], r3(tsend - 0.2), d), yroute('O3', MK['o3go'], MK['o3wing'], r3(tsend - 0.2), d)],
          [flash(0.0, 0.25), title(['BOX SET'], [0], r3(tbox - 0.1), r3(tcross - 0.1), TY, 120),
           title(['TWO CROSS', 'SCREENS'], [1], r3(tcross - 0.1), r3(topp - 0.05), TY, 100, noIn=True),
           title(['OPPOSITE', 'SIDES'], [1], r3(topp - 0.05), d, TY, 100, noIn=True, noOut=True)], lo=0.25, req=req(d, ALL))
    # 03 wing entry + HANDOFF back
    d = dur['s3']; tho = L(ix('handoff'), 's3')
    rm3 = [[0, 3.4], [r3(tho + 0.05), MK['hoT0'] + 0.05], [d, 5.75]]
    lt = lambda pt: r3(inv(rm3, pt))
    E.add('s3', '03 WING ENTRY O1->O4 + HANDOFF back to O1 (hand to hand)', cuts['s3'], 'sts', rm3, hold(d, WING),
          [ring('O5', 0.0, d, GOLD, False, 1.15), pdash('O1', 'O4', MK['pass1'], MK['catch1'], 0.0, lt(MK['catch1'] + 0.35)),
           yroute('O1', MK['catch1'], MK['hoT1'] + 0.1, lt(MK['catch1']), d), ring('O4', lt(MK['hoT0'] - 0.35), lt(MK['hoT1'] + 0.2), YEL, False, 1.05)],
          [title(['WING', 'ENTRY'], [1], 0.0, r3(tho - 0.45), TY, 100, noOut=True),
           title(['HANDOFF', 'BACK'], [1], r3(tho - 0.45), d, TY, 100, noIn=True, noOut=True)], lo=0.25, req=req(d, ['O1', 'O4', 'X1', 'X4']))
    # 04 CLEAR: O5 screens O4 away, the side empties
    d = dur['s4']; rm4 = [[0, 5.75], [d, 6.75]]
    E.add('s4', '04 CLEAR THE SPACE: O5 screens O4, O4 clears to the other side', cuts['s4'], 'sts', rm4, hold(d, CLR),
          [ring('O5', 0.0, d, GOLD, False, 1.15), stag('O5', 'X4', MK['scr3Set'], 3, '', 0.0, d, 0.4),
           yroute('O4', MK['o4clear'], 6.75, 0.0, d)],
          [title(['CLEAR THE', 'SPACE'], [1], 0.0, d, TY, 100, noOut=True)], lo=0.25, req=req(d, ['O4', 'O5', 'X4']))
    # 05 the defence has to follow ALL that movement: overhead replay, the five defenders' trails (fast recap)
    d = dur['s5']; rm5 = [[0, 0.3], [d, 6.75]]
    E.add('s5', '05 DEFENCE FOLLOWS: overhead replay (fast), five defender trails', cuts['s5'], 'sts', rm5, hold(d, OVR),
          [droute(p, 0.3, 6.75, 0.0, d, CYAN, 0.0, 0.13) for p in DEF],
          [{'type': 'rewind', 'from': 0.0, 'to': 0.45, 'label': 'REPLAY'},
           title(['THE DEFENCE', 'FOLLOWS IT ALL'], [1], 0.15, d, TY, 96, noOut=True)], lo=0.25, hi=2.5, req=req(d, ALL))
    # 06 SECOND HOOK: but watch the original screener
    d = dur['s6']; rm6 = [[0, 6.45], [d, 6.95]]
    E.add('s6', '06 SECOND HOOK: the ORIGINAL SCREENER (O5 gold, label)', cuts['s6'], 'sts', rm6, hold(d, SCR),
          [ring('O5', 0.0, d, GOLD, False, 1.25)],
          [flash(0.0, 0.2, GOLD, 0.25), title(['BUT WATCH', 'THE SCREENER'], [1], 0.0, d, TY, 100, noOut=True),
           chip('THE ORIGINAL SCREENER', 0.25, d, 50, 'gold', 1460)], lo=0.25,
          req=req(d, ['O5', 'O2', 'X5']))
    # 07 SCREEN THE SCREENER: O2 back screen on X5 (blind side), X5 fights, O5 cuts, lane opens
    d = dur['s7']; tsets = L(ix('sets'), 's7'); tcuts = L(ix('cuts'), 's7')
    rm7 = [[0, 6.95], [r3(tcuts - 0.35), 7.45], [d, 7.95]]
    lt = lambda pt: r3(inv(rm7, pt))
    E.add('s7', '07 SCREEN THE SCREENER: back screen, X5 recovery trail, O5 cut, lane reveal', cuts['s7'], 'sts', rm7, hold(d, STS),
          [ring('O5', 0.0, d, GOLD, False, 1.2), stag('O2', 'X5', MK['bsSet'], 3, 'BACK SCREEN', r3(tsets - 0.1), d, 0.5, (-1.6, 0.9)),
           droute('X5', MK['bsHit'] - 0.1, 7.95, lt(MK['bsHit'] - 0.1), d, CYAN, 0.8),
           yroute('O5', MK['o5cut'], 7.95, r3(tcuts - 0.3), d), lane(lt(MK['window']) - 0.1, d, MK['window'])],
          [title(['SCREEN THE', 'SCREENER'], [1], 0.0, r3(tcuts - 0.3), TY, 100, noOut=True),
           title(['STRAIGHT TO', 'THE RIM'], [1], r3(tcuts - 0.3), d, TY, 100, noIn=True, noOut=True),
           chip('SCREENER → CUTTER', r3(tcuts - 0.2), d, 48, 'gold', 1460)], lo=0.25, req=req(d, ['O5', 'O2', 'X5', 'X2']))
    # 08 LOB: passing window + ball flight, help (X3) late
    d = dur['s8']; rm8 = [[0, 7.95], [d, 9.0]]
    lt = lambda pt: r3(inv(rm8, pt))
    E.add('s8', '08 FIND HIM: passing window, lob flight, X3 help late', cuts['s8'], 'sts', rm8, hold(d, LOB),
          [ring('O5', 0.0, d, GOLD, False, 1.2), pass_win('O1', 'O5', ['X5', 'X1', 'X2'], MK['catch5'], 0.0, lt(MK['catch5']), dst_t=MK['catch5']),
           pdash('O1', 'O5', MK['lob'], MK['catch5'], 0.0, d), trail(0.0, d), droute('X3', MK['lob'], 9.0, 0.0, d, RED, 0.8)],
          [title(['FIND HIM', 'NOW'], [1], 0.0, d, TY, 100, noOut=True), chip('HELP LATE', lt(MK['catch5'] - 0.1), d, 48, 'red', 1460)],
          lo=0.25, req=req(d, ['O1', 'O5', 'X3']))
    # 09 FINISH: layup at the rim, +2 only after the make, role reversal
    d = dur['s9']; tfin = L(ix('finishing'), 's9'); tset = L(ix('setting'), 's9')
    rm9 = [[0, 9.0], [r3(tfin - 0.05), MK['make']], [d, 10.45]]
    lt = lambda pt: r3(inv(rm9, pt))
    E.add('s9', '09 FINISH: layup, +2 after the make, SCREENER -> CUTTER -> FINISHER', cuts['s9'], 'sts', rm9, hold(d, FINC),
          [ring('O5', 0.0, d, GOLD, False, 1.2), glow(lt(MK['make']), d)],
          [chip('SCREENER', r3(tset - 0.1), r3(tset + 0.5), 50, 'white', 1460),
           chip('SCREENER → CUTTER', r3(tset + 0.5), r3(tfin - 0.05), 50, 'white', 1460),
           chip('SCREENER → CUTTER → FINISHER', r3(tfin - 0.05), d, 50, 'gold', 1460), score('+2', lt(MK['make']), d, y=255, size=140)], lo=0.25, req=req(d, ['O5', 'X5', 'X3']))
    # 10 TAKEAWAY + CTA: overhead replay of the STS with O5's path, THE SCREENER BECOMES THE SCORER, CTA visual only
    d = dur['close']; rm10 = [[0, 6.8], [d, 6.8 + d * 0.62]]
    E.add('close', '10 TAKEAWAY: replay overhead, THE SCREENER BECOMES THE SCORER, CTA + logo', cuts['close'], 'sts', rm10, hold(d, REC),
          [ring('O5', 0.0, d, GOLD, False, 1.2), stag('O2', 'X5', MK['bsSet'], 3, '', 0.0, d, 0.4),
           yroute('O5', MK['o5cut'], MK['release'], 0.3, d), pdash('O1', 'O5', MK['lob'], MK['catch5'], 0.3, d)],
          [title(['THE SCREENER', 'BECOMES THE SCORER'], [1], 0.0, d, TY, 88, noOut=True),
           chip('O5 SETS THE SCREEN · O5 GETS THE SCREEN', 0.35, d, 40, 'gold', 1470), cta(2.3, d, 1560), logo(2.3, d, 1680, 120)])
    hide = [[r3(cuts['close'] + 2.25), t_end]]
    kw = ['screener!', 'box', 'cross', 'opposite', 'wing', 'handoff', 'clear', 'defence', 'original', 'screen', 'basket.', 'help',
          'finishing', 'screener.']
    props = episode('e2a-box-screen-the-screener', 'BOX SCREEN THE SCREENER · THE HIDDEN FINISHER', voice, W, sub_groups3(W), E.shots, t_end,
                    hide, kw, plays=['sts'])
    for wd in props['episode']['words']:
        wd['text'] = wd['text'].replace('defense', 'defence')
    props['episode']['words'][2]['text'] = 'screener!'      # the script's punctuation (STT writes a full stop)
    if nosubs:
        props['episode']['noSubtitles'] = True
    return props, {'duration': t_end, 'cuts': cuts, 'dur': dur, 'speeds': E.speeds, 'req': E.req, 'camera_report': V.CAMERA_REPORT}


HOOKS = {'A': (['SCREEN THE', 'SCREENER!'], None), 'B': (['THE DANGEROUS ONE', 'SETS THE SCREEN'], (0, 10)),
         'C': (['NOBODY EXPECTS', 'THIS CUT'], (10, 18)), 'D': (['WANT AN EASY', 'BASKET?'], (18, 25))}


def hook_words(letter):
    """words of one hook line (A = master take, B/C/D = hooks take), shifted so the first word starts at 0.10 s"""
    if letter == 'A':
        W = words()[:6]
    else:
        a, b = HOOKS[letter][1]
        W = [w for w in json.load(open(os.path.join(D, 'bsts-hooks-take.scribe-words.json')))['words'] if w.get('type', 'word') == 'word'][a:b]
    sh = W[0]['start'] - 0.10
    return [{'text': w['text'], 'start': r3(w['start'] - sh), 'end': r3(w['end'] - sh)} for w in W], r3(sh)


def build_hook(letter, voice):
    """HOOK PREVIEW (3-4 s): the master's flash-forward shot with this hook's line and title (preview only, not a version)"""
    W, _ = hook_words(letter)
    t_end = r3(max(3.2, W[-1]['end'] + 0.6))
    E = Edit()
    HOOK = mcam('A HOOK preview', [('sts', [6.75, 7.3, 7.9])], ['O5', 'O2', 'X5', 'X2'], c2=(0, 44, 36), safe=HIGH)
    rm = [[0, 6.8], [t_end, r3(6.8 + t_end * 0.36)]]
    E.add('h', f'HOOK {letter} preview', 0.0, 'sts', rm, [key(0, HOOK), key(t_end, HOOK)],
          [ring('O5', -0.5, t_end, GOLD, False, 1.2), stag('O2', 'X5', MK['bsSet'], 3, '', -0.5, t_end),
           lane(r3(inv(rm, 7.5)), t_end, MK['window'])],
          [title(HOOKS[letter][0], [1], -0.6, t_end, TY, 104 if letter != 'B' else 92, noIn=True, noOut=True)], lo=0.3)
    kw = ['screener!', 'screen!', 'cut!', 'basket?', 'dangerous']
    return episode(f'e2a-bsts-hook-{letter.lower()}', f'BSTS HOOK {letter}', voice, W, sub_groups3(W), E.shots, t_end, [], kw, plays=['sts']), t_end


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--voice', default='bsts/main/mix.final.wav'); ap.add_argument('--req-out')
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
