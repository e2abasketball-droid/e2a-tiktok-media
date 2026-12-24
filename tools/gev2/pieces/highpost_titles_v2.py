"""2-3 Zone High Post remaster V002: the titles of V001 rebuilt as compact broadcast titles (owner brief 24 Dec 20:30Z "OPTIMIZED TYPOGRAPHY & VISUAL
CLARITY"). Same words, same moments, same voice; picture, cameras and sound untouched. Every title says what it wants (size, smallest size, compact
fallback) and tools/gev2/pieces/placement.py chooses where it can stand in each shot.

    python3 tools/gev2/pieces/highpost_titles_v2.py edit.json titles.json      # V001 edit (layers of V001) -> edit with V002 layers marked `auto`
    python3 tools/gev2/pieces/placement.py titles.json placed.json --report placement.json
"""
import json
import sys

CUT = {'hook': 0, 'zone': 75, 'post': 177, 'read': 288, 'stay': 369, 'shoot': 396, 'back2': 447, 'steps': 457, 'dump': 485, 'back3': 536, 'coll': 546,
       'kick': 586, 'recap': 658, 'end': 744, 'last': 882}


def s(name):
    return round(CUT[name] / 30, 3)


def main(src, out):
    e = json.load(open(src))
    old = e['layers']
    keep = [l for l in old if l['type'] in ('callout', 'subtitles', 'mark')]
    tracker = next(l for l in old if l['type'] == 'tracker')
    stat = [l for l in old if l['type'] == 'statement']
    hook, zone, st1, st2, st3, recap, end = stat
    H = lambda lines, t0, t1, at, auto, plate=True: {'type': 'headline', 't0': t0, 't1': t1, 'args': {'lines': lines, 'at': at, 'plate': plate, 'auto': auto}}
    L = []
    # 0:00-2.44 hook: SAME words, colours, font and rise; 25-35 % smaller (190 -> 128 px), in the free stands, no plate, no dark air
    L.append(H(hook['args']['lines'], hook['t0'], hook['t1'], hook['args']['at'], {'size': 128, 'min': 124, 'prefer': 'top', 'align': ['left', 'center'], 'pad': 6}, plate=False))
    # 2.61-5.82 the zone: two compact labels, the second comes with the voice ("Three down low")
    z0, z1 = zone['t0'], zone['t1']
    L.append(H(['*2* — up top', '*3* — down low'], z0, z1, [0.0, 0.81], {'size': 66, 'min': 46, 'prefer': 'top', 'align': ['left', 'right', 'center']}))
    # the progress of the three reads: compact, it no longer takes the whole width; off during the recap (the recap chips say the same)
    tr = dict(tracker, t1=s('recap'))
    tr['args'] = dict(tracker['args'], scale=0.6, w=0.62, y=0.122)
    # 12.35-13.2 read 01 (overhead): compact title; 13.2-14.9 the shot: only the small answer label, clear of the shooter, the ball and the basket
    L.append(H(['01 · *stays low*'], st1['t0'], s('shoot'), [0.05], {'size': 70, 'min': 48, 'align': ['right', 'left', 'center'], 'min_dur': 0.5}))
    L.append(H(['01 · *shoot*'], s('shoot'), s('back2'), [0.05], {'size': 54, 'min': 40, 'align': ['left', 'right', 'center'], 'min_dur': 0.6, 'prefer': 'top'}))
    # 15.28-16.17 read 02: compact title; then "DUMP IT DOWN" in ONE line with the pass, taken off before the finish if the basket needs the room
    L.append(H(['02 · *steps up*'], st2['t0'], s('dump'), [0.05], {'size': 70, 'min': 48, 'align': ['right', 'left', 'center'], 'min_dur': 0.5}))
    L.append(H(['*Dump it down.*'], s('dump'), round(st2['t1'], 3), [0.03], {'size': 62, 'min': 44, 'align': ['left', 'right', 'center'], 'min_dur': 0.6, 'prefer': 'top'}))
    # 18.25-19.53 read 03: compact title; then "KICK IT OUT" clear of the shooter, the basket and the flight of the ball
    L.append(H(['03 · *collapses*'], st3['t0'], s('kick'), [0.05], {'size': 70, 'min': 48, 'align': ['right', 'left', 'center'], 'min_dur': 0.5}))
    L.append(H(['*Kick it out.*'], s('kick'), round(st3['t1'], 3), [0.15], {'size': 62, 'min': 44, 'align': ['left', 'right', 'center'], 'min_dur': 0.6, 'prefer': 'top'}))
    # 22.0-24.74 recap: one compact header line, then three small labels that come with their lines on the floor
    L.append(H(['*One* catch. *Three* reads.'], recap['t0'], recap['t1'], [0.0], {'size': 74, 'min': 52, 'prefer': 'top', 'align': ['center', 'left']}, plate=False))
    ra = [22.3, 22.95, 23.5]
    L.append({'type': 'chips', 't0': recap['t0'] + 0.25, 't1': recap['t1'], 'args': {'items': [{'n': '01', 'word': 'Shoot', 'at': ra[0] - recap['t0'] - 0.25}, {'n': '02', 'word': 'Dump', 'at': ra[1] - recap['t0'] - 0.25},
              {'n': '03', 'word': 'Kick', 'at': ra[2] - recap['t0'] - 0.25}], 'auto': {'size': 42, 'min': 34, 'prefer': 290, 'align': ['center', 'left']}}})
    # 26.19-29.4 the close: same words, smaller, clear of the man with the ball, the defenders and the basket; logo and FOLLOW line stay
    L.append(H(end['args']['lines'], end['t0'], end['t1'], end['args']['at'], {'size': 140, 'min': 88, 'prefer': 'top', 'align': ['center', 'right', 'left'], 'protect': ['O5', 'X1', 'X2', 'X3', 'X4', 'X5'], 'min_dur': 2.4}, plate=False))
    e['layers'] = [tr] + L + keep
    json.dump(e, open(out, 'w'))


if __name__ == '__main__':
    main(*sys.argv[1:3])
