"""V005 cues = V004 base minus what the VFX now carries in the picture (YOUR TEAM behind Alfred, SPAIN TEAM TOURS behind Marcos,
FACE NEW OPPONENTS on the parquet, BASKETBALL CULTURE on the wall), plus YOUR PROGRAM above the whiteboard and the swish flare."""
import json, sys
sys.path.insert(0, '/tmp/ose4/scripts'); import cues4 as C4
C = C4.base_cues(); out = []
for c in C:
    if c.get('id') in ('yourteam', 'program', 'a02d', 'a05c'): continue
    if c['kind'] == 'scrim' and (abs(c['start'] - 2.567) < 0.01 or abs(c['start'] - 14.933) < 0.01): continue
    if c['kind'] == 'presents': c.update(start=1.04, word_t=1.32, exit_t=1.76, end=1.9)
    if c.get('id') == 'a02f':                                        # "a new" only; BASKETBALL CULTURE is painted on the wall
        c['lines'][0]['words'] = c['lines'][0]['words'][:2]; c['end'] = 12.0
    out.append(c)
out.append(dict(kind='scrim', start=22.333, end=23.767, fin=0.15, fout=0.1,
                css='linear-gradient(180deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0.2) 22%, rgba(0,0,0,0) 32%)'))
out.append(dict(kind='title', id='yourprogram', start=22.333, end=23.767, x=540, y=300, align='center', exit=0.1, lines=[
    dict(size=70, weight=700, track=0.08, words=[dict(text='YOUR', t=C4.T('A05', 6))]),
    dict(size=124, words=[dict(text='PROGRAM', t=C4.T('A05', 7), c='orange')], gap=2)]))
out.append(dict(kind='flare', t=32.58, x=345, y=1335, r=170, dur=0.6))
json.dump(dict(cues=out), open('/tmp/ose2/rm/public/v4/cues_V5.json', 'w'), indent=0)
print(len(out), 'cues')
