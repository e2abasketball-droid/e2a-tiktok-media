"""spec builder for view.py: python3 shots.py NAME > spec.json (see SHOTS at the bottom)"""
import json
import os
import sys

R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
A4 = os.path.join(R, 'template/public/gev2/athletes')
AN = '/tmp/gev2/anim/'
OUT = '/tmp/gev2/out/athletes/'
CH = {'base': ('c1', 5), 'escolta': ('c2', 1), 'alero': ('c3', 3), 'ala-pivot': ('c4', 6), 'pivot': ('c5', 4)}
OLD = dict(old=True, glb=R + '/template/public/players3d/e2a_player_off_v32_fbcv.glb', rig=R + '/template/src/t3d/realism-v3-2/rigs/e2a-off-v32.rig.json', number='5')
SC = {'base': 1.88 / 2.1, 'escolta': 1.96 / 2.1, 'alero': 2.02 / 2.1, 'ala-pivot': 2.07 / 2.1, 'pivot': 2.13 / 2.1}
POSE = {  # stress poses from the baked V3.3 animations
    'stance': ('zo-main', 'X1', 426), 'lowstance': ('lab-lm-right-v4', 'X4', 72), 'sprint': ('hammer-a-skip-ss', 'O4', 68), 'layup': ('e2al9-iso', 'O2', 239), 'overhead': ('spain-a-roll-ss', 'O5', 202),
    'shot': ('hammer-a-skip-ss', 'O2', 192), 'screen': ('hammer-a-skip-ss', 'O4', 144), 'dribble': ('spain-a-roll-ss', 'O1', 60), 'rest': None}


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


def proofs():
    """every proof image: (name, group, spec)"""
    z = {'base': 1.88, 'escolta': 1.96, 'alero': 2.02, 'ala-pivot': 2.07, 'pivot': 2.13}
    J = []
    A = lambda n, *a, **k: J.append((n, shot(f'{OUT}parts/{n}.jpg', *a, **k)))
    # old against new, same pose, same camera, same light
    for n, az in (('front', 0), ('34back', 145)):
        A('ovn_%s' % n, [old('stance', (-.62 if az < 90 else .62, 0)), ath('alero', 'stance', (.62 if az < 90 else -.62, 0), kit='white', num='5')], (0, 0, .98), 5.2, az, 5, 60, (900, 800), 24)
    A('ovn_close_old', [old('stance')], (0.02, -.12, 1.45), 1.65, 18, 3, 70, (560, 700), 32)
    A('ovn_close_new', [ath('alero', 'stance', kit='white', num='5')], (0.02, -.12, 1.45), 1.65, 18, 3, 70, (560, 700), 32)
    # profiles
    A('profiles', [ath(p, 'rest', ((i - 2) * .98, 0), kit='white' if i % 2 == 0 else 'navy') for i, p in enumerate(CH)], (0, 0, 1.02), 8.6, 0, 3, 60, (1280, 640), 20)
    # heads
    H = [('base', 'c1'), ('escolta', 'c2'), ('alero', 'c3'), ('ala-pivot', 'c4'), ('pivot', 'c5'), ('escolta', 'c6')]
    for p, c in H:
        for v, az in (('f', 0), ('q', -38)):
            a = ath(p, 'rest', kit='navy' if c in ('c2', 'c5') else 'white')
            if c == 'c6':
                a.update(char='c6', tone=2, face='f5')
            A(f'head_{c}_{v}', [a], (0, -.03, z[p] * .94), 1.12, az, 1, 85, (320, 400), 24)
    # kits, finishes
    for k in ('white', 'navy', 'black', 'lab'):
        A('kit_' + k, [ath('escolta' if k in ('navy', 'lab') else 'alero', 'dribble', kit=k)], (0, 0, .95), 3.9, 25, 5, 60, (420, 640), 20)
    for f in ('stylised', 'semi', 'realistic'):
        A('finish_' + f, [ath('base', 'stance', kit='navy')], (0, -.05, 1.22), 2.35, 20, 4, 60, (480, 640), 28, finish=f)
    # stress poses
    for i, (n, t, d, az) in enumerate((('stance', .85, 4.1, 25), ('lowstance', .80, 4.1, 30), ('sprint', .95, 4.1, -50), ('layup', 1.2, 4.9, 25), ('overhead', 1.25, 4.9, 15), ('shot', 1.2, 4.9, -160), ('screen', .95, 4.1, 0), ('dribble', .85, 4.1, 140))):
        A('pose_' + n, [ath(list(CH)[i % 5], n, kit=['white', 'navy', 'black'][i % 3])], (0, 0, t), d, az, 5, 60, (400, 560), 16)
    a = ath('alero', 'stance', kit='white')
    A('accessories', [a, extra(a, 'E2A_Headband', 'E2A_ArmSleeve_R', 'E2A_KneeSleeve_L', 'E2A_Wristband_L')], (0, 0, 1.0), 3.7, 22, 5, 60, (480, 700), 20)
    l1 = dict(ath('alero', 'stance', (.5, 0), kit='navy')); l1['glb'] = l1['glb'].replace('.glb', '_lod1.glb')
    A('lod', [ath('alero', 'stance', (-.5, 0), kit='navy'), l1], (0, 0, 1.0), 4.4, 20, 5, 60, (720, 700), 20)
    return J


if __name__ == '__main__':
    # python3 shots.py GROUP_PREFIX[,PREFIX] out.json
    pre = tuple(sys.argv[1].split(','))
    S = [s for n, s in proofs() if n.startswith(pre)]
    json.dump(S, open(sys.argv[2], 'w')); print(len(S), 'shots')
