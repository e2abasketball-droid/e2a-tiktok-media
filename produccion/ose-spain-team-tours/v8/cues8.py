"""V008 cues = V007 cues; only the four A05 subtitle phrases are re-timed to the words of the new A05 recording
(a05c ends / a05d starts on the spoken "around", 0.07 s after the s6c cut, because the new "program" runs past that cut).
V007 cues = V006 cues on the V007 words/timeline (subtitles follow the moved voices); s2b scrim much lighter (the real
image of the court is kept, only a soft top shade for the title on the dark wall).
V006 Signature Campaign cues. Built from the V004/V005 cue system, re-timed to the V006 narration (Marcos breath cut:
everything after A03 is 0.33 s earlier) and the V006 timeline. Typography: L1 titles Barlow Condensed 800/700 (Title6),
L2 strategic words in orange, L3 subtitles Barlow Semi Condensed 600 (Caption6), white, inside the IG/TikTok safe zone.
Words that the picture already carries (E2A PRESENTS, WHAT IF YOUR TEAM, FACE NEW OPPONENTS, BASKETBALL CULTURE,
E 2 A / SPAIN TEAM TOURS) are not repeated as overlays."""
import json, sys
sys.path.insert(0, '/tmp/ose7/v7'); import voice_edl7 as V, tl7 as tl6
W = json.load(open('/tmp/ose8/voice/words8.json'))
by = {}
for w in W: by.setdefault(w['take'], []).append(w)
by['A02'][15]['s'] = round(min(by['A02'][15]['s'], by['A02'][16]['s'] - 0.09), 3)     # aligner put "and" after "experience"
def T(tk, i): return by[tk][i]['s']
CUTS = sorted({a / 30 for _, a, b, *_ in tl6.SHOTS} | {tl6.DUR_F / 30})
def snap_end(t, tol=0.3):
    c = min(CUTS, key=lambda x: abs(x - t)); return round(c, 3) if abs(c - t) <= tol else round(t, 3)
def cut(sid): return round([a for s, a, *_ in tl6.SHOTS if s == sid][0] / 30, 3)
SUB_Y, SUB_SIZE, SUB_W = 1440, 62, 600
def sub(id, tk, lines, end=None, y=SUB_Y, orange=()):
    ws = [[dict(text=tx, t=round(T(tk, i), 3), **({'c': 'orange'} if tx.strip(',.?') in orange else {})) for i, tx in ln] for ln in lines]
    st = ws[0][0]['t'] - 0.05
    return dict(id=id, kind='cap', start=round(st, 3), end=end, y=y, exit=0.08,
                lines=[dict(size=SUB_SIZE, weight=SUB_W, track=0.005, words=l) for l in ws])

def cues():
    C = []
    # S1 E2A PRESENTS is painted in the wall band of s1b (fx). S2a WHAT IF YOUR TEAM behind Alfred (fx).
    C.append(sub('a01a', 'A01', [[(4, 'next'), (5, 'basketball')], [(6, 'experience'), (7, 'was')]], end=cut('s2b')))
    # S2b THE COURT BECOMES THE DESTINATION (fx: lines painted on the court) + distance typography (no numbers, no origin).
    # V007: only a soft shade behind the title on the already dark wall; the court itself is not darkened.
    C.append(dict(kind='scrim', start=cut('s2b'), end=cut('s3a'), fin=0.15, fout=0.12,
                  css='linear-gradient(180deg, rgba(0,0,0,0.30) 0%, rgba(0,0,0,0.12) 14%, rgba(0,0,0,0) 22%)'))
    C.append(dict(kind='title', id='distance', start=cut('s2b') - 0.06, end=cut('s3a'), x=540, y=262, align='center', exit=0.14, lines=[
        dict(size=150, spread=[5.3, 7.4, 0.0, 0.06], words=[dict(text='THOUSANDS', t=T('A01', 8))]),
        dict(size=78, weight=700, spread=[5.7, 7.4, 0.08, 0.32], words=[dict(text='OF', t=T('A01', 9), c='orange'), dict(text='KILOMETERS', t=T('A01', 10), c='orange')], gap=10)]))
    C.append(sub('a01b', 'A01', [[(11, 'away'), (12, 'from'), (13, 'home?')]], end=cut('s3a')))
    # S3 Adria; FACE NEW OPPONENTS on the parquet (fx), BASKETBALL CULTURE on the wall (fx)
    C += [sub('a02a', 'A02', [[(0, 'The'), (1, 'best'), (2, 'way')]], end=T('A02', 3) - 0.04),
          sub('a02b', 'A02', [[(3, 'for'), (4, 'a'), (5, 'team'), (6, 'to'), (7, 'grow,')]], end=T('A02', 8) - 0.04, orange=('grow',)),
          sub('a02c', 'A02', [[(8, 'is'), (9, 'to'), (10, 'leave'), (11, 'home,')]], end=snap_end(T('A02', 12) - 0.04), orange=('leave', 'home')),
          sub('a02e', 'A02', [[(15, 'and'), (16, 'experience')]], end=T('A02', 17) - 0.03),
          sub('a02f', 'A02', [[(17, 'a'), (18, 'new')]], end=cut('s3e'))]
    # S4 Marcos (one subtitle phrase per shot); E 2 A painted on the parquet (s4b) and SPAIN TEAM TOURS on the wall/floor (s4c)
    C += [sub('a03a', 'A03', [[(0, "That's"), (1, 'the'), (2, 'reason'), (3, 'why')]], end=cut('s4b'), y=1478),
          sub('a03b', 'A03', [[(4, 'we'), (5, 'created'), (6, 'the')]], end=round(T('A03', 7) - 0.20, 3))]
    # S5 services: one idea per shot, in the free wall space of each shot
    C.append(dict(kind='title', id='camps', start=cut('s5a'), end=cut('s5b'), x=1010, y=690, align='right', exit=0.1, lines=[
        dict(size=124, words=[dict(text='TRAINING', t=max(T('A04', 0), cut('s5a') + 0.04))]), dict(size=124, words=[dict(text='CAMPS', t=T('A04', 1), c='orange')], gap=0)]))
    C.append(dict(kind='title', id='games', start=cut('s5b'), end=cut('s5c'), x=70, y=740, align='left', exit=0.1, lines=[
        dict(size=66, weight=700, track=0.04, words=[dict(text='GAMES', t=T('A04', 2)), dict(text='AGAINST', t=T('A04', 3))]),
        dict(size=128, words=[dict(text='SPANISH', t=T('A04', 5), c='orange')], gap=6),
        dict(size=128, words=[dict(text='TEAMS', t=T('A04', 6), c='orange')], gap=0)]))
    C.append(dict(kind='title', id='intl', start=cut('s5c') + 0.2, end=cut('s6a'), x=1010, y=410, align='right', exit=0.12, lines=[
        dict(size=68, weight=700, track=0.04, words=[dict(text='AN', t=T('A04', 8)), dict(text='INTERNATIONAL', t=T('A04', 9))]),
        dict(size=128, words=[dict(text='COMPETITION', t=T('A04', 10), c='orange')], gap=6)]))
    # S6 Adria + whiteboard comes alive (fx) + rings under the players (fx)
    C += [sub('a05a', 'A05', [[(0, 'Every'), (1, 'team'), (2, 'is'), (3, 'different,')]], end=T('A05', 4) - 0.03),
          sub('a05b', 'A05', [[(4, 'so'), (5, 'we'), (6, 'design')]], end=T('A05', 7) - 0.03, y=1330),       # whiteboard: over the dark hoodie, clear of the ball
          sub('a05c', 'A05', [[(7, 'each'), (8, 'program')]], end=round(T('A05', 9) - 0.05, 3), orange=('program',), y=1330),   # V008
          sub('a05d', 'A05', [[(9, 'around'), (10, 'your'), (11, 'players.')]], end=cut('s7a'), orange=('your', 'players'))]   # V008
    # S7 BETTER PLAYERS -> BETTER TEAM (BETTER fixed; PLAYERS -> TEAM on the cut after "team")
    C += [sub('a06a', 'A06', [[(0, 'Because'), (1, 'the'), (2, 'best')]], end=T('A06', 3) - 0.03),
          sub('a06b', 'A06', [[(3, 'basketball'), (4, 'experiences')]], end=snap_end(T('A06', 5) - 0.03, 0.1)),
          sub('a06c', 'A06', [[(5, "aren't"), (6, 'just'), (7, 'about')], [(8, 'becoming')]], end=max(cut('s7c'), T('A06', 9)), y=560),   # dribble shot: above the player, ball stays clear. V007: A06 is 0.133 s later, so "becoming" now ends 4 f after the music cut; the caption stays until "better" is spoken
          sub('a07a', 'A07', [[(0, "They're"), (1, 'about')]], end=T('A07', 2) - 0.03),
          sub('a07b', 'A07', [[(2, 'becoming'), (3, 'a')]], end=T('A07', 4) - 0.02)]
    C.append(dict(kind='scrim', start=cut('s7c'), end=cut('s8a'), fin=0.15, fout=0.12,
                  css='radial-gradient(ellipse 70% 22% at 22% 20%, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0.25) 60%, rgba(0,0,0,0) 100%)'))
    C.append(dict(kind='title', id='better', start=cut('s7c'), end=cut('s8a'), x=56, y=250, align='left', exit=0.1, lines=[
        dict(size=112, words=[dict(text='BETTER', t=max(cut('s7c') + 0.01, T('A06', 9)))]),   # V007: on the spoken "better" (27.438), handing over from the a06c caption
        dict(size=112, words=[dict(text='PLAYERS', t=T('A06', 10), c='orange')], gap=0,
             swap=dict(t=cut('s7d'), words=[dict(text='TEAM', t=cut('s7d'), c='orange')]))]))
    # S8 invitation headline carried across the cut into the real swish; DM US "SPAIN" (V001 brief CTA) + official lockup on the ball
    C.append(dict(kind='scrim', start=cut('s8a'), end=35.0, fin=0.2, fout=0.01,
                  css='linear-gradient(180deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0.42) 30%, rgba(0,0,0,0.12) 52%, rgba(0,0,0,0) 62%)'))
    C.append(dict(kind='title', id='bring', start=cut('s8a'), end=35.01, x=540, y=290, align='center', exit=0.01, lines=[
        dict(size=112, words=[dict(text=x, t=max(round(T('A08', i), 3), cut('s8a') + 0.01)) for i, x in enumerate(['BRING', 'YOUR', 'TEAM'])]),
        dict(size=160, words=[dict(text='TO', t=T('A08', 3)), dict(text='SPAIN', t=T('A08', 4), c='orange')], gap=0)]))
    C.append(dict(kind='end6', start=32.5, dm_t=32.60, word_t=32.68, lockup_t=32.76, glint_t=33.35, y=600, lockup_y=940, lockup_scale=1.0))
    C.append(dict(kind='flare', t=32.58, x=345, y=1335, r=170, dur=0.6))
    return C

if __name__ == '__main__':
    C = cues(); prev = 0.0
    for c in C:                                            # never two subtitle phrases on the same frame
        if c['kind'] == 'cap':
            nxt = [x for x in CUTS if c['start'] < x <= c['start'] + 0.1]
            if nxt: c['start'] = round(nxt[0], 3)            # a phrase never appears a frame or two before a picture cut
            if c['start'] < prev: c['start'] = round(prev, 3)
            prev = c['end']
    out = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ose2/rm/public/v8/cues_V8.json'
    json.dump(dict(cues=C), open(out, 'w'), indent=0)
    for c in C:
        if c['kind'] in ('cap', 'title'):
            print(c['kind'], c.get('id'), c['start'], c['end'], ' / '.join(' '.join(w['text'] for w in l['words']) for l in c['lines']))
