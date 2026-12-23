"""spec builder for view.py: python3 shots.py NAME > spec.json (see SHOTS at the bottom)"""
import json
import os
import sys

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
A4 = os.path.join(R, 'template/public/gev2/athletes')
AN = '/tmp/gev2/anim/'
OUT = '/tmp/gev2/out/athletes/'
CH = {'base': ('c1', 5), 'escolta': ('c2', 1), 'alero': ('c3', 3), 'ala-pivot': ('c4', 6), 'pivot': ('c5', 4)}
OLD = dict(old=True, glb=R + '/template/public/players3d/e2a_player_off_v32.glb', rig=R + '/template/src/t3d/realism-v3-2/rigs/e2a-off-v32.rig.json', number='5')
SC = {'base': 1.88 / 2.1, 'escolta': 1.96 / 2.1, 'alero': 2.02 / 2.1, 'ala-pivot': 2.07 / 2.1, 'pivot': 2.13 / 2.1}
POSE = {  # stress poses from the baked V3.3 animations
    'stance': ('zo-main', 'X1', 426), 'lowstance': ('lab-lm-right-v4', 'X4', 72), 'sprint': ('hammer-a-skip-ss', 'O4', 68), 'layup': ('e2al9-iso', 'O2', 239), 'overhead': ('spain-a-roll-ss', 'O5', 202),
    'shot': ('hammer-a-skip-ss', 'O2', 192), 'screen': ('lab-lm-right-v4', 'O5', 150), 'dribble': ('spain-a-roll-ss', 'O1', 60), 'rest': None}


def ath(prof, pose='rest', at=(0, 0), yaw=0, kit='white', num='23', **k):
    d = dict(glb=f'{A4}/a4_{prof}.glb', rig=f'{A4}/a4-{prof}.rig.json', at=list(at), yaw=yaw, char=CH[prof][0], tone=CH[prof][1], kit=kit, number=num, sc=SC[prof], **k)
    p = POSE[pose] if isinstance(pose, str) else pose
    if p:
        d.update(anim=AN + p[0] + '.v33.anim.json', pid=p[1], frame=p[2])
    return d


def extra(a, *names):
    """the same athlete, optional meshes only (extras GLB)"""
    return dict(a, glb=a['glb'].replace('.glb', '_extras.glb'), only=list(names), ground_glb=a['glb'])


def old(pose='rest', at=(0, 0), yaw=0, sc=2.02 / 2.1):
    d = dict(OLD, at=list(at), yaw=yaw, sc=sc)
    p = POSE[pose] if isinstance(pose, str) else pose
    if p:
        d.update(anim=AN + p[0] + '.v33.anim.json', pid=p[1], frame=p[2])
    return d


def shot(out, aths, target=(0, 0, 1.0), dist=4.0, az=0, el=5, lens=60, res=(480, 800), samples=24, **k):
    return dict(out=out, athletes=aths, cam=dict(target=list(target), dist=dist, az=az, el=el, lens=lens), res=list(res), samples=samples, **k)
