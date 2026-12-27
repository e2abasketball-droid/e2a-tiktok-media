"""V003 cue sheet = V002 (intro D) minus every caption whose words are now painted into the footage (v3fx), plus lockup-only program."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cues2 as C2
from cues2 import cap, words, fast_end, wt, N, FPS

def build():
    d = C2.build('D'); out = []
    for c in d['cues']:
        k, cid = c['kind'], c.get('id')
        if k == 'presents' or cid in ('c03', 'c13', 'c23'):        # E2A PRESENTS / THOUSANDS OF KILOMETERS / TRAINING CAMPS / BETTER TEAM: on the walls
            continue
        if k == 'program':                                       # SPAIN TEAM TOURS + official E2A x OSE lock-up are painted on the wall (v3fx)
            continue
        if cid == 'c15':                                       # INTERNATIONAL COMPETITION painted on the floor
            c = cap('c15', 639, fast_end('A04', 8, 690, 0.3), [dict(**N, words=words('A04', 7, 8))])
        elif cid == 'c21':                                       # BETTER PLAYERS painted on the wall behind the shooter
            c = cap('c21', 856, 927, [dict(**N, words=words('A06', 5, 8))])
        elif cid == 'c22':                                       # "a" joins this line (BETTER | TEAM is on the wall)
            c = cap('c22', 927, int((wt('A07', 3) + 0.27) * FPS + 0.5), [dict(**N, words=words('A07', 0, 3))])
        out.append(c)
    d['cues'] = out
    return d

if __name__ == '__main__':
    d = build()
    json.dump(d, open('/tmp/ose2/rm/public/v2/cues_V3.json', 'w'), indent=1)
    for c in d['cues']:
        if c['kind'] == 'cap':
            ws = [w for l in c['lines'] for w in l['words']]
            assert c['start'] <= ws[0]['t'] + 0.04 and ws[-1]['t'] < c['end'], c['id']
            print(c['id'], c['start'], c['end'], ' '.join(w['text'] for w in ws))
        else:
            print(c['kind'], c['start'], c['end'])
