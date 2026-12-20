#!/usr/bin/env python3
"""E2A MINDSET EP09 - THE DIFFERENCE BETWEEN A LEADER AND A BOSS - E2ACinematic props (9:16, 69.64 s).
Acts: hook (the best player points at a teammate) -> the possession (late rotation, three) -> the BOSS (walks over, points,
blames, teammate drops his head, silence) -> same mistake, different captain: the LEADER (names the problem, shows the spot,
owns his part, claps) -> the team talks: X-Out rotation, shot gone -> REAL EXAMPLE Pau Gasol with Spain (licensed Commons
photos, on-screen credit, sourced facts / quotes) -> close on the leader's group: two editorial titles + logo.
White minimal subtitles (rule 13), titles only for key moments, red only for the defensive error.
Photos are NOT in the repo (third-party, public repo): they live in public/m09/photos/ locally (see 04_registro_fotos).
  python3 tactical/episodes/mindset09/_gen-m09-cinematic.py --out /tmp/m9/props.json --meta /tmp/m9/plates-meta.json
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m09_edit as E  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
GROUPS = ["Being the best player", "doesn't automatically make you a leader.", 'Watch this possession.', 'The drive is stopped.',
          'The ball is skipped to the corner.', 'Nobody rotates.', 'Three points.', 'Now watch the captain.', 'He points.', 'He blames.',
          'In front of everyone.', 'His teammate drops his head.', 'Next possession,', 'nobody talks.', 'Same mistake.', 'Different captain.',
          'He names the problem:', 'sink earlier.', 'He shows the spot.', 'He owns his part:', "that one's on me,", 'I should have called it.',
          'Then he claps.', 'Next one.', 'Now the team talks.', 'They rotate on the pass.', 'The shot is gone.', 'With Spain,',
          'Pau Gasol was the star.', 'EuroBasket MVP', 'in 2009 and 2015.', 'Forty points', 'in the 2015 semifinal against France.',
          'But his teammates', 'talk about something else.', 'José Calderón called him', 'a true leader for all of us.',
          'Coach Sergio Scariolo', 'praised his leadership,', 'with humility.', 'In 2021,', 'the athletes at the Tokyo Olympics',
          'elected him to the', "IOC Athletes' Commission.", 'A boss demands respect.', 'A leader earns it.']
CLOSE = ('A boss demands respect.', 'A leader earns it.')   # shown as editorial titles, not as subtitles (no duplicate text)

# Wikimedia Commons photos (Spain national team) - author + licence on screen; files kept out of git
PH = {
    'beijing': {'src': 'm09/photos/pau_gasol_beijing2008.jpg', 'srcW': 3456, 'srcH': 2304,
                'credit': 'Photo: Richard Giles · CC BY-SA 2.0 · Beijing 2008 Olympics'},
    'euro09': {'src': 'm09/photos/pau_gasol_eurobasket2009.jpg', 'srcW': 718, 'srcH': 1123,
               'credit': 'Photo: Bryn · CC BY 3.0 · EuroBasket 2009, Katowice'},
    'london': {'src': 'm09/photos/gasol_brothers_london2012.jpg', 'srcW': 1920, 'srcH': 1371,
               'credit': 'Photo: Christopher Johnson · CC BY-SA 2.0 · London 2012 Olympics'},
    'camp17': {'src': 'm09/photos/spain_training_eurobasket2017.jpg', 'srcW': 1500, 'srcH': 923,
               'credit': 'Photo: Diario de Madrid · CC BY 4.0 · Spain training camp 2017 (Scariolo, Pau Gasol)'},
}


def load_dims():
    """Real pixel sizes of the local photo copies (overrides the defaults above)."""
    try:
        from PIL import Image
    except ImportError:
        return
    pub = os.path.join(HERE, '..', '..', '..', 'public')
    for p in PH.values():
        f = os.path.join(pub, p['src'])
        if os.path.exists(f):
            p['srcW'], p['srcH'] = Image.open(f).size


def subs():
    out, i, W = [], 0, E.WORDS
    for g in GROUPS:
        n = len(g.split())
        ws = W[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        s0, s1 = ws[0]['start'] + E.OFF, ws[-1]['end'] + E.OFF
        out.append({'from': r3(s0 - 0.05), 'to': r3(s1 + 0.25), 'text': g})
    assert i == len(W), (i, len(W))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return [s for s in out if s['text'] not in CLOSE]


def photo(key, a, b, z0, z1, cx=None, cy=None, cx1=None, cy1=None, mono=0.0, enter=None, tag=None):
    p = PH[key]
    cx = p['srcW'] / 2 if cx is None else cx
    cy = p['srcH'] / 2 if cy is None else cy
    s = {'type': 'photo', 'from': r3(a), 'to': r3(b), 'src': p['src'], 'srcW': p['srcW'], 'srcH': p['srcH'], 'style': 'cover',
         'zoom': [[r3(a), z0], [r3(b), z1]], 'cx': [[r3(a), cx], [r3(b), cx if cx1 is None else cx1]],
         'cy': [[r3(a), cy], [r3(b), cy if cy1 is None else cy1]], 'mono': mono, 'grain': 0.05, 'credit': p['credit']}
    if enter:
        s['enter'] = {'mode': enter, 'dur': 0.24, 'line': GOLD}
    if tag:
        s['tag'] = tag
    return s


def build(meta, plates, crops):
    DUR, wt = E.DUR, E.wt
    segs = [{'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
            for m in meta['map']]
    s5 = next(m['edit'][0] for m in meta['map'] if m['id'] == 's5')
    s9 = next(m['edit'][0] for m in meta['map'] if m['id'] == 's9')
    s7end = next(m['edit'][1] for m in meta['map'] if m['id'] == 's7')
    for s in segs:
        if s['from'] in (s5, s9):
            s['enter'] = {'mode': 'left' if s['from'] == s5 else 'right', 'dur': 0.24, 'line': GOLD}
    # --- the real example: photographs (Ken Burns, each move motivated by the line it sits under)
    tE, tF, tB, tJ, tC, tI = wt('eurobasket') - 0.2, wt('forty') - 0.2, wt('but') - 0.2, wt('josé') - 0.2, wt('coach') - 0.2, wt('in', 4) - 0.2
    c = crops
    segs += [
        photo('beijing', s7end, tE, 1.0, 1.12, *c['beijing'], cy1=c['beijing'][1] - 150, enter='left', tag='REAL EXAMPLE'),
        photo('euro09', tE, tF, 1.0, 1.08, *c['euro09']),
        photo('london', tF, tB, 1.04, 1.16, *c['london']),
        photo('camp17', tB, tC, 1.0, 1.1, *c['camp17'], cx1=c['camp17b'][0]),
        photo('camp17', tC, tI, 1.25, 1.35, *c['scariolo']),
        photo('beijing', tI, s9, 1.3, 1.45, *c['beijing2'], mono=0.85),
    ]
    under = []
    ordered = sorted(segs, key=lambda s: s['from'])
    for i, sg in enumerate(ordered):
        if sg.get('enter') and i > 0 and ordered[i - 1]['type'] == 'plate':
            pv = ordered[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            u = dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True})
            u.pop('enter', None)
            under.append(u)
        elif sg.get('enter') and i > 0:
            pv = ordered[i - 1]
            u = dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30)})
            u.pop('enter', None)
            under.append(u)
    segs = sorted(ordered + under, key=lambda s: (s['from'], 0 if s in under else 1))

    titles, chips, stamps = [], [], []
    titles.append({'from': 0.15, 'to': r3(wt('watch') - 0.1), 'kicker': 'E2A MINDSET · EP09', 'lines': ['LEADER', 'OR BOSS?'], 'accent': [1], 'y': 150, 'size': 112})
    chips.append({'from': r3(wt('nobody', 2) - 0.05), 'to': r3(s5 - 0.05), 'text': 'SILENCE.', 'y': 260, 'size': 40, 'plate': True})
    titles.append({'from': r3(s5 + 0.05), 'to': r3(wt('names') - 0.1), 'lines': ['SAME MISTAKE.', 'DIFFERENT CAPTAIN.'], 'accent': [1], 'y': 150, 'size': 84})
    # real example
    titles.append({'from': r3(wt('pau') - 0.1), 'to': r3(tE - 0.05), 'kicker': 'SPAIN NATIONAL TEAM', 'lines': ['PAU', 'GASOL'], 'accent': [1], 'y': 170, 'size': 120})
    titles.append({'from': r3(wt('mvp') - 0.1), 'to': r3(tF - 0.05), 'kicker': 'EUROBASKET MVP', 'lines': ['2009', '2015'], 'accent': [1], 'y': 170, 'size': 120})
    titles.append({'from': r3(wt('forty') - 0.05), 'to': r3(tB - 0.05), 'kicker': 'EUROBASKET 2015 · SEMIFINAL VS FRANCE', 'lines': ['40 POINTS'], 'accent': [0], 'y': 170, 'size': 118})
    chips.append({'from': r3(wt('semifinal') - 0.05), 'to': r3(tB - 0.05), 'text': '11 REBOUNDS · SPAIN 80-75 OT', 'y': 400, 'size': 32, 'plate': True})
    titles.append({'from': r3(wt('true') - 0.15), 'to': r3(tC - 0.05), 'kicker': 'JOSÉ CALDERÓN · TEAMMATE', 'lines': ['“A TRUE LEADER', 'FOR ALL OF US.”'], 'accent': [1], 'y': 170, 'size': 80})
    chips.append({'from': r3(wt('true') - 0.15), 'to': r3(tC - 0.05), 'text': 'El Debate, Oct 2021 (translated from Spanish)', 'y': 420, 'size': 26, 'plate': True})
    titles.append({'from': r3(wt('praised') - 0.1), 'to': r3(tI - 0.05), 'kicker': 'SERGIO SCARIOLO · HEAD COACH', 'lines': ['“THAT LEADERSHIP…', 'WITH HUMILITY.”'], 'accent': [1], 'y': 170, 'size': 80})
    chips.append({'from': r3(wt('praised') - 0.1), 'to': r3(tI - 0.05), 'text': 'FIBA.basketball, Oct 2021', 'y': 420, 'size': 26, 'plate': True})
    titles.append({'from': r3(wt('elected') - 0.1), 'to': r3(s9 - 0.05), 'kicker': "TOKYO 2020 · IOC ATHLETES' COMMISSION", 'lines': ['ELECTED', 'BY HIS PEERS'], 'accent': [1], 'y': 170, 'size': 104})
    chips.append({'from': r3(wt('elected') - 0.1), 'to': r3(s9 - 0.05), 'text': 'Voted by 6,825 Olympians · Olympics.com', 'y': 440, 'size': 26, 'plate': True})
    # close
    titles.append({'from': r3(wt('a', 3) - 0.05), 'to': r3(wt('a', 4) - 0.08), 'lines': ['A BOSS', 'DEMANDS RESPECT.'], 'accent': [], 'y': 1240, 'size': 92})
    titles.append({'from': r3(wt('a', 4) - 0.05), 'to': DUR, 'lines': ['A LEADER', 'EARNS IT.'], 'accent': [1], 'y': 1240, 'size': 104})
    stamps.append({'from': r3(wt('it', 2, end=True) + 0.05), 'to': DUR, 'src': BRAND, 'x': 470, 'y': 1560, 'w': 140})
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(), 'titles': titles, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': stamps, 'theme': THEME, 'previewTag': None, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


# photo framing (source px centre); tuned on stills of the local copies
CROPS = {'beijing': (2076, 1152), 'euro09': (300, 560), 'london': (1320, 685), 'camp17': (1215, 460), 'camp17b': (1130, 460),
         'scariolo': (790, 430), 'beijing2': (2076, 1000)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/m9/plates-meta.json')
    ap.add_argument('--plates', default='m09/plates.mp4')
    ap.add_argument('--crops', default=None, help='json {key: [cx, cy]} overriding CROPS')
    a = ap.parse_args()
    load_dims()
    crops = dict(CROPS, **(json.load(open(a.crops)) if a.crops else {}))
    p = build(json.load(open(a.meta)), a.plates, crops)
    json.dump(p, open(a.out, 'w'), indent=1, ensure_ascii=False)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
