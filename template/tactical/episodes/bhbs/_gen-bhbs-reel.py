#!/usr/bin/env python3
"""BOX HANDOFF INTO BACK SCREEN - 9:16 reel (owner brief 12 Dec 13:52Z + follow-up 13:59Z: 3D -> REAL play -> 3D, explanation,
name the teams: La Laguna Tenerife (yellow, offence) against Galatasaray).

ONE simulation: plays/bhbs.json (same file as the three camera renders). No narration (not requested): the explanation is carried
by E2A Minimal White Subtitles (caption "words" with hand-set timings) + key editorial titles only.
Timeline (reel s):
  h1    0.0  HOOK: the dunk, title THIS PLAY IS DESIGNED TO FREE THE BIG MAN
  s1    2.2  FULL PLAY, tactical near-overhead, natural speed (1.0x), box start -> dunk
  real  REAL  placeholder: replaced in _compose-bhbs-reel.sh by the real broadcast clip (never in the repo)
  b1-b4      BREAKDOWN BOX FORMATION / OFF-BALL SCREENS / HANDOFF / BACK SCREEN
  b5         OPEN DUNK cinematic finish (low camera)
  e          FOLLOW FOR MORE BASKETBALL IQ + logo over the live post-score continuation
  python3 tactical/episodes/bhbs/_gen-bhbs-reel.py --out /tmp/bhbs/reel/props.json   (run from template/)"""
import argparse, json, os, sys

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.abspath(os.path.join(D, '..', '..', '..'))
TI = os.path.join(D, '..', 'ti')
sys.path.insert(0, TI); sys.path.insert(0, os.path.join(TI, 'v2'))
import ti_lib  # noqa: E402
from ti_lib import GOLD, WHITE, YEL, ALL, RIM3, Edit, cam, chip, key, logo, pdash, r3, title, yroute, glow, trail, inv, episode  # noqa: E402

ti_lib.PL.clear(); ti_lib.M.clear()
ti_lib.PL['bh'] = json.load(open(os.path.join(T, 'tactical', 'plays', 'bhbs.json')))
MK = ti_lib.M['bh'] = ti_lib.PL['bh']['marks']
import v2_lib as V  # noqa: E402
from v2_lib import mcam, ring  # noqa: E402

TY = 150
REAL = float(os.environ.get('BHBS_REAL', '6.4'))     # length of the real-footage window
HIGH = (0.05, 0.08, 0.22, 0.20)
FIN = (0.06, 0.08, 0.20, 0.20)

# shot lengths (s) and play-time starts
H1 = 2.2
P1A, P1B = 0.15, r3(MK['make'] + 0.45)                # full play 1.0x
S1 = r3(P1B - P1A)
B1, B2, B3, B4, B5, EN = 1.5, 2.2, 2.0, 1.9, 2.3, 2.5
# NARRATION (owner 12 Dec 22:00Z): one Nathaniel take, voice/bhbs-main.words.json (Scribe on the uploaded file). With the voice the
# cuts are anchored to unique words and every shot length follows the take (the take is never cut, padded or moved).
VOICE = os.environ.get('BHBS_VOICE', '1') != '0'
VW = json.load(open(os.path.join(D, 'voice', 'bhbs-main.words.json'))) if VOICE else None
def _phrases(W):
    g, n = [], 0
    for w in W:
        n += 1
        if w['text'][-1] in '.!?' or (w['text'][-1] == ',' and n >= 4 and w['text'].lower().startswith('handoff')):
            g.append(n); n = 0
    return g + ([n] if n else [])


PHRASES = _phrases(VW) if VOICE else None   # one spoken sentence = one subtitle block
TAIL = 1.25


def vcuts():
    norm = lambda x: ''.join(c for c in x.lower() if c.isalnum())
    def at(word, occ=0):
        hits = [w for w in VW if norm(w['text']) == norm(word)]
        return hits[occ]['start']
    c = {'h1': 0.0, 's1': at('box', 0) - 0.1, 'real': at('la') - 0.1, 'b1': at('box', 1) - 0.1, 'b2': at('two', 1) - 0.1,
         'b3': at('handoff', 2) - 0.1, 'b4': at('back', 3) - 0.1, 'b5': at('catch') - 0.1, 'e': at('follow') - 0.1}
    return {k: r3(v) for k, v in c.items()}, r3(VW[-1]['end'] + TAIL)


def stag(player, vs, plant, n, fr, to, size=0.5):
    return {'type': 'screenTag', 'player': player, 'vs': vs, 'plantAt': r3(plant), 'n': n, 'label': '', 'size': size,
            'labelOffset': [0.0, 0.0], 'yaw': 0, 'from': r3(fr), 'to': r3(to)}


def box(fr, to):
    return {'type': 'zoneLinks', 'chains': [['O4', 'O2', 'O3', 'O5', 'O4']], 'links2': [], 'color': GOLD, 'width': 0.09, 'gap': 0.55,
            'opacity': 0.9, 'nodes': False, 'from': r3(fr), 'to': r3(to)}


def label(text, fr, to):
    return title([text], [0], fr, to, TY, 96, noOut=True)


def cams():
    C = {}
    ts = [round(P1A + 0.25 * i, 2) for i in range(int(S1 / 0.25) + 1)]
    # mobile-first tactical: elevated (pitch 40) from the half-court side, keyed per phase so players stay readable on a phone
    C['TAC'] = [(0.0, mcam('FULL 1 box + screens', [('bh', [0.2, 1.0, 1.8, 2.5])], ALL, c2=(0, 40, 38), safe=HIGH)),
                (2.6, mcam('FULL 2 pass + handoff', [('bh', [2.9, 3.5, 4.1, 4.6])], ['O1', 'O4', 'X1', 'X4', 'O2', 'O5', 'X5', 'X2'], c2=(0, 40, 38), safe=HIGH)),
                (5.0, mcam('FULL 3 back screen', [('bh', [5.4, 6.0, 6.6, 7.0])], ['O1', 'O2', 'O5', 'X5', 'X2', 'X1'], c2=(0, 40, 38), safe=HIGH)),
                (7.3, mcam('FULL 4 lob + dunk', [('bh', [7.2, 7.8, 8.4, 8.8])], ['O1', 'O5', 'X5', 'O2'], c2=(0, 40, 36), safe=HIGH))]
    C['HOOK'] = mcam('HOOK dunk', [('bh', [7.5, 8.0, 8.5])], ['O5', 'X5', 'O2'], c2=(-20, 58, 30), safe=FIN)
    C['BOX'] = mcam('BOX', [('bh', [0.0, 0.4])], ['O1', 'O2', 'O3', 'O4', 'O5', 'X2', 'X3', 'X4', 'X5'], c2=(0, 40, 36), safe=HIGH)
    C['SCR'] = mcam('OFF-BALL SCREENS', [('bh', [0.8, 1.6, 2.4, 3.0])], ['O2', 'O4', 'X4', 'O5', 'O3', 'X3', 'O1'], c2=(0, 36, 36), safe=HIGH)
    C['HO'] = mcam('HANDOFF', [('bh', [3.3, 3.9, 4.3, 4.6])], ['O1', 'O4', 'X1', 'X4'], c2=(0, 46, 28), safe=HIGH)
    C['BS'] = mcam('BACK SCREEN', [('bh', [5.4, 6.0, 6.6, 7.0])], ['O2', 'O5', 'X5', 'X2', 'O1'], c2=(0, 46, 32), safe=HIGH)
    C['DNK1'] = mcam('DUNK lob', [('bh', [6.9, 7.3, 7.6])], ['O1', 'O5', 'X5'], c2=(-30, 60, 34), safe=FIN)
    C['DNK2'] = mcam('DUNK finish', [('bh', [7.9, 8.3, 8.7])], ['O5', 'X5'], c2=(-34, 66, 28), safe=FIN)
    C['END'] = mcam('POST', [('bh', [8.8, 9.4, 10.0])], ['O5', 'X5', 'O2', 'X3'], c2=(-20, 50, 32), safe=(0.06, 0.08, 0.2, 0.3))
    return C


def captions(cuts):
    """(start, end, text) explanation lines -> word list with even word timing + group sizes"""
    s1 = cuts['s1']
    L = [(s1 + 0.25, s1 + 1.85, 'Box set. Two screens at once.'),
         (s1 + MK['pass1'] - P1A - 0.1, s1 + MK['hoT1'] - P1A + 0.4, 'Pass to the wing, handoff right back.'),
         (s1 + MK['bsSet'] - P1A - 0.2, s1 + MK['bsHit'] - P1A + 0.1, 'Now the screener gets screened.'),
         (s1 + MK['catch5'] - P1A - 0.1, s1 + S1 - 0.2, 'Big man open. Dunk.'),
         (cuts['b2'] + 0.15, cuts['b3'] - 0.1, 'Two screens send the shooters to both wings.'),
         (cuts['b3'] + 0.1, cuts['b4'] - 0.1, 'The guard gets the ball back on the move.'),
         (cuts['b4'] + 0.1, cuts['b5'] - 0.1, "Blind back screen on the big man's defender."),
         (cuts['b5'] + 0.1, cuts['e'] - 0.05, 'He catches in stride and nobody is home.')]
    W, G = [], []
    for a, b, txt in L:
        ws = txt.split(); n = len(ws); dt = (b - a) / n
        for i, w in enumerate(ws):
            W.append({'text': w, 'start': r3(a + i * dt), 'end': r3(a + (i + 1) * dt - 0.02)})
        G.append(n)                     # one phrase = one subtitle block (1-2 lines)
    return W, G


def build():
    global H1, S1, REAL, B1, B2, B3, B4, B5, EN
    cuts = {}
    t = 0.0
    for k, d in [('h1', H1), ('s1', S1), ('real', REAL), ('b1', B1), ('b2', B2), ('b3', B3), ('b4', B4), ('b5', B5), ('e', EN)]:
        cuts[k] = r3(t); t += d
    t_end = r3(t)
    if VOICE:
        cuts, t_end = vcuts()
        ks = list(cuts)
        L = {k: r3((cuts[ks[i + 1]] if i + 1 < len(ks) else t_end) - cuts[k]) for i, k in enumerate(ks)}
        H1, S1, REAL, B1, B2, B3, B4, B5, EN = (L[k] for k in ks)
    E = Edit(); C = cams()
    hold = lambda d, c: [key(0, c), key(d, c)]
    o5 = lambda fr, to: ring('O5', fr, to, GOLD, False, 1.2)
    # HOOK: the dunk (0.8x)
    rm = [[0, 6.95], [H1, 8.71]]
    E.add('h1', 'HOOK the dunk', 0.0, 'bh', rm, [key(0, C['DNK1']), key(H1, C['HOOK'])],
          [o5(0, H1), glow(r3(inv(rm, MK['make'])), H1)],
          [title(['THIS PLAY IS DESIGNED', 'TO FREE THE BIG MAN'], [1], 0.05, H1, TY, 84, noOut=True)], lo=0.5)
    # FULL PLAY, tactical, natural speed
    rm = [[0, P1A], [S1, P1B]]; lt = lambda pt: r3(inv(rm, pt))
    tk = []
    for k, (pt, c) in enumerate(C['TAC']):
        at = 0.0 if k == 0 else r3(inv(rm, pt))
        if k:
            tk.append(key(r3(at - 0.01), tk[-1]['rig']) if False else None)
        tk.append(key(at, c))
    tk = [k for k in tk if k] + [key(S1, C['TAC'][-1][1])]
    E.add('s1', 'FULL PLAY tactical 1.0x (keyed follow)', cuts['s1'], 'bh', rm, tk,
          [o5(0, S1), stag('O2', 'X5', MK['bsSet'], 3, lt(MK['bsSet'] - 0.1), lt(MK['bsHit'] + 0.2), 0.6),
           pdash('O1', 'O5', MK['lob'], MK['catch5'], lt(MK['lob'] - 0.1), lt(MK['catch5'] + 0.4))], lo=0.9, hi=1.05)
    # REAL placeholder (frozen tactical frame; replaced in compose)
    E.add('real', 'REAL FOOTAGE placeholder', cuts['real'], 'bh', [[0, 0.0], [REAL, 0.0]], hold(REAL, C['BOX']), lo=0.0)
    # BREAKDOWN
    rm = [[0, 0.0], [B1, 0.55]]
    E.add('b1', 'BOX FORMATION', cuts['b1'], 'bh', rm, hold(B1, C['BOX']), [box(0.1, B1), ring('O1', 0.1, B1, YEL, False, 1.05)],
          [label('BOX FORMATION', 0.0, B1)], lo=0.3)
    rm = [[0, 0.55], [B2, 2.95]]; lt = lambda pt: r3(inv(rm, pt))
    E.add('b2', 'OFF-BALL SCREENS', cuts['b2'], 'bh', rm, hold(B2, C['SCR']),
          [stag('O2', 'X4', MK['scr1Set'], 1, 0.0, B2), stag('O5', 'X3', MK['scr2Set'], 2, 0.0, B2),
           yroute('O4', MK['o4go'], MK['o4wing'], lt(max(0.56, MK['scr1Hit'] - 0.4)), B2), yroute('O3', MK['o3go'], MK['o3wing'], lt(MK['scr2Hit'] - 0.3), B2)],
          [label('OFF-BALL SCREENS', 0.0, B2)], lo=0.3, hi=1.1)
    rm = [[0, 2.45], [B3, 4.55]]; lt = lambda pt: r3(inv(rm, pt))
    E.add('b3', 'HANDOFF', cuts['b3'], 'bh', rm, hold(B3, C['HO']),
          [pdash('O1', 'O4', MK['pass1'], MK['catch1'], 0.0, lt(MK['catch1'] + 0.3)),
           ring('O4', lt(MK['hoT0'] - 0.5), lt(MK['hoT1'] + 0.25), WHITE, False, 1.0), ring('O1', lt(MK['hoT0'] - 0.5), lt(MK['hoT1'] + 0.25), YEL, False, 1.0)],
          [label('HANDOFF', 0.0, B3)], lo=0.3, hi=1.1)
    rm = [[0, 5.2], [B4, 7.0]]; lt = lambda pt: r3(inv(rm, pt))
    E.add('b4', 'BACK SCREEN', cuts['b4'], 'bh', rm, hold(B4, C['BS']),
          [o5(0, B4), stag('O2', 'X5', MK['bsSet'], 3, lt(MK['bsSet'] - 0.05), B4, 0.6), yroute('O5', MK['o5cut'], MK['catch5'], lt(MK['o5cut']), B4)],
          [label('BACK SCREEN', 0.0, B4)], lo=0.3)
    rm = [[0, 6.95], [0.9, 7.6], [B5, 8.75]] if VOICE else [[0, 6.85], [1.0, 7.6], [B5, 8.75]]; lt = lambda pt: r3(inv(rm, pt))
    E.add('b5', 'OPEN DUNK cinematic', cuts['b5'], 'bh', rm, [key(0, C['DNK1']), key(0.9, C['DNK1']), key(B5, C['DNK2'])],
          [o5(0, B5), pdash('O1', 'O5', MK['lob'], MK['catch5'], 0.0, lt(MK['catch5'] + 0.3)), trail(0.0, B5), glow(lt(MK['make']), B5)],
          [label('OPEN DUNK', 0.0, B5)], lo=0.3)
    rm = [[0, 8.75], [EN, 10.05]]
    E.add('e', 'CTA FOLLOW FOR MORE BASKETBALL IQ', cuts['e'], 'bh', rm, [key(0, C['DNK2']), key(EN, C['END'])], [],
          [chip('FOLLOW FOR MORE', 0.15, EN, 54, 'white', 820), chip('BASKETBALL IQ', 0.15, EN, 84, 'gold', 910),
           logo(0.5, EN, 1080, 170)], lo=0.3)
    if VOICE:
        W, G = VW, PHRASES
        hide = [[0.0, cuts['s1']], [cuts['real'], cuts['b1']], [cuts['e'], t_end]]
        voice = 'bhbs/voice/mix.final.wav'
    else:
        W, G = captions(cuts)
        hide = [[cuts['real'], cuts['b2']], [cuts['e'], t_end]]
        voice = 'bhbs/silence.wav'
    props = episode('e2a-box-handoff-into-back-screen', 'BOX HANDOFF INTO BACK SCREEN', voice, W, G, E.shots, t_end, hide, [],
                    plays=['bh'])
    ep = props['episode']
    ep['tail'] = r3(t_end - W[-1]['end'])
    ep['subtitleStyle'] = 'white'
    ep['subtitlePlate'] = False
    return props, {'duration': t_end, 'cuts': cuts, 'speeds': E.speeds, 'camera_report': V.CAMERA_REPORT}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--meta')
    a = ap.parse_args()
    props, meta = build()
    json.dump(props, open(a.out, 'w'))
    if a.meta:
        json.dump(meta, open(a.meta, 'w'), indent=1)
    print(json.dumps({k: v for k, v in meta.items() if k != 'camera_report'}))
