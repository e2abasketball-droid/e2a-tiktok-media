#!/usr/bin/env python3
"""E2A MINDSET EP10 - RESPECT YOUR COACH: E2ACinematic props (9:16, 30 fps, 59.2 s).
Acts: hook (the open three, low) -> the mistake (camera B) -> the coach's correction (overhead freeze + telestration) ->
the excuse (player height) -> next possession, same mistake (overhead) -> a different player listens and asks (player height)
-> the answer: before the pass (camera B) -> next possession, the correct rotation (camera A) -> respect != silence (overhead,
game speed) -> Tim Duncan / Gregg Popovich (real photos, CC BY / CC BY-SA, credited on screen) -> close.
E2A MINIMAL WHITE SUBTITLES, titles only for key moments, ONE SCREEN ONE FOCUS.
  python3 tactical/episodes/mindset10/_gen-ep10-cinematic.py --out /tmp/ep10/props.json --meta /tmp/ep10/plates-meta.json --plates mindset10/plates.mp4"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ep10_edit as XE  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
GROUPS = ["If you can't accept", 'being corrected,', "you're limiting", 'your own potential.',
          'Watch the weak-side wing.', 'The low man', 'helps on the drive.', 'The wing has to sink.', "He doesn't.", 'Skip pass.', 'Open three.',
          'The coach stops him.', 'Sink early.', "Don't wait for the catch.", 'He shakes his head.', 'He was my man.',
          'Next possession?', 'Same rotation.', 'Same open three.', 'Same correction.', 'Different player.', 'He listens.',
          'He asks one question.', 'Before the pass,', 'or on the pass?', 'Before.',
          'Next possession,', 'he sinks early.', 'He sprints on the pass.', 'No open three.',
          'Respecting your coach', "doesn't mean staying silent.", 'Ask to understand,', 'not to defend.',
          'Tim Duncan played nineteen seasons', 'for one coach,', 'Gregg Popovich.', 'Five championships.', 'And Pop still coached him hard.',
          'Popovich said Duncan', 'let him coach him critically,', 'and that set the tone', 'for everyone who came after.',
          'Being coachable', 'is a competitive advantage.']
# photos (public/mindset10/*.jpg, resized copies of Wikimedia Commons originals; see 04_registro_fotos_licencias.md)
PH = {'duncan_bench': ('mindset10/duncan_bench_2010.jpg', 1256, 1661, 'Photo: Mike (Flickr) / Wikimedia Commons, CC BY-SA 2.0'),
      'pop_up': ('mindset10/pop_looks_up_2010.jpg', 1920, 1280, 'Photo: Mike (Flickr) / Wikimedia Commons, CC BY-SA 2.0'),
      'pop_side': ('mindset10/pop_sideline_2010.jpg', 1629, 2000, 'Photo: Mike (Flickr) / Wikimedia Commons, CC BY-SA 2.0'),
      'duncan_2011': ('mindset10/duncan_2011.jpg', 1324, 1933, 'Photo: Keith Allison / Wikimedia Commons, CC BY-SA 2.0')}


def subs():
    out, i, W = [], 0, XE.WORDS
    for g in GROUPS:
        n = len(g.split())
        ws = W[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        out.append({'from': r3(XE.edit_t(ws[0]['start']) - 0.05), 'to': r3(XE.edit_t(ws[-1]['end']) + 0.25), 'text': g})
    assert i == len(W), (i, len(W))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return out


def photo(key, fr, to, z0, z1, cx=None, cy=None, tag=None, enter=None):
    src, w, h, credit = PH[key]
    s = {'type': 'photo', 'from': r3(fr), 'to': r3(to), 'src': src, 'srcW': w, 'srcH': h, 'style': 'cover',
         'zoom': [[r3(fr), z0], [r3(to), z1]], 'credit': credit, 'mono': 0.15, 'grain': 0.05}
    if cx is not None:
        s['cx'] = cx
    if cy is not None:
        s['cy'] = cy
    if tag:
        s['tag'] = tag
    if enter:
        s['enter'] = enter
    return s


def build(meta, plates):
    DUR, wt = XE.DUR, XE.wt
    WIPES = {'s5': 'left', 's6': 'right', 's8': 'left', 's10': 'right'}
    segs = []
    for m in meta['map']:
        sg = {'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
        if m['id'] in WIPES:
            sg['enter'] = {'mode': WIPES[m['id']], 'dur': 0.24, 'line': GOLD}
        segs.append(sg)
    # freeze the outgoing frame under every wipe (same as THE X-OUT V2)
    under = []
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0 and segs[i - 1]['to'] >= sg['from'] - 1e-6:
            pv = segs[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            u = dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True})
            u.pop('enter', None)
            under.append(u)
    # the real example: Tim Duncan / Gregg Popovich (41.34 -> 54.74)
    p0 = meta['map'][8]['edit'][1]                 # end of s9
    t_pop, t_hard, t_said = wt('gregg') - 0.1, wt('and', 1) - 0.08, wt('popovich', 2) - 0.08
    t_end = meta['map'][9]['edit'][0]
    under.append(dict(segs[8], **{'from': p0, 'to': r3(p0 + 0.3), 'srcFrom': r3(segs[8]['srcFrom'] + (segs[8]['to'] - segs[8]['from']) - 1 / 30), 'freeze': True}))
    segs += [photo('duncan_bench', p0, t_pop, 1.0, 1.12, cy=[[p0, 700], [t_pop, 620]], tag='TIM DUNCAN · SAN ANTONIO SPURS · 1997–2016',
                   enter={'mode': 'left', 'dur': 0.28, 'line': GOLD}),
             photo('pop_up', t_pop, t_hard, 1.0, 1.1, cx=[[t_pop, 520], [t_hard, 600]], tag='GREGG POPOVICH · HEAD COACH'),
             photo('pop_side', t_hard, t_said, 1.05, 1.18, cy=[[t_hard, 900], [t_said, 820]], tag='GREGG POPOVICH'),
             photo('duncan_2011', t_said, r3(t_end + 0.3), 1.0, 1.14, cy=[[t_said, 800], [t_end, 700]], tag='TIM DUNCAN')]
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))
    titles, chips, stamps = [], [], []
    titles.append({'from': 0.15, 'to': r3(wt('watch') - 0.1), 'kicker': 'E2A MINDSET · EP10', 'lines': ['RESPECT', 'YOUR COACH'], 'accent': [1], 'y': 150, 'size': 112})
    titles.append({'from': r3(wt('coach') - 0.1), 'to': r3(wt('shakes') - 0.1), 'kicker': "COACH'S CORRECTION", 'lines': ['SINK EARLY.'], 'accent': [0], 'y': 150, 'size': 96})
    titles.append({'from': r3(meta['map'][4]['edit'][0] + 0.12), 'to': r3(wt('same', 3) - 0.1), 'lines': ['NEXT POSSESSION.'], 'accent': [0], 'y': 150, 'size': 92})
    titles.append({'from': r3(wt('same', 3) - 0.05), 'to': r3(wt('before') - 0.1), 'kicker': 'SAME CORRECTION', 'lines': ['DIFFERENT', 'PLAYER.'], 'accent': [1], 'y': 150, 'size': 96})
    titles.append({'from': r3(wt('before') - 0.05), 'to': r3(wt('before', 2) - 0.05), 'kicker': 'HIS QUESTION', 'lines': ['BEFORE THE PASS', 'OR ON THE PASS?'], 'accent': [1], 'y': 150, 'size': 84})
    titles.append({'from': r3(wt('before', 2) - 0.02), 'to': r3(wt('next', 2) - 0.05), 'kicker': 'COACH', 'lines': ['BEFORE.'], 'accent': [0], 'y': 150, 'size': 110})
    titles.append({'from': r3(wt('next', 2) - 0.05), 'to': r3(wt('respecting') - 0.1), 'lines': ['NEXT POSSESSION.'], 'accent': [0], 'y': 150, 'size': 92})
    titles.append({'from': r3(wt('ask') - 0.05), 'to': r3(p0), 'lines': ['ASK TO UNDERSTAND,', 'NOT TO DEFEND.'], 'accent': [1], 'y': 150, 'size': 84})
    titles.append({'from': r3(wt('nineteen') - 0.05), 'to': r3(t_pop), 'lines': ['19 SEASONS.', 'ONE COACH.'], 'accent': [1], 'y': 210, 'size': 100})
    titles.append({'from': r3(wt('five') - 0.05), 'to': r3(t_hard), 'kicker': '1999 · 2003 · 2005 · 2007 · 2014', 'lines': ['5 TITLES', 'TOGETHER'], 'accent': [0], 'y': 210, 'size': 104})
    titles.append({'from': r3(wt('critically') - 0.3), 'to': r3(t_end), 'kicker': 'GREGG POPOVICH · 12 JULY 2016', 'lines': ['"COACH HIM', 'CRITICALLY."'], 'accent': [1], 'y': 210, 'size': 100})
    titles.append({'from': r3(wt('being', 2) - 0.05), 'to': DUR, 'lines': ['BEING COACHABLE', 'IS A COMPETITIVE', 'ADVANTAGE.'], 'accent': [2], 'y': 170, 'size': 92})
    stamps.append({'from': r3(wt('advantage', end=True) + 0.1), 'to': DUR, 'src': BRAND, 'x': 470, 'y': 1395, 'w': 140})
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(), 'titles': titles, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': stamps, 'theme': THEME, 'previewTag': None, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/ep10/plates-meta.json')
    ap.add_argument('--plates', default='mindset10/plates.mp4')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
