"""research9: headless Blender (pip `bpy` 5.3.0, GPL-3.0 wheel in a throwaway venv) render probe on an E2A play scene.

1) build the blocking scene with the EXISTING tool tools/blender/iq_scene_from_play.py (not rewritten here);
2) open it and render one frame with Cycles CPU at several sample counts (+ OpenImageDenoise when available) and try
   EEVEE Next (expected to fail without a GPU / EGL) -> times + PNGs.
usage: /tmp/lab/research9/venvbpy/bin/python -I tools/lab/research9/bpy_render_probe.py --blend scene.blend --out dir
"""
import argparse, json, os, sys, time
import bpy

ap = argparse.ArgumentParser()
ap.add_argument('--blend', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--frame', type=int, default=200)
ap.add_argument('--res', default='540x960')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
rx, ry = map(int, a.res.split('x'))
res = {'bpy': bpy.app.version_string, 'threads_cpu': os.cpu_count(), 'runs': []}
bpy.ops.wm.open_mainfile(filepath=a.blend)
sc = bpy.context.scene
cams = [o for o in sc.objects if o.type == 'CAMERA']
res['cameras'] = [c.name for c in cams]
sc.camera = next((c for c in cams if 'B' in c.name.split()[0] or c.name.endswith('B')), cams[0]) if cams else None
sc.frame_set(a.frame)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = rx, ry, 100
sc.render.image_settings.file_format = 'PNG'
sc.render.threads_mode = 'FIXED'
sc.render.threads = 2   # shared machine
for samples, den in [(16, False), (16, True), (64, True)]:
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_denoising = den
    if den:
        sc.cycles.denoiser = 'OPENIMAGEDENOISE'
    p = os.path.join(a.out, f'cycles_s{samples}_{"dn" if den else "raw"}.png')
    sc.render.filepath = p
    t0 = time.time(); ok = True; err = None
    try:
        bpy.ops.render.render(write_still=True)
    except Exception as e:  # noqa
        ok, err = False, str(e)[:200]
    res['runs'].append({'engine': 'CYCLES', 'samples': samples, 'denoise': den, 'ok': ok, 'sec': round(time.time() - t0, 2), 'err': err, 'png': p})
json.dump(res, open(os.path.join(a.out, 'bpy_probe.json'), 'w'), indent=1)
# GPU rasterisers: bpy 5.3 aborts the PROCESS (no libEGL / Vulkan in the container), so they run last and the
# Cycles numbers are already saved above. Result recorded in S2_TECH_RADAR.md.
for eng in ['BLENDER_WORKBENCH', 'BLENDER_EEVEE_NEXT']:
    t0 = time.time(); ok = True; err = None
    try:
        sc.render.engine = eng
        sc.render.filepath = os.path.join(a.out, f'{eng.lower()}.png')
        bpy.ops.render.render(write_still=True)
    except Exception as e:  # noqa
        ok, err = False, str(e)[:200]
    res['runs'].append({'engine': eng, 'ok': ok, 'sec': round(time.time() - t0, 2), 'err': err})
json.dump(res, open(os.path.join(a.out, 'bpy_probe.json'), 'w'), indent=1)
print(json.dumps(res, indent=1))
