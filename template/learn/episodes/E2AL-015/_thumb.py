#!/usr/bin/env python3
"""E2AL-015 thumbnail props (from template/): the weak-side baseline cut frozen just before the catch (helper turned
toward the drive, cutter behind his back, pass on the way), action on the right, the Learn thumb card on the left. Then:
  STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/e2al15/thumb-props.json OUT 1.5"""
import importlib.util, json
spec = importlib.util.spec_from_file_location('g', 'learn/episodes/E2AL-015/_gen-e2al015.py'); g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open('learn/episodes/E2AL-015/e2al015.props.json'))
ep = props['episode']
c = g.cam((-7.3, 7.3, -0.1, 8.6), pitch=46, yaw=-8, safe=(0.47, 0.02, 0.06, 0.04))
m = g.M['penbl']; p = round(m['p_cut'] + 0.35, 3)
GOLD, RED = g.GOLD, g.RED
ov = g.markers(0, 5) + [g.ring('O5', 0, 5, GOLD, 1.0), g.ring('X5', 0, 5, RED, 1.0),
                        {'type': 'route', 'player': 'O5', 't0': m['cut'], 't1': m['gather'], 'color': GOLD, 'dashed': False, 'consume': False, 'from': 0, 'to': 5}]
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': 'penbl', 'remap': [[0, p], [5, p + 0.0005]], 'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': [], 'sfx': []}]
ep['plays'] = {'penbl': g.PL['penbl']}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, 'kicker': 'E2A LEARN · OFFENSE', 'badge': '015', 'title': ['OFF-BALL', 'MOVEMENT'], 'sub': 'Read · cut · relocate · hold'}]
json.dump(props, open('/tmp/e2al15/thumb-props.json', 'w'))
print('thumb props ok, play time', p)
