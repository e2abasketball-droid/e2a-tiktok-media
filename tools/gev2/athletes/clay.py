"""quick clay preview of numpy meshes (Blender venv): clay.render(out, [(P, faces, colour)], cams=[(az, el, target, dist)])"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from a4lib import *  # noqa
import view
import bpy
import a4mat


def render(out, meshes, cams, res=(420, 640), samples=12, lens=60):
    from PIL import Image
    ims = []
    s = view.reset(res, samples, 0.5)
    for k, (P, T, col) in enumerate(meshes):
        me = bpy.data.meshes.new(f'm{k}'); me.from_pydata(np.asarray(P).tolist(), [], [list(map(int, f)) for f in T]); me.update()
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        m, b = a4mat.principled(f'c{k}', col, 0.7)
        me.materials.append(m)
        o = bpy.data.objects.new(f'm{k}', me); bpy.context.collection.objects.link(o)
    for i, (az, el, tgt, dist) in enumerate(cams):
        for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
            bpy.data.objects.remove(o)
        a_, e_ = math.radians(az), math.radians(el); tgt = np.array(tgt, float)
        f = np.array([math.sin(a_), -math.cos(a_), 0.0]); r = np.array([math.cos(a_), math.sin(a_), 0.0])
        pos = tgt + dist * (f * math.cos(e_) + np.array([0, 0, math.sin(e_)]))
        cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.sensor_width = 36; cd.sensor_height = 36; cd.sensor_fit = 'VERTICAL'
        co = bpy.data.objects.new('cam', cd); bpy.context.collection.objects.link(co); co.location = pos.tolist()
        co.rotation_euler = view.mathutils.Vector((tgt - pos).tolist()).to_track_quat('-Z', 'Y').to_euler(); s.camera = co
        view.studio(tgt.tolist(), (f, r), floor=False)
        s.render.filepath = out + f'.{i}.jpg'
        bpy.ops.render.render(write_still=True)
        ims.append(Image.open(s.render.filepath))
    W = sum(i.width for i in ims); S = Image.new('RGB', (W, ims[0].height)); x = 0
    for i in ims:
        S.paste(i, (x, 0)); x += i.width
    S.save(out, quality=90)
    for i in range(len(ims)):
        os.remove(out + f'.{i}.jpg')


if __name__ == '__main__':
    D = np.load(os.path.join(WORK, 'drape_ref.npz'), allow_pickle=True)
    b = Body(str(D['ref']))
    F = b.F[b.reg[b.F[:, 0]] != 9]
    w = D['J_weld']; J = D['J_pos']; Tj = D['J_tri']
    render(sys.argv[1], [(b.V[:NBODY], F, '#8a5a3c'), (J, w[Tj], '#e8e8ea'), (D['S_pos'], D['S_weld'][D['S_quad']], '#26406e')],
           [(20, 4, (0, 0, 1.25), 3.0), (90, 4, (0, 0, 1.25), 3.0), (180, 6, (0, 0, 1.25), 3.0)])
