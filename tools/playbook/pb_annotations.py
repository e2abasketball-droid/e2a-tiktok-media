#!/usr/bin/env python3
"""E2A Playbook: graphic annotations -> existing engine ov3 overlays (template/src/t3d/overlays3d.tsx and friends).

A branch annotation is either
  * an ov3 overlay written directly (any type the engine draws: ring, route, passDash, screen, covLink, defSep, ...),
    with times in PLAY seconds ("from"/"to", and "t0"/"t1" where the type uses them);
  * a friendly alias: arrow -> route, pass -> passDash, highlight -> ring, label -> pin, spacing -> defSep,
    lane -> passLane, space -> openSpace, text -> floorText, link -> covLink;
  * a teaching preset from template/learn/lib/teach_overlays.py: {"type": "preset", "name": "drop"|"blitz"|"help"|
    "closeout"|"transition", "roles": {...}} (anchors computed from the compiled play, never hand-placed).
The compiled props use an identity remap (shot time = play time), so times pass through unchanged.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(REPO, 'template', 'learn', 'lib'))

ALIASES = {'arrow': 'route', 'pass': 'passDash', 'highlight': 'ring', 'label': 'pin', 'spacing': 'defSep',
           'lane': 'passLane', 'space': 'openSpace', 'text': 'floorText', 'link': 'covLink'}
# fallback when the engine source is not checked out (types used by the 60 E2A Learn masters)
_FALLBACK = {'marker', 'ring', 'passDash', 'route', 'screen', 'covLink', 'groupBand', 'openSpace', 'zoneLinks', 'tether',
             'pin', 'lockRing', 'passLane', 'floorText', 'protect', 'trapZone', 'rebArc', 'prevMarks', 'glow', 'screenTag',
             'defSep', 'pressLine', 'deny', 'wall', 'laneDeny', 'respMap', 'floorLine', 'coverage', 'separation', 'blocked',
             'zoneGrid', 'closeout', 'openLane', 'shotWindow', 'vision', 'lane'}
PRESET_NAMES = ('drop', 'blitz', 'help', 'closeout', 'transition')


def ov3_types():
    """every `case '<type>':` of the engine overlay switch (so new engine overlays are accepted automatically)."""
    src = os.path.join(REPO, 'template', 'src', 't3d', 'overlays3d.tsx')
    try:
        found = set(re.findall(r"case '([A-Za-z0-9]+)':", open(src, encoding='utf-8').read()))
        return found | _FALLBACK
    except OSError:
        return set(_FALLBACK)


def to_ov3(annotations, play):
    out = []
    for a in annotations:
        a = dict(a)
        ty = a.get('type')
        if ty == 'preset':
            import teach_overlays as T  # noqa: E402
            shot = {'remap': [[0.0, 0.0], [play['duration'], play['duration']]]}
            out += T.preset(a['name'], play, shot, **a.get('roles', {}))
            continue
        a['type'] = ALIASES.get(ty, ty)
        out.append(a)
    return out


def check(annotations, play):
    """errors for annotations against a compiled play (types, players, windows)."""
    types = ov3_types()
    err = []
    ids = set(play['tracks'])
    for i, a in enumerate(annotations):
        ty = a.get('type')
        tag = f'annotation {i} ({ty})'
        if ty == 'preset':
            if a.get('name') not in PRESET_NAMES:
                err.append(f"{tag}: unknown preset {a.get('name')}")
                continue
            try:
                import teach_overlays as T  # noqa: E402
                shot = {'remap': [[0.0, 0.0], [play['duration'], play['duration']]]}
                err += [f'{tag}: {e}' for e in T.validate(to_ov3([a], play), play, shot)]
            except Exception as e:  # a preset that cannot find its event in the play
                err.append(f'{tag}: {e}')
            continue
        real = ALIASES.get(ty, ty)
        if real not in types:
            err.append(f'{tag}: not an engine ov3 type')
        for k in ('player', 'a', 'b', 'src', 'dst', 'id', 'shooter', 'defender'):
            if isinstance(a.get(k), str) and a[k] not in ids:
                err.append(f'{tag}: unknown player {a[k]}')
        for q in a.get('ids', []):
            if q not in ids:
                err.append(f'{tag}: unknown player {q}')
        if 'from' not in a or 'to' not in a or not (0 <= a['from'] < a['to'] <= play['duration'] + 1e-6):
            err.append(f"{tag}: window {a.get('from')}-{a.get('to')} outside the play (0-{play['duration']})")
    return err
