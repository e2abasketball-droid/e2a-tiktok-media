#!/usr/bin/env python3
"""E2AL-017 on the Graphics Engine: the 3 shot.screen `pin` labels (WATCHES THE BALL, CAUGHT ON THE SCREEN, SET · HANDS READY)
are not drawn by the Learn bridge. Tested 24 Dec as ov3 floorText beside the player: the players stand over the floor light and
cover the words (2 of 3 unreadable). Each pin repeats the caption on screen at the same moment and the player keeps his ring, so the
pins are left out (one idea at a time). Writes e2al017.gev21.props.json next to the props (screen pins removed, nothing else changed)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
p = json.load(open(os.path.join(HERE, '..', 'e2al017.props.json')))
n = 0
for s in p['episode']['shots']:
    old = s.get('screen', []) or []
    s['screen'] = [it for it in old if it.get('type') != 'pin']
    n += len(old) - len(s['screen'])
json.dump(p, open(os.path.join(HERE, '..', 'e2al017.gev21.props.json'), 'w'))
print('pins left out:', n)
