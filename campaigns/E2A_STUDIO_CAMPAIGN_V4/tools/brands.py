"""E2A Studio V4 concept identities: NORTHGATE BASKETBALL CLUB (red / charcoal / off-white) and VERTEX PERFORMANCE
(lime / charcoal / white). Fictional, designed from scratch for the campaign (labelled CONCEPT DESIGN wherever shown)."""
import os
OUT = '/home/user/e2a-tiktok-media/template/public/studio4/brands'
RED, RED_D, CH, OFF = '#C8102E', '#8E0B20', '#151517', '#F3EEE4'
LIME, GR, WH = '#C6FF3D', '#17181B', '#FFFFFF'
BSD = "font-family:'Big Shoulders Display';font-weight:900"
ANT = "font-family:'Antonio';font-weight:700"
KI = "font-family:'Kanit';font-weight:800;font-style:italic"
K6 = "font-family:'Kanit';font-weight:600"
def svg(w, h, body): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{body}</svg>'
SH = 'M110 70 H690 V500 C690 700 560 820 400 890 C240 820 110 700 110 500 Z'
SH_IN = 'M134 94 H666 V498 C666 684 546 796 400 862 C254 796 134 684 134 498 Z'
def star(cx, cy, r, ri, fill):
    import math
    pts = []
    for i in range(8):
        a = -math.pi / 2 + i * math.pi / 4; rr = r if i % 2 == 0 else ri
        pts.append(f'{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}')
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'
def gate(c_wall, c_line, x0=400, y0=0, s=1.0):
    # twin towers with battlements, curtain wall, round-arched doorway with a portcullis
    def R(x, y, w, h, f): return f'<rect x="{x0 + (x - 400) * s:.1f}" y="{y0 + y * s:.1f}" width="{w * s:.1f}" height="{h * s:.1f}" fill="{f}"/>'
    g = ''
    for tx in (232, 468):
        g += R(tx, 300, 100, 290, c_wall)
        for k in range(3): g += R(tx + k * 38, 272, 24, 30, c_wall)
        g += R(tx + 38, 360, 24, 52, c_line)  # arrow slit
    g += R(332, 380, 136, 210, c_wall)
    for k in range(3): g += R(338 + k * 46, 356, 32, 26, c_wall)
    # doorway (arch) cut in off-white then portcullis bars in wall colour
    ax, ay, aw = x0, y0 + 470 * s, 46 * s
    g += f'<path d="M{ax - aw:.1f} {y0 + 590 * s:.1f} V{ay:.1f} A{aw:.1f} {aw:.1f} 0 0 1 {ax + aw:.1f} {ay:.1f} V{y0 + 590 * s:.1f} Z" fill="{c_line}"/>'
    for k in range(-2, 3): g += f'<rect x="{ax + k * 17 * s - 3 * s:.1f}" y="{ay - aw + 8 * s:.1f}" width="{6 * s:.1f}" height="{(590 - 470 + 46 - 8) * s:.1f}" fill="{c_wall}"/>'
    for k in range(3): g += f'<rect x="{ax - aw:.1f}" y="{ay - 10 * s + k * 34 * s:.1f}" width="{2 * aw:.1f}" height="{5 * s:.1f}" fill="{c_wall}"/>'
    return g
def crest(mono=False):
    red, ch, off = (OFF, CH, OFF) if mono else (RED, CH, OFF)
    if mono: field, wall, line, band, txt = CH, OFF, CH, CH, OFF
    else: field, wall, line, band, txt = RED, CH, OFF, CH, OFF
    b = f'<path d="{SH}" fill="{CH}"/>'
    b += f'<clipPath id="cl"><path d="{SH_IN}"/></clipPath><g clip-path="url(#cl)">'
    b += f'<rect x="0" y="0" width="800" height="900" fill="{field}"/>'
    if not mono: b += f'<path d="M134 94 L400 94 L134 380 Z" fill="{RED_D}" opacity="0.55"/>'  # quiet diagonal tone
    b += f'<rect x="0" y="618" width="800" height="300" fill="{band}"/>'
    b += f'<rect x="0" y="606" width="800" height="12" fill="{off}"/></g>'
    b += f'<path d="{SH_IN}" fill="none" stroke="{off}" stroke-width="6"/>'
    b += gate(wall, line, 400, 0, 1.0)
    b += star(400, 192, 62, 16, off)
    b += f'<text x="400" y="732" text-anchor="middle" style="{BSD};font-size:90px;letter-spacing:5px" fill="{txt}">NORTHGATE</text>'
    b += f'<text x="400" y="790" text-anchor="middle" style="{ANT};font-size:34px;letter-spacing:14px" fill="{txt}" opacity="0.85">BC</text>'
    return svg(800, 920, b)
def icon(mono=False):
    bg, wall, line, st = (CH, OFF, CH, OFF) if mono else (RED, CH, OFF, OFF)
    b = f'<rect x="20" y="20" width="760" height="760" rx="120" fill="{bg}"/>'
    b += f'<rect x="44" y="44" width="712" height="712" rx="100" fill="none" stroke="{OFF}" stroke-width="6" opacity="0.8"/>'
    b += gate(wall, line, 400, 60, 1.0) + star(400, 250, 58, 15, st)
    return svg(800, 800, b)
def monogram():
    b = f'<rect width="600" height="600" fill="none"/>'
    b += f'<rect x="110" y="40" width="380" height="520" rx="26" fill="{CH}"/>'
    b += f'<text x="300" y="470" text-anchor="middle" style="{BSD};font-size:400px" fill="{RED}">N</text>'
    b += star(300, 104, 44, 11, OFF)
    b += f'<rect x="170" y="500" width="260" height="10" fill="{OFF}"/>'
    return svg(600, 600, b)
def wordmark(light=False):
    t, r = (OFF, RED) if light else (CH, RED)
    b = f'<text x="40" y="190" style="{BSD};font-size:210px;letter-spacing:4px" fill="{t}">NORTHGATE</text>'
    b += f'<rect x="44" y="222" width="120" height="12" fill="{r}"/>'
    b += f'<text x="186" y="238" style="{ANT};font-size:40px;letter-spacing:22px" fill="{t}">BASKETBALL CLUB</text>'
    return svg(1100, 280, b)
def v_mark(mono=False):
    a, w = (WH, WH) if mono else (LIME, WH)
    # three stacked chevrons climbing to an apex: the lime one is the peak (performance curve)
    b = f'<rect x="20" y="20" width="760" height="760" rx="40" fill="{GR}"/>'
    def chev(y, th, col, half=230):
        return f'<path d="M{400 - half} {y + half * 0.62:.0f} L400 {y} L{400 + half} {y + half * 0.62:.0f} L{400 + half} {y + half * 0.62 + th:.0f} L400 {y + th} L{400 - half} {y + half * 0.62 + th:.0f} Z" fill="{col}"/>'
    b += chev(170, 74, a, 250) + chev(330, 58, w, 210) + chev(468, 44, w, 170)
    b += f'<rect x="230" y="640" width="340" height="16" fill="{w}" opacity="0.9"/>'
    return svg(800, 800, b)
def v_word(light=True):
    t = WH if light else GR
    b = f'<text x="30" y="180" style="{KI};font-size:190px;letter-spacing:2px" fill="{t}">VERTEX</text>'
    b += f'<polygon points="40,212 470,212 458,232 28,232" fill="{LIME}"/>'
    b += f'<text x="36" y="300" style="{K6};font-size:58px;letter-spacing:27px" fill="{t}">PERFORMANCE</text>'
    return svg(860, 330, b)
files = {'northgate_crest': (crest(), 800, 920), 'northgate_crest_mono': (crest(True), 800, 920), 'northgate_icon': (icon(), 800, 800),
         'northgate_icon_mono': (icon(True), 800, 800), 'northgate_monogram': (monogram(), 600, 600), 'northgate_wordmark': (wordmark(), 1100, 280),
         'northgate_wordmark_light': (wordmark(True), 1100, 280), 'vertexp_mark': (v_mark(), 800, 800), 'vertexp_mark_mono': (v_mark(True), 800, 800),
         'vertexp_wordmark_light': (v_word(True), 860, 330), 'vertexp_wordmark_dark': (v_word(False), 860, 330)}
args = []
for k, (s, w, h) in files.items():
    open(f'{OUT}/{k}.svg', 'w').write(s); args.append(f'{OUT}/{k}.svg:{OUT}/{k}.png:{w}:{h}')
print(' '.join(args))
