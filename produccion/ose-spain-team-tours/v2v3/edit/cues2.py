"""V002 cue sheet: captions (word = spoken time), intro title, program title, end card. All windows snapped to frames."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tl2
FPS = tl2.FPS
V001 = {'A01': 0.0, 'A02': 5.0, 'A03': 11.05, 'A04': 16.0, 'A05': 20.07, 'A06': 23.59, 'A07': 27.59, 'A08': 30.25}
W = {}
for x in json.load(open('/tmp/ose/edit/words.json')):
    W.setdefault(x['take'], []).append(dict(text=x['text'], s=x['start'] - V001[x['take']], e=x['end'] - V001[x['take']]))
def wt(take, i): return round(tl2.VOICE[take] / FPS + W[take][i]['s'], 3)
def we(take, i): return tl2.VOICE[take] / FPS + W[take][i]['e']
f2t = lambda f: round(f / FPS, 4)

N = dict(size=62, weight=700)                  # normal caption line
SM = dict(size=48, weight=600)                 # small line of a hero caption
def words(take, i0, i1, orange=(), upper=False):
    out = []
    for i in range(i0, i1 + 1):
        t = W[take][i]['text']; t = t.upper().rstrip(',.') if upper else t
        out.append(dict(text=t, t=wt(take, i), **({'c': 'orange'} if i in orange else {})))
    return out
def cap(cid, f0, f1, lines, y=1495, exit=0.1):
    return dict(id=cid, kind='cap', start=f2t(f0), end=f2t(f1), y=y, lines=lines, exit=exit)
def fast_end(take, i, f_cut, tail=0.3):
    return min(f_cut, int((we(take, i) + tail) * FPS + 0.5))

def build(intro='A'):
    C = []
    pres_start = 39 if intro == 'C' else 56
    C.append(dict(kind='presents', start=f2t(pres_start), end=f2t(84), word_t=f2t(pres_start) + 0.14, exit_t=2.56, y=880))
    C += [
     cap('c01', 86, 127, [dict(**N, words=words('A01', 0, 4, orange=(2, 3)))]),
     cap('c02', 127, 161, [dict(**N, words=words('A01', 5, 7, orange=(5, 6)))]),
     cap('c03', 161, 208, [dict(size=112, weight=800, color='orange', words=words('A01', 8, 8, upper=True)),
                           dict(size=74, weight=800, words=words('A01', 9, 10, upper=True))], y=1080),
     cap('c04', 208, 237, [dict(**N, words=words('A01', 11, 13))]),
     cap('c05', 237, 263, [dict(**N, words=words('A02', 0, 3))]),
     cap('c06', 263, 282, [dict(**N, words=words('A02', 4, 7, orange=(7,)))]),
     cap('c07', 282, 305, [dict(**N, words=words('A02', 8, 11))]),
     cap('c08', 305, 345, [dict(**N, words=words('A02', 12, 14, orange=(13, 14)))]),
     cap('c09', 345, 378, [dict(**N, words=words('A02', 15, 18))]),
     cap('c10', 378, fast_end('A02', 20, 422), [dict(**N, words=words('A02', 19, 20, orange=(19, 20)))]),
     cap('c11', 422, 463, [dict(**N, words=words('A03', 0, 3))]),
     cap('c12', 463, 490, [dict(**N, words=words('A03', 4, 6))]),
    ]
    C.append(dict(kind='program', start=f2t(490), end=f2t(561), t=[wt('A03', 7), wt('A03', 8), wt('A03', 9), wt('A03', 10)],
                  lockup_t=round(wt('A03', 10) + 0.12, 3), exit_t=f2t(561) - 0.14, y=560))
    C += [
     cap('c13', 561, 600, [dict(size=108, weight=800, color='orange', words=words('A04', 0, 0, upper=True)),
                           dict(size=108, weight=800, color='orange', words=words('A04', 1, 1, upper=True))], y=1120),
     cap('c14', 600, 639, [dict(size=120, weight=800, color='orange', words=words('A04', 2, 2, upper=True)),
                           dict(**SM, gap=10, words=words('A04', 3, 6))]),
     cap('c15', 639, fast_end('A04', 10, 690, 0.5), [dict(**SM, words=words('A04', 7, 8)),
                           dict(size=80, weight=800, gap=8, words=words('A04', 9, 9, upper=True)),
                           dict(size=80, weight=800, color='orange', words=words('A04', 10, 10, upper=True))]),
     cap('c16', 690, 721, [dict(**N, words=words('A05', 0, 3, orange=(3,)))]),
     cap('c17', 721, 758, [dict(**N, words=words('A05', 4, 8, orange=(7, 8)))]),
     cap('c18', 758, fast_end('A05', 11, 801), [dict(**N, words=words('A05', 9, 11, orange=(10, 11)))]),
     cap('c19', 801, int(wt('A06', 3) * FPS + 0.5), [dict(**N, words=words('A06', 0, 2))]),
     cap('c20', int(wt('A06', 3) * FPS + 0.5), 856, [dict(**N, words=words('A06', 3, 4))]),
     cap('c21', 856, 927, [dict(**SM, words=words('A06', 5, 8)),
                           dict(size=118, weight=800, color='orange', gap=6, words=words('A06', 9, 9, upper=True)),
                           dict(size=118, weight=800, color='orange', words=words('A06', 10, 10, upper=True))]),
     cap('c22', 927, 963, [dict(**N, words=words('A07', 0, 2))]),
     cap('c23', 963, 1006, [dict(**SM, words=words('A07', 3, 3)),
                            dict(size=128, weight=800, color='orange', gap=4, words=words('A07', 4, 4, upper=True)),
                            dict(size=128, weight=800, color='orange', words=words('A07', 5, 5, upper=True))]),
     cap('c24', 1006, 1047, [dict(**N, words=words('A08', 0, 4, orange=(4,)))]),
    ]
    t0 = f2t(1047)
    head = [[dict(text='BRING', t=t0 + 0.08), dict(text='YOUR', t=t0 + 0.16), dict(text='TEAM', t=t0 + 0.24)],
            [dict(text='TO', t=t0 + 0.38), dict(text='SPAIN', t=t0 + 0.46, c='orange')]]
    C.append(dict(kind='end', start=t0, end=38.0, head=head, cta_t=round(t0 + 0.85, 3), word_t=round(t0 + 1.0, 3), lockup_t=round(t0 + 1.45, 3),
                  glint_t=37.143, fade_t=37.55, y=300))
    return dict(fps=FPS, duration=tl2.DUR_F / FPS, fade_t=37.55, cues=C)

if __name__ == '__main__':
    for intro in 'ABCD':
        json.dump(build(intro), open(f'/tmp/ose2/rm/public/v2/cues_{intro}.json', 'w'), indent=1)
    d = build('A')
    for c in d['cues']:
        if c['kind'] == 'cap':
            ws = [w for l in c['lines'] for w in l['words']]
            assert c['start'] <= ws[0]['t'] + 0.04, (c['id'], c['start'], ws[0]['t'])
            assert ws[-1]['t'] < c['end'], c['id']
            print(c['id'], c['start'], c['end'], ' '.join(w['text'] for w in ws))
