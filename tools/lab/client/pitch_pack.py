#!/usr/bin/env python3
"""E2A Lab Client Studio (Wave D): one-page PITCH PACK sheet per brand ("what your club gets"), Pillow only.
Uses the REAL rendered stills of that brand (intro, 3D play, broadcast overlays, outro), the brand's palette / fonts /
layouts from its JSON, the WCAG QC values (port in onboard_brand.py), a deliverable list and the concept disclaimer.
No prices, no client claims, no third-party marks.
  python3 -I tools/lab/client/pitch_pack.py <brand.json> <stills_dir> <prefix> <out_base> [--crest template/public/lab/brands/<ID>_crest.png]
stills_dir must hold <prefix>_intro.png, <prefix>_play.png, <prefix>_overlays.png, <prefix>_outro.png (missing = framed gap).
Writes <out_base>.jpg and <out_base>.pdf (A4 portrait, 200 dpi)."""
import argparse, os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import onboard_brand as ob  # noqa: E402
from make_brand_crest import FONT_FILE  # noqa: E402

W, H, M = 1654, 2339, 90                       # A4 @ 200 dpi, margin
PAGE, TEXT, MUTED, RULE = '#F6F5F2', '#17191D', '#5E636B', '#D9D7D2'
KIND_NOUN = {'club': 'club', 'academy': 'academy', 'federation': 'federation', 'brand': 'brand', 'league': 'league', 'school': 'school'}

def font(fam, size, var=None):
    fpath, v = FONT_FILE.get(fam, FONT_FILE['Inter'])
    f = ImageFont.truetype(os.path.join(ob.PUB, fpath), size)
    for name in ([var] if var else []) + ([v] if v else []):
        try:
            f.set_variation_by_name(name); break
        except Exception:
            pass
    return f

def body(size, weight='Regular'):
    f = ImageFont.truetype(os.path.join(ob.PUB, 'inter.woff2'), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f

def wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur); cur = w
    return lines + ([cur] if cur else [])

def fit_font(d, text, fam, start, width, minimum=40):
    s = start
    while s > minimum and d.textlength(text, font=font(fam, s)) > width:
        s -= 4
    return font(fam, s)

def deliverables(b):
    v2 = b.get('v2', {})
    return [
        ('9:16 tactics reels in your colours', 'Built on validated plays: every play passes the E2A basketball validator before it is rendered.'),
        ('Your 3D court', f'Key paint in your identity colour, {v2.get("floor", "maple")} parquet, your crest at centre court, home kit + neutral guest kit.'),
        ('Intro and outro cards', f'{v2.get("intro", "arena").title()} intro and {v2.get("outro", v2.get("intro", "arena")).title()} outro, in your fonts and tagline.'),
        ('Broadcast layer', f'{v2.get("scoreboard", "block").title()} scoreboard bug and lower thirds matched to your identity.'),
        ('3D teaching marks', f'Rings and pass lanes in your accent ({v2.get("accent_weight", "regular")} weight). Red stays reserved for defensive errors.'),
        ('Brand pre-flight and QC report', 'WCAG contrast checks, court readability, crest / logo checks before anything is produced.'),
        ('One brand file, every video', 'A single brand JSON re-skins every new episode: no per-video design work.'),
    ]

def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('brand'); ap.add_argument('stills'); ap.add_argument('prefix'); ap.add_argument('out')
    ap.add_argument('--crest'); a = ap.parse_args(argv)
    import json
    b = json.load(open(a.brand)); v2 = b.get('v2', {}); kind = KIND_NOUN[v2.get('kind', 'club')]
    crest = a.crest or os.path.join(ob.PUB, 'lab', 'brands', f'{b["client_id"]}_crest.png')
    if b.get('logo') and not a.crest:
        crest = os.path.join(ob.PUB, b['logo'])
    disp = v2.get('display_font', 'Anton')
    im = Image.new('RGB', (W, H), PAGE); d = ImageDraw.Draw(im)
    # ---- header band in the brand colours
    HB = 420
    d.rectangle([0, 0, W, HB], fill=b['primary'])
    d.rectangle([0, HB, W, HB + 14], fill=b['secondary'])
    if os.path.isfile(crest):
        c = Image.open(crest).convert('RGBA').resize((280, 280), Image.LANCZOS); im.paste(c, (M, 70), c)
    x0 = M + 320
    d.text((x0, 86), (v2.get('eyebrow') or kind).upper(), font=body(30, 'Bold'), fill=b['secondary'] if ob.contrast(b['secondary'], b['primary']) >= 3 else b['ink'])
    nf = fit_font(d, b['name'] if not disp == 'Anton' else b['name'].upper(), disp, 104, W - x0 - M)
    d.text((x0, 136), b['name'] if not disp == 'Anton' else b['name'].upper(), font=nf, fill=b['ink'])
    if v2.get('tagline'):
        d.text((x0, 270), v2['tagline'], font=body(36, 'Medium'), fill=b['ink'])
    label = f'Concept identity · not a real {kind}' if b.get('is_demo', True) else 'Prepared for client review'
    d.text((x0, 334), label, font=body(26, 'SemiBold'), fill=ob.mix(b['ink'], b['primary'], 0.25))
    d.text((W - M, 30), 'E2A Studio · Client Studio', font=body(22, 'SemiBold'), fill=ob.mix(b['ink'], b['primary'], 0.35), anchor='ra')
    # ---- title
    y = HB + 70
    d.text((M, y), f'What your {kind} gets', font=body(64, 'ExtraBold'), fill=TEXT)
    d.text((M, y + 84), 'Real stills from the E2A engine: the same validated play (horns-rp-a-help) dressed in this identity.', font=body(28), fill=MUTED)
    # ---- 4 stills
    y += 150
    cols = [('intro', 'Intro card'), ('play', '3D court + scoreboard + lower third'), ('overlays', 'Broadcast layer'), ('outro', 'Outro card')]
    tw = 318; th = int(tw * 16 / 9); gap = (W - 2 * M - 4 * tw) // 3
    for i, (k, cap) in enumerate(cols):
        x = M + i * (tw + gap); p = os.path.join(a.stills, f'{a.prefix}_{k}.png')
        if os.path.isfile(p):
            im.paste(Image.open(p).convert('RGB').resize((tw, th), Image.LANCZOS), (x, y))
        else:
            d.rectangle([x, y, x + tw, y + th], outline='#B0B0B0', width=3); d.text((x + 20, y + 20), 'still missing', font=body(24), fill=MUTED)
        d.rectangle([x, y, x + tw, y + th], outline=RULE, width=2)
        for j, line in enumerate(wrap(d, cap, body(24, 'SemiBold'), tw)):
            d.text((x, y + th + 16 + j * 30), line, font=body(24, 'SemiBold'), fill=TEXT)
    y += th + 90
    # ---- deliverables (left) + identity system (right)
    lx, lw = M, 860; rx = M + lw + 70; rw = W - M - rx
    d.text((lx, y), 'Deliverables', font=body(38, 'ExtraBold'), fill=TEXT)
    yy = y + 64
    for t, s in deliverables(b):
        d.rectangle([lx, yy + 10, lx + 14, yy + 24], fill=b['secondary'] if not ob.is_light(b['secondary']) or ob.is_light(b['primary']) else b['primary'])
        d.text((lx + 32, yy), t, font=body(28, 'Bold'), fill=TEXT)
        for j, line in enumerate(wrap(d, s, body(23), lw - 32)):
            d.text((lx + 32, yy + 36 + j * 29), line, font=body(23), fill=MUTED)
        yy += 36 + 29 * len(wrap(d, s, body(23), lw - 32)) + 12
    d.text((rx, y), 'Identity system', font=body(38, 'ExtraBold'), fill=TEXT)
    sy = y + 64
    sw = [('Primary', b['primary']), ('Accent', b['secondary']), ('Text', b['ink']), ('Defence', b['defence']), ('Errors only', b['error'])]
    for i, (role, hx) in enumerate(sw):
        yy2 = sy + i * 62
        d.rounded_rectangle([rx, yy2, rx + 90, yy2 + 48], radius=8, fill=hx, outline=RULE, width=2)
        d.text((rx + 110, yy2 + 2), role, font=body(24, 'Bold'), fill=TEXT); d.text((rx + 110, yy2 + 28), hx, font=body(20), fill=MUTED)
    sy += len(sw) * 62 + 20
    facts = [('Fonts', f'{disp} / {v2.get("body_font", "Inter")}'), ('Scoreboard', v2.get('scoreboard', 'block')),
             ('Crest', f'{v2.get("crest_shape", "circle")} (generated)' if not b.get('logo') else 'authorised logo'),
             ('Floor', v2.get('floor', 'maple')), ('Guest code', v2.get('rival', 'GST') + ' (neutral, fictional)')]
    for k, v in facts:
        d.text((rx, sy), k, font=body(22, 'Bold'), fill=TEXT)
        for j, line in enumerate(wrap(d, v, body(22), rw - 170)):
            d.text((rx + 170, sy), line, font=body(22), fill=MUTED); sy += 30
        sy += 4
    sy += 22
    d.text((rx, sy), 'Brand QC (WCAG)', font=body(26, 'ExtraBold'), fill=TEXT); sy += 42
    for q in ob.derive_qc(b):
        mark = 'PASS' if q['pass'] else 'FAIL'
        d.text((rx, sy), q['check'].replace('_', ' ').replace(' (large)', ''), font=body(20), fill=TEXT)
        d.text((rx + rw, sy), f'{q["value"]:.2f} / {q["min"]}  {mark}', font=body(20, 'Bold'), fill='#2E7D4F' if q['pass'] else '#B8322A', anchor='ra'); sy += 30
    # ---- footer disclaimer
    fy = H - 175
    assert max(yy, sy) < fy - 10, f'layout overflow: content ends at {max(yy, sy)}, footer at {fy}'
    d.line([M, fy, W - M, fy], fill=RULE, width=2)
    disc = (f'Concept identity, not a real {kind}. "{b["name"]}" is an invented name with a generated crest, made only to show the '
            f'E2A Client Studio. It is not an E2A client and implies no endorsement or relationship. No prices are included.'
            if b.get('is_demo', True) else 'Prepared for review by the named client only. Name and logo used with written permission.')
    for j, line in enumerate(wrap(d, disc, body(22), W - 2 * M)):
        d.text((M, fy + 24 + j * 30), line, font=body(22), fill=MUTED)
    d.text((M, H - 60), 'E2A Basketball · Client Studio demo sheet', font=body(20, 'SemiBold'), fill=MUTED)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    im.save(a.out + '.jpg', quality=90); im.save(a.out + '.pdf', resolution=200)
    print(a.out + '.jpg', a.out + '.pdf', im.size)

if __name__ == '__main__':
    main()
