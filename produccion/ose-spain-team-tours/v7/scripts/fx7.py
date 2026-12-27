"""V007 per-shot VFX: the V006 compositor (fx6/v6fx) on the V007 timeline. Only s3e changes (4 frames longer: the text now
fades out on the new cut at 13.233 s, after the complete word 'culture'); every other V006 effect shot is reused unchanged."""
import sys, os
sys.path.insert(0, '/tmp/ose6/scripts'); sys.path.insert(0, '/tmp/ose7/v7')
import fx6, tl7
fx6.SH = {s[0]: s for s in tl7.shots()}
fx6.P, fx6.OUT, fx6.SHEETS, fx6.MASKS = '/tmp/ose7/pic', '/tmp/ose7/pic7', '/tmp/ose7/fx', '/tmp/ose7/fx/masks'
V, T, WHITE, ORANGE = fx6.V, fx6.T, fx6.WHITE, fx6.ORANGE
def fx_s3e():
    sid = 's3e'; fr, times, a = fx6.shot(sid, fx6.P); m = fx6.masks(sid, fr)
    lines = [dict(text='BASKETBALL', size=150, weight=800, color=WHITE, times=[12.02], lh=0.92),
             dict(text='CULTURE', size=220, weight=800, color=ORANGE, times=[T('A02', 20)], lh=0.92)]
    layer, boxes = V.render_lines(lines); w, h = layer.shape[1] / 2 * 0.92, layer.shape[0] / 2 * 0.92
    x0, y0 = 540 - w / 2, 1000 - h; quad = [[x0, y0], [x0 + w, y0], [x0 + w, y0 + h], [x0, y0 + h]]
    Hs, st = V.track(fr, 16, [(0, 250), (1080, 250), (1080, 900), (0, 900)], m); print(sid, 'wall track', min(st), int(np.median(st)))
    end = fx6.SH[sid][2] / 30
    out, _ = V.composite(fr, m, Hs, layer, boxes, quad, times, dict(anim='rise', anim_dur=0.2, fade_out=[end - 0.143, end], soft=0.6, opacity=0.97))
    V.save(out, f'{fx6.OUT}/fx_{sid}.mp4'); fx6.sheet(out, sid)
import numpy as np
if __name__ == '__main__':
    for name in sys.argv[1:]: globals()[f'fx_{name}']()
