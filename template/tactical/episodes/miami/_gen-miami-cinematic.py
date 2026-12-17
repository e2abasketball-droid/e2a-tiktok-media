#!/usr/bin/env python3
"""MIAMI ACTION - E2ACinematic props (9:16, 35.2 s) on the plates of _gen-miami-plates.py.
Acts: hook at real speed (no logo before it) -> MIAMI ACTION (alignment, overhead) -> the two actions (overhead) -> advantage 1
(handoff, player height, slow) -> advantage 2 (ball screen, player height, slow) -> READ 1 / READ 2 / READ 3 (overhead, fast
wipes between reads) -> recap A/B/C -> question -> follow + logo.
E2A Minimal White Subtitles (phrase groups synced to the real voice), titles only for key moments.
  python3 tactical/episodes/miami/_gen-miami-cinematic.py --out /tmp/mia/props.json [--trial]
--trial = the TRIAL version: opening card + alternative hook line from the same take (raw 26.90-30.43), different titles."""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import miami_edit as ME  # noqa: E402

BRAND = 'brand/e2a-logo-2026.png'
GOLD, NAVY = '#C9A24D', '#0B1C3D'
THEME = {'accent': GOLD, 'bg0': '#12264D', 'bg1': NAVY, 'bg2': '#060E20', 'stroke': '201,162,77', 'rule': GOLD}
r3 = lambda x: round(x, 3)
GROUPS = ['Make the defense fight', 'through two screens', 'before they can even recover.', 'This is Miami Action.',
          'A dribble handoff,', 'immediately followed', 'by a ball screen.', 'The first action', 'creates the advantage.',
          'The second makes it', 'even bigger.', 'Defense trailing?', 'Attack the rim.', 'The big steps up?', 'Hit the roller.',
          'Help comes from the corner?', 'Find the open shooter.', 'Two actions.', 'Three ways', 'to punish the defense.',
          'How would you guard it?', 'Follow for more', 'European basketball.']
WIPES = (14.65, 18.75, 22.75, 27.3)       # into read 1 / read 2 / read 3 / recap
ALT_GROUPS = ['One handoff.', 'One ball screen.', 'Three ways to score.']
TRIAL_SHIFT = 3.75
TONE = {k: {'b': 1.2, 's': 1.06} for k in ('s2', 's3', 's9')}   # full-court overheads: look2 is dim there (mean luma < 60)


def groups(words, gs, tf):
    out, i = [], 0
    for g in gs:
        n = len(g.split())
        ws = words[i:i + n]; i += n
        assert ' '.join(w['text'] for w in ws) == g, (g, [w['text'] for w in ws])
        out.append({'from': r3(tf(ws[0]['start']) - 0.05), 'to': r3(tf(ws[-1]['end'], ws[-1]['start']) + 0.25), 'text': g})
    assert i == len(words), (i, len(words))
    for a, b in zip(out, out[1:]):
        a['to'] = min(a['to'], b['from'])
    return out


def subs():
    return groups(ME.WORDS, GROUPS, ME.edit_t)


def alt_subs():
    off = 0.12 - ME.HOOK_ALT[0]
    return groups(ME.ALT_WORDS, ALT_GROUPS, lambda t, ref=None: r3(t + off))


def build(meta, plates, trial=False):
    DUR, wt = ME.DUR, ME.wt
    segs = [{'type': 'plate', 'from': m['edit'][0], 'to': m['edit'][1], 'src': plates, 'srcFrom': m['plate'], 'tone': TONE.get(m['id'], {'b': 1.0, 's': 1.0}), 'grade': 0.02}
            for m in meta['map']]
    for s in segs:
        if s['from'] in WIPES:
            s['enter'] = {'mode': 'left' if s['from'] in (14.65, 22.75) else 'right', 'dur': 0.22, 'line': GOLD}
    under = []
    for i, sg in enumerate(segs):
        if sg.get('enter') and i > 0:
            pv = segs[i - 1]
            last = r3(pv['srcFrom'] + (pv['to'] - pv['from']) - 1 / 30)
            under.append(dict(pv, **{'from': sg['from'], 'to': r3(sg['from'] + sg['enter']['dur'] + 1 / 30), 'srcFrom': last, 'freeze': True}))
            under[-1].pop('enter', None)
    segs = sorted(segs + under, key=lambda s: (s['from'], 0 if s.get('freeze') else 1))
    titles, chips, stamps = [], [], []
    titles.append({'from': r3(wt('miami') - 0.2), 'to': 8.6, 'kicker': 'E2A BASKETBALL · OFFENSE', 'lines': ['MIAMI', 'ACTION'], 'accent': [1], 'y': 150, 'size': 118})
    titles.append({'from': r3(wt('attack') - 0.1), 'to': 18.7, 'kicker': 'READ 1 · DEFENSE TRAILING', 'lines': ['ATTACK THE RIM'], 'accent': [0], 'y': 56, 'size': 84})
    titles.append({'from': r3(wt('hit') - 0.1), 'to': 22.7, 'kicker': 'READ 2 · THE BIG STEPS UP', 'lines': ['HIT THE ROLLER'], 'accent': [0], 'y': 56, 'size': 84})
    titles.append({'from': r3(wt('help') - 0.05), 'to': 27.25, 'kicker': 'READ 3 · HELP FROM THE CORNER', 'lines': ['PUNISH THE HELP'], 'accent': [0], 'y': 56, 'size': 84})
    titles.append({'from': r3(wt('two', 2) - 0.1), 'to': r3(wt('how') - 0.1), 'kicker': 'HANDOFF + BALL SCREEN', 'lines': ['TWO ACTIONS.', 'THREE READS.'], 'accent': [1], 'y': 150, 'size': 92})
    titles.append({'from': r3(wt('how') - 0.1), 'to': DUR, 'kicker': 'YOU ARE THE DEFENSE', 'lines': ['HOW WOULD', 'YOU GUARD IT?'], 'accent': [1], 'y': 150, 'size': 96})
    for k, (idx, txt, w) in enumerate((('A', 'ATTACK THE RIM', ('three', 1)), ('B', 'HIT THE ROLLER', ('ways', 1)), ('C', 'PUNISH THE HELP', ('punish', 1)))):
        chips.append({'from': r3(wt(*w) - 0.05), 'to': r3(wt('how') - 0.1), 'index': idx, 'text': txt, 'y': 1120 + 92 * k, 'size': 36, 'plate': True})
    stamps.append({'from': r3(wt('follow') - 0.1), 'to': DUR, 'src': BRAND, 'x': 470, 'y': 1300, 'w': 140})
    S = subs()
    if trial:
        sh = TRIAL_SHIFT
        for L in (segs, titles, chips, stamps, S):
            for x in L:
                x['from'] = r3(x['from'] + sh); x['to'] = r3(x['to'] + sh)
        # opening: the last plate frames of the recap (A/B/C paths) frozen under a navy card, then a wipe into the hook
        rec = [m for m in meta['map'] if m['id'] == 's9'][0]
        segs.insert(0, {'type': 'plate', 'from': 0.0, 'to': sh, 'src': plates, 'srcFrom': r3(rec['plate'] + 3.2), 'tone': {'b': 0.55, 's': 0.8}, 'grade': 0.06, 'freeze': True})
        segs[1]['enter'] = {'mode': 'left', 'dur': 0.24, 'line': GOLD}
        titles.insert(0, {'from': 0.05, 'to': r3(sh - 0.05), 'kicker': 'E2A BASKETBALL · MIAMI ACTION', 'lines': ['ONE HANDOFF.', 'ONE BALL SCREEN.', '3 WAYS TO SCORE.'], 'accent': [2], 'y': 560, 'size': 100})
        S = alt_subs() + S
        DUR = r3(DUR + sh)
        for L in (titles, chips, stamps):
            for x in L:
                x['to'] = min(x['to'], DUR)
    return {'fps': 30, 'duration': DUR, 'segs': segs, 'subsV4': S, 'titles': titles, 'trails': [], 'marks': [], 'chips': chips,
            'bars': [], 'stamps': stamps, 'theme': THEME, 'previewTag': None, 'previewAll': True, 'subY': 1480, 'typo': 'B'}


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--meta', default='/tmp/mia/plates-meta.json')
    ap.add_argument('--plates', default='miami/plates.mp4')
    ap.add_argument('--trial', action='store_true')
    a = ap.parse_args()
    p = build(json.load(open(a.meta)), a.plates, a.trial)
    json.dump(p, open(a.out, 'w'), indent=1)
    print(a.out, p['duration'], len(p['segs']), 'segs', len(p['subsV4']), 'subs', len(p['titles']), 'titles')
