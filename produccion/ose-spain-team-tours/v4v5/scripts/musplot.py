import numpy as np, json, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
L = np.load('/tmp/ose4/analysis/music_L.npy'); fps = 100.0
bj = json.load(open('/tmp/ose4/analysis/music_beats.json'))
flux = np.concatenate([[0], np.maximum(0, np.diff(L, axis=0)).sum(1)])
low = np.concatenate([[0], np.maximum(0, np.diff(L[:, :8], axis=0)).sum(1)])
hi = np.concatenate([[0], np.maximum(0, np.diff(L[:, 24:], axis=0)).sum(1)])
en = np.exp(L).sum(1); endb = 10*np.log10(en+1e-9)
font = ImageFont.load_default()
rows = [(0, 12), (12, 24), (24, 36), (36, 48), (48, 52)]
W = 1800; RH = 260
im = Image.new('RGB', (W, RH*len(rows)), (12, 12, 16)); d = ImageDraw.Draw(im)
for r, (a, b) in enumerate(rows):
    y0 = r*RH; px = lambda t: int((t-a)/12*(W-40))+20
    for name, sig, col, base in [('full', flux, (120, 200, 255), 90), ('low', low, (255, 170, 60), 170), ('hi', hi, (160, 255, 160), 240)]:
        s = sig[int(a*fps):int(b*fps)]; s = s/(np.percentile(sig, 99.5)+1e-9)
        pts = [(px(a+i/fps), y0+base-min(1, v)*70) for i, v in enumerate(s)]
        d.line(pts, fill=col)
    e = endb[int(a*fps):int(b*fps)]; e = (e-endb.max()+40)/40
    d.line([(px(a+i/fps), y0+250-max(0, v)*60) for i, v in enumerate(e)], fill=(200, 80, 200))
    for k, t in enumerate(bj['beats']):
        if a <= t < b:
            isd = any(abs(t-dd) < 1e-3 for dd in bj['downbeats'])
            d.line([px(t), y0+5, px(t), y0+15 if not isd else y0+30], fill=(255, 255, 255) if isd else (110, 110, 110))
    for t in range(a, b+1):
        d.text((px(t), y0+2), str(t), fill=(200, 200, 200), font=font)
    for t, lab in [(6.0, 'drop'), (8.812, 'HIT'), (14.431, 'hitB2'), (23.859, 'B3'), (36.049, 'build'), (38.36, 'Cdown'), (45.27, 'riser'), (47.495, 'CLIMAX'), (33.917, 'need')]:
        if a <= t < b: d.line([px(t), y0+20, px(t), y0+255], fill=(255, 60, 60)); d.text((px(t)+2, y0+40), lab, fill=(255, 90, 90), font=font)
im.save('/tmp/ose4/analysis/music_map.png')
