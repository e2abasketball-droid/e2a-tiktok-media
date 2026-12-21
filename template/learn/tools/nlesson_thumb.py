#!/usr/bin/env python3
"""E2A Learn new lessons (V005): thumbnail props (from template/). One frozen action frame on the right, the Learn thumb
card on the left (same layout as E2AL-015 _thumb.py). Then render the still under the shared render lock:
  python3 learn/tools/nlesson_thumb.py n01 /tmp/v005les/n01-thumb-props.json
  flock /tmp/e2a_render.lock env PUBLIC_DIR=/home/user/e2a-tiktok-media/template/public STILL_SCALE=1 npx tsx learn/tools/stills.mts /tmp/v005les/n01-thumb-props.json OUTDIR 1.5
"""
import importlib.util, json, sys

K, OUT = sys.argv[1], sys.argv[2]
EP = {'n01': 'E2AL-N01', 'n02': 'E2AL-N02'}[K]
spec = importlib.util.spec_from_file_location('g', f'learn/episodes/{EP}/_gen.py')
g = importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
props = json.load(open(f'learn/episodes/{EP}/props.json'))
ep = props['episode']
c = g.cam((-7.3, 7.3, -0.1, 9.6), pitch=46, yaw=-8, safe=(0.47, 0.02, 0.06, 0.04))
GOLD, RED = g.GOLD, g.RED
if K == 'n01':   # front cut: cutter past his defender, return pass on the way
    play = 'front'; m = g.M[play]; p = round(m['p_back'] + 0.3, 3)
    ov = g.markers(0, 5) + [g.ring('O1', 0, 5, GOLD, 1.0), g.ring('X1', 0, 5, RED, 1.0),
                            g.route('O1', m['cut'], m['gather'], 0, 5)]
    card = dict(kicker='E2A LEARN · LEVEL 1', badge='N01', title=['GIVE', 'AND GO'], sub='Pass · cut · get it back')
else:            # baseline drive, help comes, kick to the corner
    play = 'corner'; m = g.M[play]; p = round(m['p_kick'] + 0.2, 3)
    ov = g.markers(0, 5) + [g.ring('X4', 0, 5, RED, 1.0), g.ring('O4', 0, 5, GOLD, 1.0)]
    card = dict(kicker='E2A LEARN · LEVEL 1', badge='N02', title=['DRIVE', 'AND KICK'], sub='Create · read the help · pass')
ep['shots'] = [{'id': 'thumb', 'name': 'thumb', 'at': 0, 'play': play, 'remap': [[0, p], [5, p + 0.0005]],
                'camera': [g.key(0, c), g.key(5, c)], 'ov3': ov, 'screen': [], 'sfx': []}]
ep['plays'] = {play: g.PL[play]}
ep['words'] = [{'text': 'x', 'start': 0.1, 'end': 4.0}]; ep['tail'] = 1.0; ep['noSubtitles'] = True
props['learn'] = [{'type': 'thumb', 'from': 0, 'to': 5, **card}]
json.dump(props, open(OUT, 'w'))
print('thumb props ok', play, 'play time', p)
