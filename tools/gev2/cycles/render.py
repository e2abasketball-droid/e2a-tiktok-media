"""E2A Graphics Engine V2: tier CINEMATIC, path tracing with Blender Cycles on the CPU.

  node tools/gev2/cycles/export.mjs shot.json /tmp/x --frames 0            the world of the spec as data
  /opt/venv-bpy/bin/python tools/gev2/cycles/render.py /tmp/x out.jpg      out.jpg, or out/0000.jpg ... for several frames
      --frames 0,3-5 (default: all exported)  --scale 0.5  --samples 32  --threads 3  --no-blur  --no-lens  --set key_radius=1.5 (bscene.LOOK)
      --crop 0.2,0.1,0.8,0.5 (x0,y0,x1,y1 of the frame, y down)  --exr (keep the linear picture)  --plate (picture, depth, player index for hold.py)  --no-lock  --time log.json
      --over 1.5 (render larger and shrink before the grade: the denoiser keeps finer detail for the same number of rays)
      --samples 8,16,32 (several qualities of one scene: out.8.jpg, out.16.jpg ... for compare.py knee)

The scene is built outside the render lock; every frame takes the lock of tools/gev2/lock.sh for itself, so other workers get their turn.
"""
import argparse
import fcntl
import json
import os
import resource
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def frames_of(s, n):
    if not s:
        return list(range(n))
    out = []
    for p in s.split(','):
        a, _, b = p.partition('-')
        out += range(int(a), int(b or a) + 1)
    return out


def settings(s, W, H, a):
    r, c = s.render, s.cycles
    r.engine = 'CYCLES'
    c.device, c.samples = 'CPU', a.samples
    c.use_adaptive_sampling, c.adaptive_threshold, c.adaptive_min_samples = True, a.noise, max(4, a.samples // 4)
    c.use_denoising, c.denoiser = not a.raw, 'OPENIMAGEDENOISE'
    c.denoising_input_passes, c.denoising_prefilter = 'RGB_ALBEDO_NORMAL', 'ACCURATE'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 4, 2, 2, 0, 6
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_direct, c.sample_clamp_indirect, c.blur_glossy = 0, 4, 0.6
    c.use_light_tree = True
    c.filter_width = 1.2
    r.use_persistent_data = True
    r.threads_mode, r.threads = 'FIXED', a.threads
    k = a.scale * getattr(a, 'over', 1)
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(W * k), round(H * k), 100
    r.use_motion_blur = not a.no_blur
    if a.crop:
        x0, y0, x1, y1 = map(float, a.crop.split(','))
        r.use_border, r.use_crop_to_border = True, False
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, 1 - y1, 1 - y0
    r.film_transparent = False
    i = r.image_settings
    i.media_type = 'MULTI_LAYER_IMAGE'
    i.file_format, i.color_depth, i.exr_codec = 'OPEN_EXR_MULTILAYER', '32', 'NONE'
    v = bpy.context.view_layer
    v.use_pass_z = v.use_pass_object_index = True


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder'); p.add_argument('out')
    p.add_argument('--frames'); p.add_argument('--scale', type=float, default=1.0); p.add_argument('--over', type=float, default=1.0); p.add_argument('--samples', default='16'); p.add_argument('--noise', type=float, default=0.02)
    p.add_argument('--threads', type=int, default=3); p.add_argument('--set', action='append', default=[]); p.add_argument('--time'); p.add_argument('--crop')
    for k in ('--no-blur', '--no-lens', '--exr', '--plate', '--no-lock', '--raw'):
        p.add_argument(k, action='store_true')
    a = p.parse_args()
    os.nice(10)
    t0 = time.time()
    from bscene import Scene, bpy
    import numpy as np
    from a4pose import AN  # noqa: F401
    from PIL import Image
    from exr import read_exr
    from grading import CRISP, finish
    look = {k: float(v) for k, v in (x.split('=') for x in a.set)}
    sc = Scene(a.folder, blur=not a.no_blur, look=look, lens=not a.no_lens)
    S = sc.S
    quality = [int(x) for x in a.samples.split(',')]
    todo = [(i, q) for i in frames_of(a.frames, len(S['frames'])) for q in quality]
    a.samples = quality[0]
    settings(sc.s, S['width'], S['height'], a)
    many = len(todo) > len(quality) or not os.path.splitext(a.out)[1]
    os.makedirs(a.out if many else os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    log = {'build': time.time() - t0, 'frames': [], 'size': [sc.s.render.resolution_x, sc.s.render.resolution_y], 'threads': a.threads}
    print('scene built in %.1f s' % log['build'], flush=True)
    for i, q in todo:
        t1 = time.time()
        f = sc.frame(i)
        sc.s.cycles.samples, sc.s.cycles.adaptive_min_samples = q, max(4, q // 4)
        sc.s.cycles.seed = f['frame']
        out = os.path.join(a.out, '%04d.jpg' % f['frame']) if many else a.out
        if len(quality) > 1:
            out = '%s.%d%s' % (os.path.splitext(out)[0], q, os.path.splitext(out)[1])
        exr = os.path.splitext(out)[0] + '.exr'
        sc.s.render.filepath = os.path.abspath(exr)
        t2 = time.time()
        with open('/tmp/gev2/render.lock', 'w') as lk:
            if not a.no_lock:
                fcntl.flock(lk, fcntl.LOCK_EX)
            t3, c3 = time.time(), time.process_time()
            bpy.ops.render.render(write_still=True)
            t4, c4 = time.time(), time.process_time()
        E = read_exr(exr, ('Combined.R', 'Combined.G', 'Combined.B', 'Depth.Z', 'Object Index.X'))
        ch = lambda n: next(v for k, v in E.items() if k.endswith(n))
        C, Z, K = np.stack([ch(f'Combined.{c}') for c in 'RGB'], -1) * sc.look['gain'], ch('Depth.Z'), ch('Object Index.X')
        if a.over != 1:
            size = round(S['width'] * a.scale), round(S['height'] * a.scale)
            fit = lambda x, how: np.asarray(Image.fromarray(x.astype('float32')).resize(size, how))
            C, Z = np.stack([fit(np.minimum(C[..., k], 60), Image.BOX if a.over >= 2 else Image.HAMMING) for k in range(3)], -1), fit(Z, Image.NEAREST)
        if a.plate:
            np.savez(os.path.splitext(out)[0] + '.npz', c=np.minimum(C, 60).astype(np.float16), z=np.minimum(Z, 60).astype(np.float16), k=np.rint(K).astype(np.uint8))
        img = finish(C, S['grade'], S['light'].get('haze'), Z, f['frame'], CRISP)
        im = Image.fromarray((img * 255 + 0.5).astype('uint8'))
        if a.crop:
            w, h = im.size
            im = im.crop([round(k * z) for k, z in zip(map(float, a.crop.split(',')), (w, h, w, h))])
        im.save(out, **({} if out.endswith('.png') else {'quality': 93, 'subsampling': 0}))
        if not a.exr:
            os.remove(exr)
        r = {'frame': f['frame'], 'samples': q, 'load': os.getloadavg()[0], 'pose': t2 - t1, 'wait': t3 - t2, 'render': t4 - t3, 'cpu': c4 - c3, 'finish': time.time() - t4, 'rss_mb': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}
        log['frames'].append(r)
        print(out, ' '.join(f'{k} {v:.1f}' if isinstance(v, float) else f'{k} {v}' for k, v in r.items()), flush=True)
    if a.time:
        json.dump(log, open(a.time, 'w'), indent=1)
