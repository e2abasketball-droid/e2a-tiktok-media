"""E2A Graphics Engine V2 / Cycles: what does each effect cost? One crop, one effect switched off at a time, CPU seconds (independent of what else
the machine does). Needs the render lock for about a minute.

  tools/gev2/lock.sh /opt/venv-bpy/bin/python tools/gev2/cycles/cost.py <export dir> [samples] [crop x0,y0,x1,y1]
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bscene import Scene, bpy  # noqa: E402
import render  # noqa: E402

render.bpy = bpy


def main(folder, samples=16, crop='0.3,0.3,0.62,0.48'):
    os.nice(10)
    sc = Scene(folder)
    s, c = sc.s, sc.s.cycles
    a = argparse.Namespace(samples=samples, noise=0.02, raw=False, threads=3, scale=1.0, no_blur=False, crop=crop)
    W, H = sc.S['width'], sc.S['height']
    render.settings(s, W, H, a)
    sc.frame(0)
    s.render.filepath = '/tmp/gev2-cost.exr'
    principled = [n for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']

    def weight(k, on):
        for n in principled:
            q = n.inputs[k]
            if not on:
                n[k] = q.default_value
                q.default_value = 0
            else:
                q.default_value = n[k]

    def attr(o, k, v):
        old = getattr(o, k)
        return lambda on: setattr(o, k, old if on else v)
    variants = {
        'motion blur': attr(s.render, 'use_motion_blur', False), 'lens': attr(sc.cd.dof, 'use_dof', False), 'light tree': attr(c, 'use_light_tree', False),
        'subsurface skin': lambda on: weight('Subsurface Weight', on), 'sheen of the cloth': lambda on: weight('Sheen Weight', on),
        'varnish of the floor': lambda on: weight('Coat Weight', on), 'light from bounces': attr(c, 'max_bounces', 1), 'denoiser': attr(c, 'use_denoising', False)}

    def once():
        sc.frame(0)                                                                         # tags the scene: settings of Cycles changed from Python reach a persistent render only then
        t, w = time.process_time(), time.time()
        bpy.ops.render.render(write_still=True)
        return time.process_time() - t, time.time() - w
    once()                                                                                  # first picture: loads the kernels and builds everything
    c.samples = 1
    fixed, _ = once()
    c.samples = samples
    base, wall = once()
    x0, y0, x1, y1 = map(float, crop.split(','))
    px = (x1 - x0) * W * (y1 - y0) * H
    print('fixed per picture %.1f CPU s; %d samples on %.0f k pixels: %.1f CPU s (%.1f s), %.2f million samples per CPU second' % (fixed, samples, px / 1e3, base, wall, px * samples / 1e6 / max(base - fixed, 0.1)), flush=True)
    for name, switch in variants.items():
        switch(False)
        t, _ = once()
        switch(True)
        print('  without %-22s %5.1f CPU s   %+4.0f %%' % (name, t, 100 * (t - base) / max(base - fixed, 0.1)), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], *[int(x) for x in sys.argv[2:3]], *sys.argv[3:4])
