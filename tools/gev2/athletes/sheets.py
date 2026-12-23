"""labelled proof sheets from the single renders of shots.py + three_check.py -> /tmp/gev2/out/athletes/*.jpg (system Python)"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
from textures import anton

O = '/tmp/gev2/out/athletes/'
P = O + 'parts/'


def sheet(name, title, cells, cols, scale=1.0, q=88):
    """cells: [(file, label)]"""
    ims = [(Image.open(f if f.startswith('/') else P + f).convert('RGB'), t) for f, t in cells if os.path.exists(f if f.startswith('/') else P + f)]
    if not ims:
        print('missing', name); return
    w, h = max(i.width for i, _ in ims), max(i.height for i, _ in ims)
    w, h = int(w * scale), int(h * scale); bar = 40; rows = -(-len(ims) // cols)
    W = Image.new('RGB', (w * cols, 64 + rows * (h + bar)), '#0B1C3D'); d = ImageDraw.Draw(W)
    d.text((18, 8), title, font=anton(34), fill='#C9A24D')
    for k, (im, t) in enumerate(ims):
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
        x, y = (k % cols) * w, 64 + (k // cols) * (h + bar)
        W.paste(im, (x + (w - im.width) // 2, y)); d.text((x + 14, y + h + 4), t, font=anton(22), fill='#FFFFFF')
    W.save(O + name, quality=q, optimize=True); print(name, W.size, '%.0f KB' % (os.path.getsize(O + name) / 1e3))


sheet('01_old_vs_new_front_back.jpg', 'OLD PLAYER (LEFT) AND A4 (RIGHT): SAME POSE, CAMERA AND LIGHT', [('ovn_front.jpg', 'FRONT'), ('ovn_34back.jpg', '3/4 BACK')], 2)
sheet('02_old_vs_new_close.jpg', 'HEAD AND TORSO, SAME POSE, CAMERA AND LIGHT', [('ovn_close_old.jpg', 'OLD: E2A_PLAYER_OFF_V32_FBCV'), ('ovn_close_new.jpg', 'NEW: A4 ALERO')], 2)
sheet('03_profiles.jpg', 'FIVE PROFILES: BASE 1.88  ESCOLTA 1.96  ALERO 2.02  ALA-PIVOT 2.07  PIVOT 2.13 M', [('profiles.jpg', 'REST POSE, SAME SCALE')], 1)
C = {'c1': 'C1 TWISTS, GOATEE', 'c2': 'C2 CURLS, STUBBLE', 'c3': 'C3 BUZZ CUT', 'c4': 'C4 FADE, SHORT BEARD', 'c5': 'C5 AFRO, GOATEE', 'c6': 'C6 CURLS'}
sheet('04_heads.jpg', 'SIX FICTIONAL HEADS', [(f'head_{c}_{v}.jpg', t) for v in 'fq' for c, t in C.items()], 6)
sheet('05_kits.jpg', 'KITS', [('kit_white.jpg', 'WHITE / GOLD'), ('kit_navy.jpg', 'NAVY / WHITE'), ('kit_black.jpg', 'BLACK / GOLD'), ('kit_lab.jpg', 'WHITE LAB')], 4)
sheet('06_finishes.jpg', 'THREE FINISHES (MATERIALS.JSON)', [('finish_stylised.jpg', 'STYLISED'), ('finish_semi.jpg', 'SEMI (RECOMMENDED)'), ('finish_realistic.jpg', 'REALISTIC')], 3)
sheet('07_stress_poses.jpg', 'STRESS POSES FROM REAL BAKED PLAYS', [(f'pose_{n}.jpg', t) for n, t in (('stance', 'DEFENSIVE STANCE'), ('lowstance', 'HIGH KNEE, LOW BODY'), ('sprint', 'SPRINT'), ('layup', 'LAYUP'), ('overhead', 'ARMS OVERHEAD'), ('shot', 'SHOT, BACK'), ('screen', 'SCREEN / SET'), ('dribble', 'WIDE DRIBBLE, BACK'))], 4)
sheet('08_accessories_lod.jpg', 'OPTIONAL MESHES, AND LEVEL OF DETAIL', [('accessories.jpg', 'HEADBAND, ARM SLEEVE, WRISTBAND, KNEE SLEEVE'), ('lod.jpg', 'LOD0 (LEFT) AND LOD1 (RIGHT) FROM CLOSE')], 2)
sheet('09_three_js.jpg', 'REAL THREE.JS, BONES SET LIKE SKINNEDATHLETE.TSX', [(P + 'three_pose.png', 'LOD0, FINISH SEMI'), (P + 'three_lod1.png', 'LOD1 (5-6K TRIANGLES)')], 1)
sheet('10_three_js_close.jpg', 'REAL THREE.JS, CLOSE', [(P + 'three_close.png', 'FINISH SEMI')], 1)
sheet('11_phone_size.jpg', 'PHONE SIZE: HEADS 25-40 PX HIGH', [(P + 'three_pose.png', 'THREE.JS AT 45 %')], 1, 0.45)
