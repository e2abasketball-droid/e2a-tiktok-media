#!/usr/bin/env python3
"""EDL export for the Studio A versions (V5 §3): one row per real/3D video layer with source in/out, comp in/out,
position, scale, rotation, anchor, mask, crop, aspect, colour. Usage: edl.py V3_props V4_props V5_props OUTDIR"""
import csv, json, sys
G3 = 'contrast(1.03) saturate(1.03)'
def rows_v35(p, ver):
    out = []
    for i, s in enumerate(p['segs']):
        k, a, b = s['kind'], s['from'], s['to']
        base = dict(version=ver, id=f'{ver}-{i+1:02d}', kind=k, comp_in=a, comp_out=b, rotation=0, anchor='50% 50%', aspect='9:16 native 1080x1920', crop='none')
        if k in ('ig', 'hook'):
            out.append({**base, 'source': s['src'], 'src_in': s['at'], 'src_out': round(s['at'] + b - a, 3), 'position': '70,128 (card 940x1671)', 'scale': 0.8704,
                        'mask': 'rounded card r30', 'colour': G3, 'note': 'Reels card; V3 pushed in at 2.5 s, V5 does not (mask exit + clean cut)' if ver == 'V5' else 'card, push-in to full bleed 2.5-3.27 s'})
        elif k in ('full', 'reveal', 'vertex'):
            src_out = s['at'] + (b - a) - (s.get('freezeDur', 0) if 'freezeAt' in s else 0)
            out.append({**base, 'source': s['src'], 'src_in': s['at'], 'src_out': round(src_out, 3), 'position': '0,0', 'scale': 1.0,
                        'mask': s.get('trans', 'cut'), 'colour': G3, 'note': ('blur patches ' + json.dumps(s['blur'])) if s.get('blur') else ('freeze %.2f s' % s['freezeDur'] if 'freezeAt' in s else '')})
        elif k == 'wall':
            for j, t in enumerate(s['tiles']):
                out.append({**base, 'id': f'{ver}-{i+1:02d}{chr(97+j)}', 'source': t['src'], 'src_in': t['at'], 'src_out': round(t['at'] + b - a, 3), 'position': f"{(j%2)*540},{(j//2)*640}", 'scale': '1.0 in 540x640 tile (cover = centre crop of tile)', 'mask': 'tile', 'colour': 'none', 'note': 'proof wall'})
        elif k == 'transform':
            f = s['tf']
            for key, src, si, ci, co in [('w0', f['w0'], 0, a, a + f['p3At']), ('w2', f['w2'], f['wipeAt'], a + f['wipeAt'], a + f['p3At']), ('p3', f['p3'], f['p3Src'], a + f['p3At'], a + f['o2At']), ('o2', f['o2'], f['o2Src'], a + f['o2At'], b)]:
                out.append({**base, 'id': f'{ver}-{i+1:02d}{key}', 'source': src, 'src_in': si, 'src_out': round(si + co - ci, 3), 'comp_in': round(ci, 3), 'comp_out': round(co, 3), 'position': '0,0', 'scale': 1.0,
                            'mask': 'court-line wipe' if key == 'w2' else 'cut', 'colour': 'none (materials re-rendered)', 'note': '3D render, same play/camera/timing W0 vs W2'})
        elif k == 'cta':
            out.append({**base, 'source': 'graphics', 'note': 'CTA'})
    return out
def rows_v4(p):
    out = []
    for i, s in enumerate(p['segs']):
        srcs = [s['src']] if s.get('src') else []
        for l in s.get('layers', []): srcs.append(l['src'])
        for sh in s.get('shots', []): srcs.append(sh['src'])
        for t in s.get('tiles', []) + s.get('cards', []): srcs.append(t['src'])
        out.append(dict(version='V4', id=f'V4-{i+1:02d}', kind=s['kind'], comp_in=s['from'], comp_out=s['to'], source=' | '.join(srcs), src_in=s.get('at', ''), src_out='',
                        position='0,0', scale=json.dumps(s.get('move', 1.0)), rotation=0, anchor='50% 50%', mask=s.get('trans', 'cut'), crop='studio4/clips = crops of the 4K reel (e.g. 788x1400+1000+360)' if any('studio4/clips' in x for x in srcs) else 'none',
                        aspect='9:16', colour=s.get('grade', ''), note=''))
    return out
v3, v4, v5 = (json.load(open(x)) for x in sys.argv[1:4]); o = sys.argv[4]
allr = rows_v35(v3, 'V3') + rows_v4(v4) + rows_v35(v5, 'V5')
cols = ['version', 'id', 'kind', 'source', 'src_in', 'src_out', 'comp_in', 'comp_out', 'position', 'scale', 'rotation', 'anchor', 'mask', 'crop', 'aspect', 'colour', 'note']
with open(f'{o}/EDL_V3_V4_V5.csv', 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore'); w.writeheader(); [w.writerow(r) for r in allr]
json.dump(allr, open(f'{o}/EDL_V3_V4_V5.json', 'w'), indent=1, ensure_ascii=False)
print(len(allr), 'rows')
