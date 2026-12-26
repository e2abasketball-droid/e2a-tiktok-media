"""Caption / title cue sheet for E2A x OSE V001 -> cues.json (read by the Remotion project).
Token = (display text, take, word index in that take). Times come from words.json (real voice alignment)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import timeline as T, words as Wd
W = Wd.build()
by = {}
for w in W: by.setdefault(w['take'], []).append(w)
HOOK = T.HOOK
WHITE, ORANGE = 'white', 'orange'

def L(size, weight, toks, color=WHITE, upper=True, track=None, lh=None):
    return dict(size=size, weight=weight, upper=upper, color=color,
                track=(track if track is not None else (0.025 if weight >= 700 else 0.06) if upper else 0.0),
                lh=lh or (0.98 if upper else 1.08),
                words=[dict(text=t, t=by[tk][i]['start'], end=by[tk][i]['end'], **({'color': c} if c else {}))
                       for (t, tk, i, *rest) in toks for c in [rest[0] if rest else None]])

SCRIM = {'c01', 'c03', 'c04', 'c07', 'c12a', 'c12b', 'c13', 'c15', 'c16', 'c19'}

def C(cid, a, b, x, y, lines, anchor='top', align='left', exit='cut', kind='caption', **kw):
    if cid in SCRIM and not (HOOK == 'B' and cid == 'c03' and False): kw.setdefault('scrim', 0.30)
    return dict(id=cid, start=a, end=b, x=x, y=y, anchor=anchor, align=align, exit=exit, kind=kind, lines=lines, **kw)

A = 'A01'
if HOOK == 'A':
    hook = [
        C('c01', 0.0, 1.08, 96, 680, [L(54, 500, [('WHAT', A, 0), ('IF', A, 1)]),
                                     L(96, 800, [('YOUR', A, 2), ("TEAM'S", A, 3)], ORANGE)], anchor='bottom'),
        C('c02', 1.08, 2.78, 510, 1110, [L(46, 500, [('NEXT', A, 4)]), L(58, 800, [('BASKETBALL', A, 5)]),
                                        L(58, 800, [('EXPERIENCE', A, 6)])], align='center'),
        C('c03', 2.78, 5.0, 96, 680, [L(70, 800, [('THOUSANDS', A, 8), ('OF', A, 9)]), L(96, 800, [('KILOMETERS', A, 10)], ORANGE),
                                     L(50, 500, [('AWAY', A, 11), ('FROM', A, 12), ('HOME?', A, 13)])], anchor='bottom'),
    ]
else:
    hook = [
        C('c01', 0.0, 2.78, 96, 680, [L(52, 500, [('WHAT', A, 0), ('IF', A, 1)]), L(92, 800, [('YOUR', A, 2), ("TEAM'S", A, 3)], ORANGE),
                                     L(66, 800, [('NEXT', A, 4), ('BASKETBALL', A, 5)]), L(66, 800, [('EXPERIENCE', A, 6)])], anchor='bottom'),
        C('c02', 2.78, 4.07, 505, 1160, [L(46, 500, [('THOUSANDS', A, 8), ('OF', A, 9)]), L(60, 800, [('KILOMETERS', A, 10)], ORANGE)], align='center'),
        C('c03', 4.07, 5.0, 96, 680, [L(70, 800, [('AWAY', A, 11), ('FROM', A, 12), ('HOME?', A, 13)])], anchor='bottom'),
    ]
B, M, A4, A5, A6, A7, A8 = 'A02', 'A03', 'A04', 'A05', 'A06', 'A07', 'A08'
CUES = hook + [
    C('c04', 5.0, 6.66, 96, 680, [L(56, 600, [('The', B, 0), ('best', B, 1), ('way', B, 2), ('for', B, 3), ('a', B, 4), ('team', B, 5)], upper=False),
                                 dict(**L(56, 300, [('to', B, 6)], upper=False), tail=L(78, 800, [('grow', B, 7)], ORANGE, upper=False))],
      anchor='bottom'),
    C('c05', 6.66, 7.24, 96, 840, [L(84, 800, [('LEAVE', B, 10)]), L(84, 800, [('HOME', B, 11)])]),
    C('c06', 7.24, 8.40, 70, 690, [L(46, 500, [('FACE', B, 12), ('NEW', B, 13)]), L(60, 800, [('OPPONENTS', B, 14)])]),
    C('c07', 8.40, 9.30, 96, 680, [dict(**L(56, 300, [('and', B, 15)], upper=False), tail=L(56, 600, [('experience', B, 16)], upper=False))], anchor='bottom'),
    C('c08', 9.30, 11.067, 96, 300, [L(46, 500, [('A', B, 17), ('NEW', B, 18)]), L(72, 800, [('BASKETBALL', B, 19)]),
                                    L(72, 800, [('CULTURE.', B, 20)], ORANGE)]),
    C('c09', 11.067, 13.25, 96, 430, [L(52, 400, [("That's", M, 0), ('the', M, 1)], upper=False), L(66, 600, [('reason', M, 2), ('why', M, 3)], upper=False),
                                     L(52, 400, [('we', M, 4), ('created', M, 5), ('the', M, 6)], upper=False)]),
    dict(id='title', kind='title', start=13.25, end=16.0, kicker=dict(text='E2A', t=by[M][7]['start']),
         words=[dict(text='SPAIN', t=by[M][8]['start']), dict(text='TEAM', t=by[M][9]['start']), dict(text='TOURS', t=by[M][10]['start'])],
         lockup_t=15.02, exit_t=15.80),
    C('c11', 16.0, 17.31, 96, 690, [L(80, 800, [('TRAINING', A4, 0)]), L(80, 800, [('CAMPS', A4, 1)])]),
    C('c12a', 17.31, 18.62, 96, 610, [L(100, 800, [('GAMES', A4, 2)]), L(42, 500, [('AGAINST', A4, 3), ('SPANISH', A4, 5), ('TEAMS', A4, 6)], track=0.07)],
      anchor='bottom', exit='fade'),
    C('c12b', 18.70, 20.067, 96, 610, [L(80, 800, [('INTERNATIONAL', A4, 9)]), L(80, 800, [('COMPETITION', A4, 10)])], anchor='bottom'),
    C('c13', 20.067, 21.08, 96, 600, [L(76, 800, [('EVERY', A5, 0), ('TEAM', A5, 1)]), L(76, 800, [('IS', A5, 2), ('DIFFERENT', A5, 3)])], anchor='bottom'),
    C('c14', 21.08, 22.30, 96, 340, [L(52, 400, [('so', A5, 4), ('we', A5, 5), ('design', A5, 6)], upper=False),
                                    L(68, 600, [('each', A5, 7), ('program', A5, 8)], upper=False)]),
    C('c15', 22.30, 23.60, 96, 600, [L(50, 500, [('AROUND', A5, 9)]), L(88, 800, [('YOUR', A5, 10), ('PLAYERS', A5, 11)], ORANGE)], anchor='bottom'),
    C('c16', 23.60, 25.41, 96, 700, [L(52, 300, [('Because', A6, 0), ('the', A6, 1), ('best', A6, 2)], upper=False),
                                    L(60, 600, [('basketball', A6, 3), ('experiences', A6, 4)], upper=False)], anchor='bottom'),
    C('c17', 25.41, 26.20, 64, 860, [L(48, 500, [("AREN'T", A6, 5)]), L(48, 500, [('JUST', A6, 6)]), L(48, 500, [('ABOUT', A6, 7)])]),
    C('c18', 26.20, 27.60, 96, 300, [L(56, 700, [('BECOMING', A6, 8)]), L(92, 800, [('BETTER', A6, 9)], ORANGE), L(92, 800, [('PLAYERS.', A6, 10)], ORANGE)]),
    C('c19', 27.60, 28.27, 96, 510, [L(60, 600, [("They're", A7, 0), ('about', A7, 1)], upper=False)], anchor='bottom'),
    C('c20', 28.27, 30.267, 540, 290, [L(60, 700, [('BECOMING', A7, 2), ('A', A7, 3)]), L(100, 800, [('BETTER', A7, 4), ('TEAM.', A7, 5)], ORANGE)],
      align='center', sheen_t=29.70),
    C('c21', 30.267, 34.5, 540, 660, [L(76, 800, [('BRING', A8, 0), ('YOUR', A8, 1), ('TEAM', A8, 2)]), L(104, 800, [('TO', A8, 3), ('SPAIN.', A8, 4)], ORANGE)],
      align='center', exit='hold', move=dict(t=31.637, dur=0.6, y=470)),
    dict(id='end', kind='end', start=31.637, end=34.5, cta_t=31.95, word_t=32.12, lockup_t=32.50),
]
if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ose/rm/public/cues.json'
    os.makedirs(os.path.dirname(out), exist_ok=True)
    snap = lambda t: int(t * T.FPS + 0.5) / T.FPS   # same frame rounding as the picture cuts (build_pic.fr)
    for c in CUES:
        c['start'], c['end'] = snap(c['start']), snap(c['end'])
    json.dump(dict(hook=HOOK, fps=T.FPS, duration=T.DUR, cues=CUES), open(out, 'w'), indent=1)
    print('cues', len(CUES), '->', out)
