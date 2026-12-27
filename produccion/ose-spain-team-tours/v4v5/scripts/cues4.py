"""Cues for V004 (and the shared base of V005): subtitles from the real word timings of the edited narration (script spelling),
titles landing on the spoken syllables, per-shot placement away from faces/ball and inside the IG/TikTok safe zone."""
import json, sys
sys.path.insert(0, '/tmp/ose4/scripts'); import voice_edl as V, tl4
W = json.load(open('/tmp/ose4/analysis/words_edit.json'))
by = {}
for w in W: by.setdefault(w['take'], []).append(w)
def T(tk, i): return by[tk][i]['s']
CUTS = sorted({a / 30 for _, a, b, *_ in tl4.SHOTS} | {tl4.DUR_F / 30})
def snap_end(t, tol=0.3):
    c = min(CUTS, key=lambda x: abs(x - t)); return round(c, 3) if abs(c - t) <= tol else round(t, 3)
SUB_Y, SUB_SIZE = 1440, 56
def sub(id, tk, lines, end=None, y=SUB_Y, orange=()):
    """lines: list of lists of (index, text). orange: texts to colour."""
    ws = [[dict(text=tx, t=round(T(tk, i), 3), **({'c': 'orange'} if tx.strip(',.?') in orange else {})) for i, tx in ln] for ln in lines]
    st = ws[0][0]['t'] - 0.05
    return dict(id=id, kind='cap', start=round(st, 3), end=end, y=y, exit=0.08,
                lines=[dict(size=SUB_SIZE, weight=600, track=0.0, words=l) for l in ws])
def reelA03(t): return round(V.layout()['A03'] + V.take_to_edited('A03', t), 3)

def base_cues():
    C = []
    # S1: E2A PRESENTS on the wide OSE court (clean cuts on music onsets 0.80 / 1.90)
    C.append(dict(kind='presents', start=0.82, end=1.9, word_t=1.16, exit_t=1.74, y=410))
    # S2: hook typography above Alfred's head (face never covered)
    C.append(dict(kind='scrim', start=2.567, end=4.62, fin=0.25, fout=0.25,
                  css='linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.32) 28%, rgba(0,0,0,0) 44%)'))
    C.append(dict(kind='title', id='yourteam', start=2.54, end=4.62, x=540, y=282, align='center', exit=0.18, lines=[
        dict(size=50, weight=700, track=0.24, words=[dict(text='WHAT', t=T('A01', 0)), dict(text='IF', t=T('A01', 1))]),
        dict(size=132, words=[dict(text='YOUR', t=T('A01', 2))], gap=6),
        dict(size=212, words=[dict(text='TEAM', t=T('A01', 3), c='orange')], gap=0)]))
    C.append(sub('a01a', 'A01', [[(4, 'next'), (5, 'basketball')], [(6, 'experience'), (7, 'was')]], end=5.3))
    # S2b: distance = typography that slowly drifts apart (no numbers, no origin)
    C.append(dict(kind='scrim', start=5.333, end=7.467, fin=0.15, fout=0.12,
                  css='linear-gradient(180deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0.3) 20%, rgba(0,0,0,0) 30%)'))
    C.append(dict(kind='title', id='distance', start=5.27, end=7.467, x=540, y=272, align='center', exit=0.14, lines=[
        dict(size=112, spread=[5.3, 7.4, 0.0, 0.08], words=[dict(text='THOUSANDS', t=T('A01', 8))]),
        dict(size=60, spread=[5.7, 7.4, 0.08, 0.36], words=[dict(text='OF', t=T('A01', 9), c='orange'), dict(text='KILOMETERS', t=T('A01', 10), c='orange')], gap=12)]))
    C.append(sub('a01b', 'A01', [[(11, 'away'), (12, 'from'), (13, 'home?')]], end=7.467))
    # S3 Adria
    C += [sub('a02a', 'A02', [[(0, 'The'), (1, 'best'), (2, 'way')]], end=T('A02', 3) - 0.04),
          sub('a02b', 'A02', [[(3, 'for'), (4, 'a'), (5, 'team'), (6, 'to'), (7, 'grow,')]], end=T('A02', 8) - 0.04, orange=('grow',)),
          sub('a02c', 'A02', [[(8, 'is'), (9, 'to'), (10, 'leave'), (11, 'home,')]], end=snap_end(T('A02', 12) - 0.04), orange=('leave', 'home')),
          sub('a02d', 'A02', [[(12, 'face'), (13, 'new'), (14, 'opponents,')]], end=T('A02', 15) - 0.04, orange=('new', 'opponents')),
          sub('a02e', 'A02', [[(15, 'and'), (16, 'experience')]], end=T('A02', 17) - 0.03),
          sub('a02f', 'A02', [[(17, 'a'), (18, 'new'), (19, 'basketball'), (20, 'culture.')]], end=13.1, orange=('basketball', 'culture'))]
    # S4 Marcos: phrase, then the program title on the spelled letters E-2-A, SPAIN dominant
    C += [sub('a03a', 'A03', [[(0, "That's"), (1, 'the'), (2, 'reason'), (3, 'why')]], end=T('A03', 4) - 0.03, y=1478),
          sub('a03b', 'A03', [[(4, 'we'), (5, 'created')]], end=14.933)]
    e, two, a = reelA03(2.10), reelA03(2.435), reelA03(2.88)
    C.append(dict(kind='scrim', start=14.933, end=17.333, fin=0.2, fout=0.12,
                  css='radial-gradient(ellipse 90% 30% at 50% 22%, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.38) 60%, rgba(0,0,0,0) 100%)'))
    C.append(dict(kind='title', id='program', start=14.933, end=17.333, x=540, y=268, align='center', exit=0.12, lines=[
        dict(size=58, weight=700, track=0.4, words=[dict(text='E', t=e), dict(text='2', t=two), dict(text='A', t=a)]),
        dict(size=262, words=[dict(text='SPAIN', t=T('A03', 8) - 0.02, c='orange')], gap=4),
        dict(size=112, words=[dict(text='TEAM', t=T('A03', 9)), dict(text='TOURS', t=T('A03', 10))], gap=0)]))
    # S5 services, typography in the free wall space of each shot
    C.append(dict(kind='title', id='camps', start=17.333, end=18.533, x=1010, y=900, align='right', exit=0.1, lines=[
        dict(size=96, words=[dict(text='TRAINING', t=T('A04', 0))]), dict(size=96, words=[dict(text='CAMPS', t=T('A04', 1), c='orange')])]))
    C.append(dict(kind='title', id='games', start=18.533, end=19.767, x=70, y=760, align='left', exit=0.1, lines=[
        dict(size=54, weight=700, track=0.04, words=[dict(text='GAMES', t=T('A04', 2)), dict(text='AGAINST', t=T('A04', 3))]),
        dict(size=100, words=[dict(text='SPANISH', t=T('A04', 5), c='orange')], gap=8),
        dict(size=100, words=[dict(text='TEAMS', t=T('A04', 6), c='orange')])]))
    C.append(dict(kind='title', id='intl', start=19.767, end=21.467, x=1010, y=430, align='right', exit=0.12, lines=[
        dict(size=56, weight=700, track=0.04, words=[dict(text='AN', t=T('A04', 8)), dict(text='INTERNATIONAL', t=T('A04', 9))]),
        dict(size=100, words=[dict(text='COMPETITION', t=T('A04', 10), c='orange')], gap=8)]))
    # S6 Adria + whiteboard
    ev = by['A05'][0]['s']
    C += [dict(sub('a05a', 'A05', [[(0, 'Every'), (0, 'team'), (1, 'is'), (2, 'different,')]], end=T('A05', 3) - 0.03)),
          sub('a05b', 'A05', [[(3, 'so'), (4, 'we'), (5, 'design')]], end=T('A05', 6) - 0.03),
          sub('a05c', 'A05', [[(6, 'each'), (7, 'program')]], end=T('A05', 8) - 0.03, orange=('program',)),
          sub('a05d', 'A05', [[(8, 'around'), (9, 'your'), (10, 'players.')]], end=24.833, orange=('your', 'players'))]
    C[-4]['lines'][0]['words'][1]['t'] = round(ev + 0.17, 3)        # "team" inside the merged STT token
    # S7 BETTER PLAYERS -> BETTER TEAM (BETTER fixed; PLAYERS -> TEAM on the cut + music downbeat)
    C += [sub('a06a', 'A06', [[(0, 'Because'), (1, 'the'), (2, 'best')]], end=T('A06', 3) - 0.03),
          sub('a06b', 'A06', [[(3, 'basketball'), (4, 'experiences')]], end=snap_end(T('A06', 5) - 0.03, 0.1)),
          sub('a06c', 'A06', [[(5, "aren't"), (6, 'just'), (7, 'about')], [(8, 'becoming')]], end=27.633),
          sub('a07a', 'A07', [[(0, 'They'), (1, 'are'), (2, 'about')]], end=T('A07', 3) - 0.03),
          sub('a07b', 'A07', [[(3, 'becoming'), (4, 'a')]], end=T('A07', 5) - 0.02)]
    C.append(dict(kind='scrim', start=27.633, end=31.033, fin=0.15, fout=0.12,
                  css='radial-gradient(ellipse 70% 22% at 22% 20%, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0.25) 60%, rgba(0,0,0,0) 100%)'))
    C.append(dict(kind='title', id='better', start=27.633, end=31.033, x=56, y=262, align='left', exit=0.1, lines=[
        dict(size=86, words=[dict(text='BETTER', t=27.64)]),
        dict(size=86, words=[dict(text='PLAYERS', t=T('A06', 10), c='orange')], swap=dict(t=30.30, words=[dict(text='TEAM', t=30.30, c='orange')]))]))
    # S8 invitation headline (spoken words) carried across the cut into the real swish; DM + lockup land with the ball
    C.append(dict(kind='scrim', start=31.033, end=35.0, fin=0.2, fout=0.01,
                  css='linear-gradient(180deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0.42) 30%, rgba(0,0,0,0.12) 52%, rgba(0,0,0,0) 62%)'))
    C.append(dict(kind='title', id='bring', start=31.033, end=35.01, x=540, y=300, align='center', exit=0.01, lines=[
        dict(size=86, words=[dict(text=x, t=max(round(T('A08', i), 3), 31.04)) for i, x in enumerate(['BRING', 'YOUR', 'TEAM'])]),
        dict(size=124, words=[dict(text='TO', t=T('A08', 3)), dict(text='SPAIN', t=T('A08', 4), c='orange')], gap=6)]))
    C.append(dict(kind='end4', start=32.5, dm_t=32.60, word_t=32.68, lockup_t=32.76, glint_t=33.35, y=600, lockup_y=905))
    return C

if __name__ == '__main__':
    C = base_cues()
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ose2/rm/public/v4/cues_V4.json'
    json.dump(dict(cues=C), open(out, 'w'), indent=0)
    caps = [c for c in C if c['kind'] == 'cap']
    for c in caps: print(c['id'], c['start'], c['end'], ' / '.join(' '.join(w['text'] for w in l['words']) for l in c['lines']))
