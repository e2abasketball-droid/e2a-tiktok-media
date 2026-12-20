#!/usr/bin/env python3
"""E2A MINDSET EP08 - MAKE YOUR TEAMMATES BETTER - E2ACinematic props (9:16, 30 fps, 63.0 s).
Acts: hook (the big creates the corner three) -> the ball-stopper (catch, three heads, forced shot, four teammates watching)
-> rewind: same catch -> read 1 (head turned, cut, bounce pass, layup) -> read 2 (help steps over, open corner, three)
-> "two better shots" from above -> the real example: Nikola Jokic (CC photos, stats verified on NBA.com / CBS / ESPN)
-> Jokic + Murray, Game 3 of the 2023 Finals -> Aaron Gordon quote (ESPN, 25 Feb 2023) + 3D recreation from the big's view
-> close (editorial title) + logo. White minimal subtitles, titles only for key moments.
  python3 tactical/episodes/mindset08/_gen-m8-cinematic.py --out /tmp/m8/props.json --meta /tmp/m8/plates-meta.json --plates mindset08/plates.mp4
"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m8_edit as XE  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
CLOSE = 'Your greatness is measured by what you bring out in others.'
GROUPS = ["The best player on the court", "isn't always the one", 'who scores the most.', 'Watch this.', 'Our best player', 'catches at the high post.',
          'Three defenders turn their heads.', 'And he forces the shot anyway.', 'Four teammates,', 'just watching.', 'Same catch.', 'Different mindset.',
          'First read:', "his teammate's defender", 'turns to watch the ball.', 'Cut.', 'Bounce pass.', 'Layup.', 'Second read:', 'the help steps over',
          'to stop the cutter.', 'Now the corner is open.', 'One pass.', 'Wide-open three.', "He didn't take the shot.", 'He created two better ones.',
          "That's Nikola Jokić.", 'In the 2023 playoffs,', 'he became the first player ever', 'to lead the entire postseason', 'in points,', 'rebounds and assists.',
          'In Game 3 of the Finals,', 'he and Jamal Murray became', 'the first teammates in NBA history', 'with thirty-point triple-doubles', 'in the same game.',
          'Aaron Gordon put it like this:', "when you're thinking", 'about making a read,', 'he already made that read for you.', "He's just waiting", 'for you to see it.',
          CLOSE]
WIPES = (14.0, 32.5)
CREDIT = {
    'jokic_portrait_2022.jpg': 'Photo: Erik Drost · CC BY 2.0 · Wikimedia Commons',
    'jokic_jumpshot_2021.jpg': 'Photo: Jose Garcia · CC BY-SA 2.0 · Wikimedia Commons',
    'jokic_murray_parade_2023.jpg': 'Photo: Pbritti · CC BY-SA 4.0 · Wikimedia Commons',
    'gordon_dunk_2017.jpg': 'Photo: Jose Garcia · CC BY 2.0 · Wikimedia Commons (Orlando, 2017)',
    'nuggets_parade_2023.jpg': 'Photo: Pbritti · CC BY-SA 4.0 · Wikimedia Commons',
}
SIZE = {'jokic_portrait_2022.jpg': (1920, 2880), 'jokic_jumpshot_2021.jpg': (1920, 1920), 'jokic_murray_parade_2023.jpg': (1552, 1179),
        'gordon_dunk_2017.jpg': (1920, 1920), 'nuggets_parade_2023.jpg': (1610, 1213)}


def subs():
    out, i, W = [], 0, XE.WORDS
    for g in GROUPS:
        n = len(g.split())
        ws = W[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        if g == CLOSE:
            continue                      # the close line is the editorial title
        out.append({'from': r3(ws[0]['start'] - 0.05), 'to': r3(ws[-1]['end'] + 0.25), 'text': g})
    assert i == len(W), (i, len(W))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return out


def photo(fr, to, src, cx, cy, z0, z1, style='cover', mono=0.0, enter=None, tag=None, shade=None):
    w, h = SIZE[src]
    s = {'type': 'photo', 'from': r3(fr), 'to': r3(to), 'src': 'mindset08/' + src, 'srcW': w, 'srcH': h, 'style': style,
         'cx': cx, 'cy': cy, 'zoom': [[r3(fr), z0], [r3(to), z1]], 'credit': CREDIT[src], 'mono': mono, 'grain': 0.05}
    if enter:
        s['enter'] = enter
    if tag:
        s['tag'] = tag
    s['shade'] = shade or {'top': 0.72}
    return s


def build(meta, plates):
    DUR, wt = XE.DUR, XE.wt
    segs = [{'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': plates, 'srcFrom': m['plate'], 'tone': {'b': 1.0, 's': 1.0}, 'grade': 0.02}
            for m in meta['map']]
    for s in segs:
        if s['from'] in WIPES:
            s['enter'] = {'mode': 'left', 'dur': 0.24, 'line': GOLD}
    # the real example (photos, gentle camera moves, credit on screen)
    gp = wt('aaron')
    segs += [photo(32.5, 36.05, 'jokic_portrait_2022.jpg', [[32.5, 1000], [36.05, 1050]], [[32.5, 1300], [36.05, 900]], 1.0, 1.3,
                   enter={'mode': 'left', 'dur': 0.24, 'line': GOLD}),
             photo(36.05, 42.2, 'jokic_jumpshot_2021.jpg', [[36.05, 760], [42.2, 700]], [[36.05, 960], [42.2, 880]], 1.05, 1.22),
             photo(42.2, r3(gp - 0.05), 'jokic_murray_parade_2023.jpg', [[42.2, 600], [gp, 700]], [[42.2, 600], [gp, 540]], 1.0, 1.3, shade={'top': 0.72, 'all': 0.3}),
             photo(r3(gp - 0.05), 53.5, 'gordon_dunk_2017.jpg', [[gp, 900], [53.5, 950]], [[gp, 760], [53.5, 640]], 1.05, 1.25),
             photo(57.95, DUR, 'nuggets_parade_2023.jpg', [[57.95, 1250], [DUR, 1300]], [[57.95, 520], [DUR, 450]], 1.0, 1.25, mono=0.45, shade={'all': 0.42, 'top': 0.5},
                   enter={'mode': 'right', 'dur': 0.24, 'line': GOLD})]
    under = []
    segs.sort(key=lambda s: s['from'])
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0 and segs[i - 1]['type'] == 'plate':
            pv = segs[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            under.append(dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True}))
            under[-1].pop('enter', None)
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))
    titles, chips, stamps = [], [], []
    titles.append({'from': 0.15, 'to': 3.95, 'kicker': 'E2A MINDSET · EP08', 'lines': ['MAKE YOUR', 'TEAMMATES BETTER'], 'accent': [1], 'y': 150, 'size': 104})
    titles.append({'from': 9.65, 'to': 11.6, 'lines': ['BALL-STOPPER.'], 'accent': [0], 'y': 150, 'size': 92})
    titles.append({'from': 14.05, 'to': 16.35, 'kicker': 'REWIND', 'lines': ['SAME CATCH.', 'DIFFERENT MINDSET.'], 'accent': [1], 'y': 150, 'size': 88})
    titles.append({'from': 16.45, 'to': 22.15, 'kicker': 'READ 1', 'lines': ['THE CUT'], 'accent': [0], 'y': 150, 'size': 92})
    titles.append({'from': 22.25, 'to': 29.0, 'kicker': 'READ 2', 'lines': ['THE HELP'], 'accent': [0], 'y': 150, 'size': 92})
    titles.append({'from': r3(wt('created') - 0.1), 'to': 32.45, 'lines': ['0 SHOTS TAKEN.', '2 BETTER SHOTS.'], 'accent': [1], 'y': 150, 'size': 92})
    titles.append({'from': 32.75, 'to': 36.0, 'kicker': 'THE REAL EXAMPLE', 'lines': ['NIKOLA', 'JOKIĆ'], 'accent': [1], 'y': 150, 'size': 118})
    titles.append({'from': 36.1, 'to': 42.15, 'kicker': '2023 NBA PLAYOFFS', 'lines': ['FIRST PLAYER', 'EVER'], 'accent': [1], 'y': 150, 'size': 84})
    for k, (txt, w) in enumerate((('#1 IN POINTS', 'points'), ('#1 IN REBOUNDS', 'rebounds'), ('#1 IN ASSISTS', 'assists'))):
        chips.append({'from': r3(wt(w) - 0.05), 'to': 42.15, 'index': str(k + 1), 'text': txt, 'y': 1090 + 92 * k, 'size': 36, 'plate': True})
    titles.append({'from': 42.25, 'to': r3(wt('aaron') - 0.1), 'kicker': 'GAME 3 · 2023 NBA FINALS', 'lines': ['TWO 30-POINT', 'TRIPLE-DOUBLES'], 'accent': [1], 'y': 150, 'size': 88})
    chips.append({'from': r3(wt('jamal') - 0.05), 'to': r3(wt('aaron') - 0.1), 'index': 'J', 'text': 'JOKIĆ 32 PTS · 21 REB · 10 AST', 'y': 1090, 'size': 34, 'plate': True})
    chips.append({'from': r3(wt('murray') + 0.2), 'to': r3(wt('aaron') - 0.1), 'index': 'M', 'text': 'MURRAY 34 PTS · 10 REB · 10 AST', 'y': 1182, 'size': 34, 'plate': True})
    titles.append({'from': r3(wt('aaron') - 0.05), 'to': 53.45, 'kicker': 'TEAMMATE · ESPN, FEB 2023', 'lines': ['AARON', 'GORDON'], 'accent': [1], 'y': 150, 'size': 104})
    titles.append({'from': 53.55, 'to': 57.9, 'kicker': 'E2A 3D RECREATION', 'lines': ['THE READ', 'BEFORE THE READ'], 'accent': [1], 'y': 150, 'size': 84})
    titles.append({'from': r3(wt('your') - 0.05), 'to': DUR, 'kicker': 'E2A MINDSET', 'lines': ['YOUR GREATNESS', 'IS MEASURED BY', 'WHAT YOU BRING', 'OUT IN OTHERS.'], 'accent': [3], 'y': 560, 'size': 96})
    stamps.append({'from': r3(wt('others', end=True) + 0.1), 'to': DUR, 'src': BRAND, 'x': 470, 'y': 1395, 'w': 140})
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': subs(), 'titles': titles, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': stamps, 'theme': THEME, 'previewTag': None, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/m8/plates-meta.json')
    ap.add_argument('--plates', default='mindset08/plates.mp4')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
