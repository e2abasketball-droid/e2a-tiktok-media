#!/usr/bin/env python3
"""E2AL-003 remake on the new graphics engine: small play patches for faults the gev2 ball judge finds in the V4 plays.
Idempotent; patches template/tactical/plays/e2al3-*.json AND the copies inside e2al003.props.json (the bridge reads the props).
  g3      SNAP: O1 dribbled straight into an overhead pass at 4.65 s -> he gathers the ball 0.2 s before (same pass time).
  c5-slip PENETRATION: O5's layup clipped the ring by 4 cm -> his release spot moves 0.15 m out (0.45 -> 0.60 m from the ring centre), same timing, still a make. ('glass' broke clearance.py with NaN; a higher jump H 0.50 did not help.)
  O1 hand (owner 25 Dec): "el jugador 1 bota con su mano izquierda mientras penetra por la derecha" -> every O1 dribble that started
          with the left hand (hand -1, crossover at 0.55 s that the engine does not use) now dribbles with the RIGHT hand, no crossover.
          The complete game possessions g1-g3 already use the right hand (owner: correct) and are not touched.
The TRAVEL findings of m-norelocate / m-rollstop / m-static / m-predetermine happen after the play time the edit shows (remap ends 3.2-3.6 s)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
PLAYS = os.path.join(HERE, '..', '..', '..', 'tactical', 'plays')
PROPS = os.path.join(HERE, 'e2al003.props.json')


def patch(pid, p):
    if pid == 'e2al3-g3':
        b = p['ball']
        if b[0]['type'] == 'hold' and b[0].get('dribble') and b[0]['to'] == 4.65:
            b[0]['to'] = 4.45
            b.insert(1, {'type': 'hold', 'player': 'O1', 'from': 4.45, 'to': 4.65})
            for d in p.get('learnMeta', {}).get('dribbles', []):
                if d[0] == 'O1' and d[2] == 4.65:
                    d[2] = 4.45
    if pid == 'e2al3-c5-slip':
        for b in p['ball']:
            if b['type'] == 'layup' and b['player'] == 'O5':
                b.pop('glass', None)
                b.pop('H', None)
        # the release spot was 0.45 m from the centre of the ring (ball through the front of the ring): O5's last 0.7 s of
        # approach eases 0.15 m further out along the same line (release ~0.60 m, like r1 0.53 / c5-switch 0.64)
        if not p.get('_gev2SlipOut'):
            ux, uy = 0.64, 0.77
            for q in p['tracks']['O5']:
                if q[0] > 2.4:
                    w = min(1.0, (q[0] - 2.4) / 0.6)
                    w = w * w * (3 - 2 * w)
                    q[1] = round(q[1] + 0.15 * ux * w, 4)
                    q[2] = round(q[2] + 0.15 * uy * w, 4)
            p['_gev2SlipOut'] = True
    if pid not in ('e2al3-g1', 'e2al3-g2', 'e2al3-g3'):
        for b in p['ball']:
            if b.get('type') == 'hold' and b.get('player') == 'O1' and b.get('dribble') and b.get('hand') == -1:
                b['hand'] = 1
                b.pop('cross', None)
    return p


props = json.load(open(PROPS))
for pid in sorted(props['episode']['plays']):
    f = os.path.join(PLAYS, pid + '.json')
    json.dump(patch(pid, json.load(open(f))), open(f, 'w'), indent=1)
    props['episode']['plays'][pid] = patch(pid, props['episode']['plays'][pid])
json.dump(props, open(PROPS, 'w'), separators=(',', ':'))
print('patched g3, c5-slip, O1 right hand')
