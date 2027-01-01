"""E2A Graphics Engine V3 · SMART TITLE PLACEMENT (owner brief 24 Dec, 2-3 Zone High Post V002).

Titles must never cover what the viewer has to read: the man with the ball, the players of the action, the ball and its flight, the basket (board,
ring, net), the tactical painters on the floor, the subtitles, the E2A logo, other titles. The cameras move, so "always higher" is not a rule: this
tool looks at every frame of the time a title is on the air, through the camera of that shot, and chooses ONE place and ONE size for the whole
window (a title never wanders or breathes inside its shot).

    python3 tools/gev2/pieces/placement.py edit.json out.json [--report report.json] [--map frames.jpg]

Layers of type `headline` or `chips` that carry `auto` are placed; all others are protected as they are. `auto`:
    {"size": 84, "min": 52,                 px of the format (1080 x 1920): the largest size that is wanted and the smallest that is still read on a phone
     "prefer": "top" | "bottom" | [y px],    where to look first (default top); "align": ["left", "center", "right"] (order of preference)
     "protect": ["O5", "X5"] | "all",       which players count (default all that are in the picture)
     "min_dur": 0.7,                        it may be shown shorter (from its start) when the end of its window has no room
     "fallback": {"lines": ["01 · *shoot*"], "size": 56, "min": 40},   a compact label when the full title has no room
     "pad": 14}                              px of air around every protected thing
When nothing fits, the solutions are tried in the owner's order: 1 smaller, 2 tighter (the plate's margins go), 3 another free place, 4 shorter on the
air, 5 the compact label, 6 off the air (the layer is removed and the report says so). The decisions are written into the layer (`x`, `y`, `size`,
`plate`, `t1`) and into the report; the edit stays a normal edit (the renderer knows nothing about this tool).

Geometry of the picture: scripts/gev2-cam.mts geo (players, ball, basket, floor painters per frame; src/gev2/cam/geo.ts).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'qc'))
from piece import TPL, Piece  # noqa: E402

W, H, CELL = 1080, 1920, 6
GW, GH = W // CELL, H // CELL
ANTON = json.load(open(os.path.join(TPL, 'src', 'gev2', 'edit', 'anton-outlines.json')))
SAFE = dict(x0=0.0667 * W, y0=0.12 * H, x1=W - 0.0667 * W, y1=H - 0.2 * H, xLow=W - 0.12 * W)       # edit/design.ts FORMATS.reel
SUB_SIZE, SUB_LINE = 50, 1.24                                                                       # edit/design.ts TYPE.sub, titles.tsx Subtitles


def real(s):
    """width of an Anton line in font sizes: the same numbers as edit/reel.tsx real()"""
    x = s.upper()
    w = sum(ANTON['g'].get(ch, [0.21 * ANTON['em']])[0] + ANTON['k'].get(x[i:i + 2], 0) for i, ch in enumerate(x))
    return w / ANTON['em'] + 0.004 * len(x)


def plain(s):
    return s.replace('*', '')


def headline_box(lines, size, plate=True):
    """edit/reel.tsx headlineBox()"""
    pad, pad_y = (size * 0.3, size * 0.2) if plate else (0, 0)
    w = max(real(plain(l)) for l in lines) * size + 2 * pad
    h = len(lines) * size + (len(lines) - 1) * size * (0.12 if plate else 0.05) + 2 * pad_y
    return w, h


def chips_box(items, size):
    """edit/reel.tsx chipsBox()"""
    gap = size * 0.35
    ws = [real(q['n']) * size + size * 0.5 + real(q['word']) * size + size * 0.6 for q in items]
    return sum(ws) + gap * (len(items) - 1), size * 1.5


def box_of(layer, size, plate=True):
    a = layer['args']
    if layer['type'] == 'chips':
        return chips_box(a['items'], size)
    return headline_box(a['lines'], size, plate)


def rects_of(layer, size, plate=True):
    """what really covers the picture, relative to the top left corner: the whole plate, or (no plate) one rectangle per line, as long as that line"""
    w, h = box_of(layer, size, plate)
    if plate or layer['type'] == 'chips':
        return [(0, 0, w, h)]
    return [(0, i * size * 1.05, real(plain(l)) * size + size * 0.1, i * size * 1.05 + size) for i, l in enumerate(layer['args']['lines'])]


def fixed_boxes(layer, t):
    """px boxes of a layer that is not placed by this tool, at second t of the piece (what it covers, generously)"""
    a, ty = layer.get('args') or {}, layer['type']
    out = []
    if ty == 'subtitles':
        q = next((c for c in a.get('cues', []) if c['t0'] <= t < c['t1']), None)
        if q:
            n = q['text'].count('\n') + 1
            y = a['y'] * H if 'y' in a else SAFE['y1'] - 120
            wide = max(len(l) for l in q['text'].split('\n')) * SUB_SIZE * 0.52
            cx = (SAFE['x0'] + SAFE['xLow']) / 2
            out.append((cx - wide / 2, y - n * SUB_SIZE * SUB_LINE / 2, cx + wide / 2, y + n * SUB_SIZE * SUB_LINE / 2))
    elif ty == 'tracker':
        z, ww = a.get('scale', 1), (SAFE['x1'] - SAFE['x0']) * a.get('w', 1)
        x0 = (W - ww) / 2 if a.get('align') == 'center' else SAFE['x0']
        y = a.get('y', 0.118) * H
        out.append((x0, y, x0 + ww, y + 92 * z))
    elif ty == 'mark':
        lw = a.get('w', 0.2) * W
        cy = a.get('y', 0.8) * H
        out.append(((W - lw) / 2, cy - lw * 0.5, (W + lw) / 2, cy + lw * 0.5 + (90 if a.get('line') else 0)))
        if a.get('line'):
            ww = real(plain(a['line'])) * a.get('size', 46)
            out.append(((W - ww) / 2, cy, (W + ww) / 2, cy + lw * 0.5 + 22 + a.get('size', 46)))
    elif ty in ('reactionClock', 'backCount', 'numbers'):                 # edit/transition.tsx: a corner box under the title band (right edge by default)
        ww, hh = 460, 160
        x0 = a['x'] * W if 'x' in a else SAFE['x1'] - ww
        y0 = a['y'] * H if 'y' in a else SAFE['y0'] + 6
        out.append((x0, y0, x0 + ww, y0 + hh))
    elif ty == 'ruleCard':                                                    # edit/transition.tsx: title, thread, lines and source from the top of the frame
        y0 = a['y'] * H if 'y' in a else SAFE['y0'] + 40
        out.append((SAFE['x0'], y0, SAFE['x1'], y0 + 96 + 40 + 70 * len(a.get('lines', [])) + 60))
    elif ty in ('headline', 'chips') and 'x' in a and 'y' in a:
        out += [(a['x'] + r[0], a['y'] + r[1], a['x'] + r[2], a['y'] + r[3]) for r in rects_of(layer, a['size'], a.get('plate', True))]
    return out


class Picture:
    """what must stay visible, frame by frame, as boxes in px"""

    def __init__(self, edit_path):
        self.piece = Piece(edit_path)
        self.geo = self.piece.geo
        self.fps = self.piece.fps

    def boxes(self, t, protect='all', pad=14):
        sh, clip = self.piece.shot_at(t)
        g = self.geo[sh.i]
        if g.get('still') or not g['frames']:
            return [], sh.i
        f = g['frames'][min(len(g['frames']) - 1, max(0, int(round(clip * g['fps']))))]
        out = []
        for pid, b in f['players'].items():
            if b is None or (protect != 'all' and pid not in protect):
                continue
            if b[2] < 0 or b[0] > 1 or b[3] < 0 or b[1] > 1:
                continue
            out.append(('player ' + pid, b[0] * W - pad, b[1] * H - pad, b[2] * W + pad, b[3] * H + pad))
        if f.get('ball'):
            x, y, r = f['ball'][0] * W, f['ball'][1] * H, max(f['ball'][2] * H, 14)
            out.append(('ball', x - r - pad * 1.5, y - r - pad * 1.5, x + r + pad * 1.5, y + r + pad * 1.5))
        if f.get('rim'):
            b = f['rim']
            out.append(('basket', b[0] * W - pad, b[1] * H - pad, b[2] * W + pad, b[3] * H + pad))
        for p in f.get('paint', []):
            out.append(('painter ' + p[1], p[2] * W - pad / 2, p[3] * H - pad / 2, p[4] * W + pad / 2, p[5] * H + pad / 2))
        return out, sh.i


def mask_of(boxes):
    m = np.zeros((GH, GW), bool)
    for b in boxes:
        x0, y0, x1, y1 = (int(np.floor(max(0, b[-4]) / CELL)), int(np.floor(max(0, b[-3]) / CELL)), int(np.ceil(min(W, b[-2]) / CELL)), int(np.ceil(min(H, b[-1]) / CELL)))
        if x1 > x0 and y1 > y0:
            m[y0:y1, x0:x1] = True
    return m


def fits(mask, x, y, w, h, rects=None):
    for r in rects or [(0, 0, w, h)]:
        x0, y0, x1, y1 = int((x + r[0]) // CELL), int((y + r[1]) // CELL), int(np.ceil((x + r[2]) / CELL)), int(np.ceil((y + r[3]) / CELL))
        if x0 < 0 or y0 < 0 or x1 > GW or y1 > GH or mask[y0:y1, x0:x1].any():
            return False
    return True


def candidates(w, h, prefer, aligns):
    """places in order of preference: rows from the preferred height outwards, then the alignments"""
    top, bot = SAFE['y0'], SAFE['y1'] - h
    if bot < top:
        return
    want = top if prefer == 'top' else bot if prefer == 'bottom' else float(prefer)
    ys = sorted(np.arange(top, bot + 1, CELL), key=lambda y: (abs(y - want), y))
    for y in ys:
        right = SAFE['xLow'] if y + h > H / 2 else SAFE['x1']          # the apps' buttons sit on the right of the lower half
        xs = {'left': SAFE['x0'], 'center': (W - w) / 2, 'right': right - w}
        for a in aligns:
            x = xs[a]
            if x >= SAFE['x0'] - 1 and x + w <= right + 1:
                yield float(x), float(y), a


def ui_right(e):
    """opt-in (ZB-16): edit key `ui` {"right": 0.15} = the right share of the picture the app's buttons take (the brief keeps 15 % free, the default keeps 6.7 % above and 12 % below)"""
    r = (e.get('ui') or {}).get('right')
    if r:
        SAFE['x1'] = SAFE['xLow'] = min(SAFE['xLow'], W * (1 - r))


def place(edit_path, out_path, report_path=None):
    e = json.load(open(edit_path))
    ui_right(e)
    pic = Picture(edit_path)
    fps = pic.fps
    rep = []
    layers = e['layers']
    order = [i for i, l in enumerate(layers) if l.get('args', {}).get('auto')]
    drop = []
    for i in order:
        L = layers[i]
        a = L['args']
        A = a['auto']
        t0, t1 = L['t0'], L['t1']
        pad = A.get('pad', 14)
        protect = A.get('protect', 'all')
        aligns = A.get('align', ['left', 'center', 'right'])
        if isinstance(aligns, str):
            aligns = [aligns]
        frames = np.arange(int(round(t0 * fps)), int(round(t1 * fps)))
        masks, why_frames = [], []
        for fr in frames:
            t = (fr + 0.5) / fps
            bx, _ = pic.boxes(t, protect, pad)
            for j, other in enumerate(layers):
                if j == i or j in drop or not (other.get('t0', 0) <= t < other.get('t1', 1e9)):
                    continue
                if other.get('args', {}).get('auto') and j not in [o for o in order[:order.index(i)]]:
                    continue                                      # titles placed later protect themselves against this one
                bx += [('layer ' + other['type'],) + tuple(b) for b in fixed_boxes(other, t)]
            masks.append(mask_of(bx))
            why_frames.append(bx)
        masks = np.array(masks)

        def search(lines_layer, size, lo, plate, n):
            """largest size that fits the first n frames: steps 1-3 of the owner"""
            m = masks[:n].any(axis=0)
            for s in np.arange(size, lo - 0.1, -2):
                for pl in ([plate, False] if plate else [False]):               # 2: tighter = the plate's margins go
                    w, h = box_of(lines_layer, s, pl)
                    rc = rects_of(lines_layer, s, pl)
                    for x, y, al in candidates(w, h, A.get('prefer', 'top'), aligns):
                        if fits(m, x, y, w, h, rc):
                            return dict(x=round(x, 1), y=round(y, 1), size=float(s), plate=pl, align=al, w=round(w, 1), h=round(h, 1))
            return None

        plate = a.get('plate', True)
        n_all = len(frames)
        min_n = max(1, int(round(A.get('min_dur', 0.7) * fps)))
        got, how = search(L, A['size'], A.get('min', A['size'] * 0.6), plate, n_all), 'full window'
        if got is None:                                                  # 4: shorter on the air (from its start)
            for n in range(n_all - 3, min_n - 1, -3):
                got = search(L, A['size'], A.get('min', A['size'] * 0.6), plate, n)
                if got:
                    how = f'shortened to {n / fps:.2f} s'
                    L['t1'] = round(t0 + n / fps, 3)
                    break
        if got is None and A.get('fallback'):                            # 5: the compact label
            fb = A['fallback']
            L2 = {'type': L['type'], 'args': dict(a, lines=fb['lines'])}
            for n in range(n_all, min_n - 1, -3):
                got = search(L2, fb['size'], fb.get('min', fb['size'] * 0.7), plate, n)
                if got:
                    a['lines'] = fb['lines']
                    if 'at' in a:
                        a['at'] = a['at'][:len(fb['lines'])]
                    how = 'compact label' + ('' if n == n_all else f', shortened to {n / fps:.2f} s')
                    L['t1'] = round(t0 + n / fps, 3)
                    break
        if got is None:                                                  # 6: off the air
            drop.append(i)
            m = masks.any(axis=0)
            rep.append({'layer': i, 'lines': a.get('lines') or [q['word'] for q in a.get('items', [])], 't0': t0, 't1': t1, 'decision': 'REMOVED: no free room in this window', 'busy': round(float(m.mean()), 3)})
            continue
        a.update(x=got['x'], y=got['y'], size=got['size'], plate=got['plate'])
        a['align'] = 'left'
        # what it stays clear of (for the report): the nearest protected things
        rep.append({'layer': i, 'type': L['type'], 'lines': a.get('lines') or [q['word'] for q in a.get('items', [])], 't0': t0, 't1': L['t1'], 'decision': how,
                    'size_px': got['size'], 'wanted_px': A['size'], 'box_px': [got['x'], got['y'], round(got['x'] + got['w'], 1), round(got['y'] + got['h'], 1)],
                    'plate': got['plate'], 'frames_checked': int(min(n_all, int(round((L['t1'] - t0) * fps))))})
    e['layers'] = [l for j, l in enumerate(layers) if j not in drop]
    for l in e['layers']:
        l.get('args', {}).pop('auto', None)
    json.dump(e, open(out_path, 'w'))
    if report_path:
        json.dump(rep, open(report_path, 'w'), indent=1, ensure_ascii=False)
    return rep


def audit(edit_path, step=1):
    """after placement (or on any edit): every frame, every title box against every protected thing. Returns the conflicts."""
    e = json.load(open(edit_path))
    ui_right(e)
    pic = Picture(edit_path)
    fps = pic.fps
    out = []
    n = int(round(pic.piece.seconds * fps))
    for fr in range(0, n, step):
        t = (fr + 0.5) / fps
        bx, si = pic.boxes(t, 'all', 0)
        for j, L in enumerate(e['layers']):
            if L['type'] not in ('headline', 'chips') or not (L.get('t0', 0) <= t < L.get('t1', 1e9)):
                continue
            a = L['args']
            name = (a.get('lines') or [q['word'] for q in a.get('items', [])])[0]
            for r in rects_of(L, a['size'], a.get('plate', True)):
                tb = (a['x'] + r[0], a['y'] + r[1], a['x'] + r[2], a['y'] + r[3])
                for b in bx:
                    if b[1] < tb[2] and b[3] > tb[0] and b[2] < tb[3] and b[4] > tb[1]:
                        out.append({'t': round(t, 3), 'shot': si, 'title': name, 'covers': b[0], 'px': round(min(b[3], tb[2]) - max(b[1], tb[0])) * round(min(b[4], tb[3]) - max(b[2], tb[1]))})
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('edit')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--report')
    ap.add_argument('--audit', action='store_true', help='only check an edit: title boxes against players, ball, basket and painters, every frame')
    o = ap.parse_args()
    if o.audit:
        c = audit(o.edit)
        print(json.dumps({'conflicts': len(c), 'first': c[:20]}, ensure_ascii=False, indent=1))
        sys.exit(1 if c else 0)
    for r in place(o.edit, o.out, o.report):
        print(json.dumps(r, ensure_ascii=False))
