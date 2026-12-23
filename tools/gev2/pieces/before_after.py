#!/usr/bin/env python3
"""BEFORE / NOW, 31.5 s: the engine of today's videos and Graphics Engine V2 on the same path, eight chapters.

  python3 tools/gev2/pieces/before_after.py edit.json [--no-music]     writes the edit (Gev2Edit) and says which old pictures are missing
  python3 tools/gev2/compare.py plates                                 old engine pictures into /tmp/gev2/seq (goes on where it stopped)
  cd template && scripts/gev2-bundle.sh <bundle>                       after the pictures: the bundle takes them with it
  python3 tools/gev2/edit_frames.py edit.json sheet.jpg --every 12 --serve <bundle>
  cd template && node scripts/gev2-export.mjs edit.json before_after.mp4 --preset reel --serve <bundle>

| # | chapter     | play, moment (from its marks)                 | camera, the same keys before and after            | what the eye compares                                     |
|---|-------------|-----------------------------------------------|---------------------------------------------------|-----------------------------------------------------------|
| 1 | Players     | hammer: catch in the corner, shot             | whole body from the baseline, slow push           | body, face, hands, cloth                                  |
| 2 | Movement    | iso: crossover, first defender beaten, shot   | medium, beside the pair                           | weight, feet, ball in the hand                            |
| 3 | The screen  | Spain: two screens, lob, finish               | elevated, basket up                               | contact of the bodies, who is free                        |
| 4 | Court       | nobody on the floor                           | from the floor up to the whole paint              | wood, lines, paint, varnish, basket, hall                 |
| 5 | Materials   | hammer: ball in the hands, almost still       | close, slow walk round the ball                   | leather, skin, cloth, number                              |
| 6 | Light       | rotation: corner to wing, three               | low behind the shooter, rim and stands in sight   | one strong key against even light (look `cinematic3d`)    |
| 7 | Camera      | zone: pass inside, finish                     | before: old automatic framing, now: smart camera  | size of the two who matter. The only chapter where the camera changes: that is its subject |
| 8 | Explanation | Spain: the read, time stands still, then the lob | high, behind the ball handler, slow turn      | dashed lines and pins against two passes in the air, the right one locks in |

One chapter = 118 frames = two bars of cine-07 (122 bpm): old for three beats, 12 frames of `goldSweep`, new for five beats, hard cut. Time and camera run on through
the change: the old pictures are frames 0-49 of the path, the new shot starts at frame 38 of the same path. The teams keep the colours of the old pictures (not in `materials`: one player alone). Words: BEFORE / NOW with the name of the chapter, nothing else,
top left, where no picture has a player.
Copy it for another play: change CHAPTERS here and PLATES in tools/gev2/compare.py (play, time from its marks, camera), then run the lines above."""
import argparse, json, pathlib, sys

R = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R / 'tools/gev2'))
import compare as K  # noqa: E402

BAR2, OLD_N, SWEEP = 118, 50, 12          # frames of a chapter, of its old part (transition included), of the transition
START = OLD_N - SWEEP                     # frame of the path where the new shot begins
s = lambda f: round(f / 30, 4)            # noqa: E731
#           plate, word, look, who matters: [(players, from this mark on), ...] (tells the checks what the picture is about)
CHAPTERS = [('players', 'Players', 'signatureV2', [(['O2'], 'start')]),
            ('iso-close', 'Movement', 'signatureV2', [(['O2', 'X2'], 'start'), (['O2'], 'ADVANTAGE')]),
            ('spain-wide', 'The screen', 'signatureV2', [(['O1', 'O5', 'X1'], 'start'), (['O1', 'O2', 'O5', 'X5'], 'contact.back'), (['O5', 'X5'], 'lob.catch')]),
            ('court', 'Court', 'signatureV2', []),
            ('materials', 'Materials', 'signatureV2', []),
            ('light', 'Light', 'cinematic3d', [(['O3'], 'start')]),
            ('camera', 'Camera', 'signatureV2', [(['O1', 'O4'], 'start'), (['O4'], 'dump.release')]),
            ('read', 'Explanation', 'signatureV2', [(['O1', 'O4', 'O5'], 'start'), (['O5'], 'LOB')])]

BOARDS = ('spain-wide', 'court', 'materials')      # chapters where the new picture has letters or skin behind the word: a shade under it
OLD_KITS = {'O': 'whiteGold', 'X': 'navy'}         # the colours of the old pictures: the white player before the sweep is the white player after it (cinematic3d has white and blue of its own)
CORNER = ('court', 'camera')                       # chapters whose old picture has the basket in the corner of the logo: the logo comes with the new picture


def essential(pid, who):
    """[(players, mark), ...] -> the list of the camera checks, by play second"""
    if not who:
        return []
    M, end = K.play(pid)['marks'], 99
    t = [M[m] for _, m in who] + [end]
    return [{'ids': ids, 't0': a, 't1': b} for (ids, _), a, b in zip(who, t, t[1:])]


def along(keys, t):
    """value of a path that is straight between its keys (the time map of the old engine)"""
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            return a[1] + (b[1] - a[1]) * (t - a[0]) / (b[0] - a[0])
    return keys[-1][1]


def new_shot(name, style, cam):
    """second half of the path: same time map, same camera keys, clock set back by the first 38 frames"""
    p, t0, sec = K.path(name), s(START), s(BAR2 - START)
    # straight until the sweep is over (both engines show the same instant), then free
    time = [[0, along(p['time'], t0)], [s(SWEEP + 4), along(p['time'], t0 + s(SWEEP + 4))]] + [[K.r3(a - t0), b] for a, b in p['time'] if a > t0 + s(SWEEP + 4) + 0.05]
    shot = K.new_spec(dict(p, seconds=sec, time=[[K.r3(a), K.r3(b)] for a, b in time], camera=p.get('camera_new') or [dict(k, at=K.r3(k['at'] - t0)) for k in p['camera']]), style)
    for k in ('floor', 'fx', 'labels', 'calm'):
        if p.get(k):
            shot[k] = p[k]
    if (K.PLAYS / f"{p['play']}.intel.json").exists():
        shot['intel'] = K.intel(p['play'])
    if name == 'materials':         # so close a lens has no sharp stands; one player alone, and navy cloth carries the word and the logo (white turns to flat cream here)
        shot['overrides'] = {**shot.get('overrides', {}), 'dof': {'aperture': 0.12, 'range': 0.4}}
    elif style == 'signatureV2':
        shot['overrides'] = {**shot.get('overrides', {}), 'kits': OLD_KITS}
    if p.get('empty'):
        shot['players'] = {k: {'hide': True} for k in shot['play']['tracks']}      # nobody on the court
    shot['cam'] = cam
    return shot


def build(music=True):
    shots, cuts, layers, missing, at = [], [], [], [], 0
    for i, (name, title, style, who) in enumerate(CHAPTERS):
        d, p = K.SEQ / f'old-{name}', K.path(name)
        missing += [f'{name}/{f:04d}' for f in range(OLD_N) if not (d / f'{f:04d}.jpg').exists()]
        cam = {'why': p['what'], 'essential': essential(p['play'], who), 'allow': ['line', 'angle', 'flight', 'contact'], **({'role': 'detail'} if name in ('court', 'materials') else {})}      # every chapter is another play: nothing to match at its cut
        # an old shot is a moving picture; anim and camera only tell the checks what is in it
        shots.append(dict(K.new_spec(dict(p, seconds=s(OLD_N))), still=f'gev2/seq/old-{name}/####.jpg', stillN=OLD_N, cam=cam))
        shots.append(new_shot(name, style, cam))
        cuts.append({'after': 2 * i, 'type': 'goldSweep', 'frames': SWEEP})
        mid = at + START + SWEEP // 2
        word = lambda t, a, b, **k: {'type': 'word', 't0': s(a), 't1': s(b), 'args': {'text': t, 'sub': title, 'size': 92, 'align': 'left', 'y': 0.135, **k}}      # noqa: E731
        if name in BOARDS:
            layers.append({'type': 'shade', 't0': s(mid), 't1': s(at + BAR2), 'args': {'k': 0.85}})
        layers += [word('Before', at, mid), word('Now', mid + 3, at + BAR2 - 1, gold=True)]
        at += BAR2
    # logo: from the first new picture on; not over the basket of an old picture (CORNER) and not in the last chapter, where its place belongs to the label of the corner player
    names = [n for n, *_ in CHAPTERS]
    c, off = names.index('camera'), [names.index(n) for n in CORNER]
    layers += [{'type': 'mark', 't0': s(a), 't1': s(b), 'args': {'y': 0.148}} for a, b in zip([START, *[i * BAR2 + START + SWEEP // 2 for i in off]], [*[i * BAR2 for i in off], (len(names) - 1) * BAR2])]
    E = {'format': 'reel', 'fps': 30, 'tier': 'PRODUCTION', 'shots': shots, 'cuts': cuts, 'layers': layers}
    if music:       # 122 bpm, a chapter = 8 beats. Beats 9 to 24 are played twice, so the climax of the track (beat 36, 17.73 s) falls on the change of the chapter `camera`
        beat = lambda n: 0.03 + n * 60 / 122      # noqa: E731
        a, z, src = 17.73 - s((c - 2) * BAR2 + START + SWEEP // 2), beat(25), 'music/cinematic/cine-07.mp3'
        E['audio'] = [{'src': src, 'from': K.r3(a), 'at': 0.0, 'dur': K.r3(z - a + 0.004), 'fadeIn': 0.05, 'fadeOut': 0.01},
                      {'src': src, 'from': K.r3(beat(9) - 0.008), 'at': K.r3(z - a - 0.008), 'fadeIn': 0.006, 'fadeOut': 1.2}]
    return E, missing, at


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('out'), a.add_argument('--no-music', action='store_true')
    a = a.parse_args()
    E, missing, n = build(not a.no_music)
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(a.out).write_text(json.dumps(E))
    other = [c for c, *_ in CHAPTERS if K.stale(c)]
    if other:
        print(f"old pictures of another version of the play: {', '.join(other)}: python3 tools/gev2/compare.py plates {' '.join(other)}")
    print(f"{a.out}: {len(E['shots'])} shots, {n} frames, {n / 30:.1f} s; old pictures missing: {len(missing)}" + (f" ({missing[0]} ... {missing[-1]}): python3 tools/gev2/compare.py plates" if missing else ''))


if __name__ == '__main__':
    main()
