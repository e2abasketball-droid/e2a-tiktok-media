"""E2A Graphics Engine V2 / athletes "A4": Blender materials from template/public/gev2/athletes/materials.json (proof renders)
and the kit canvases (jersey / shorts) with the same layout the engine paints. Imported by view.py (Blender venv)."""
import json
import os
from a4lib import OUTDIR, WORK, np
import bpy
from PIL import Image, ImageDraw, ImageFont

TEX = os.path.join(OUTDIR, 'tex')
MJ = os.path.join(OUTDIR, 'materials.json')


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]


def img(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    return im


def spec():
    return json.load(open(MJ)) if os.path.exists(MJ) else {}


OLD = {'E2A_skin': ('#4E3122', 0.62), 'E2A_jersey': ('#F4F4F2', 0.93), 'E2A_trim': ('#C9A24D', 0.75), 'E2A_shorts': ('#F4F4F2', 0.93), 'E2A_sock': ('#F4F4F4', 0.9), 'E2A_shoe': ('#F2F2F0', 0.55),
       'E2A_sole': ('#1A1A1A', 0.6), 'E2A_hair': ('#15100C', 0.92)}


def blender_material(name, ctx, prim):
    if ctx.get('old'):
        return old_material(name, ctx)
    import a4kit
    return a4kit.material(name, ctx, prim)


def principled(name, color=None, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    if color:
        b.inputs['Base Color'].default_value = lin(color) if isinstance(color, str) else (*color, 1)
    b.inputs['Roughness'].default_value = rough
    return m, b


def old_material(name, ctx):
    key = next((k for k in OLD if name.startswith(k)), None)
    col, r = OLD.get(key, ('#888888', 0.7))
    m, b = principled(name + str(ctx['uid']), col, r)
    if key == 'E2A_jersey':
        p = os.path.join(WORK, 'old_jersey.png')
        if not os.path.exists(p):
            W, H = 2048, 1024
            im = Image.new('RGB', (W, H), '#F4F4F2'); d = ImageDraw.Draw(im)
            for u in (0, 0.5, 1):
                d.rectangle([u * W - 7, 0, u * W + 7, H], fill='#C9A24D')
            f = ImageFont.truetype(font_path(), 440)
            for u, s in ((0.25, 1.0), (0.75, 1.22)):
                t = Image.new('RGBA', (700, 640), (0, 0, 0, 0)); dt = ImageDraw.Draw(t)
                dt.text((350, 320), ctx.get('number', '5'), font=f, fill='#C9A24D', stroke_width=12, stroke_fill='#A9842F', anchor='mm')
                t = t.resize((int(700 * s), int(640 * .86 * s)))
                im.paste(t, (int(u * W - t.width / 2), int(H * 0.42 - t.height / 2)), t)
            im.save(p)
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img(p)
        m.node_tree.links.new(n.outputs[0], b.inputs['Base Color'])
    return m


def font_path():
    import glob
    for g in ('/home/user/wt/athletes/template/node_modules/**/anton*.ttf', os.path.join(OUTDIR, '..', '..', '**', 'Anton*.ttf'), '/usr/share/fonts/**/Anton*.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/**/*Bold*.ttf'):
        h = glob.glob(g, recursive=True)
        if h:
            return h[0]
    raise SystemExit('no font')
