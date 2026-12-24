#!/usr/bin/env python3
"""E2A Innovation Lab S2 (formatsfix): layout, label placement and TEXT-COLLISION / SAFE-AREA check for FormatReel
(template/src/lab/formats/FormatReel.tsx). Python is the single source of truth: the builder writes props['layout'] and an
`lp` offset (board px) on every labelled overlay; the renderer only obeys them. The same geometry model is used to
validate the episode, so a pill covering a player, two pills on top of each other, a caption running into the reel UI or a
label clipped by the board edge fail the build (check_rules -> text_collisions).

Geometry mirrors FormatReel.tsx (keep in sync):
  board px  bx = (x + 7.5) / 15 * 1080, by = y * 72  (Board.toPx, size 1080)
  screen    sx = layout.left + bx * scale, sy = layout.top + by * scale
  Pill      w = len * size * 0.66 + 28, h = size * 1.35, box y in [y - 0.95 size, y + 0.4 size], cx clamped to the board width,
            y clamped inside the visible board height (ymax * 72)
"""
import math
import re

W, H = 1080, 1920
BOARD_TOP = 400
PXM = 72
CONTENT_BOTTOM = 1480          # IG / TikTok reel UI (caption, buttons) starts ~1500
REEL_UI_TOP = 1500
CAP = {'left': 80, 'right': W - 80, 'size': 46, 'lh': 46 * 1.22, 'cpl': 38}   # E2A minimal white subtitle, chars per line
LT_H = 220                     # SportsLowerThird (kicker + 84 px title + rule) height
MARKER_R = 0.42 * PXM + 2      # Board player marker radius (+ stroke)
STEP = 2                       # check every 2 frames


# ------------------------------------------------------------------------------------------------ layout
def layout_of(p):
    """board scale/height + text rows. The board grows (shows more court) until the text stack under it ends at
    CONTENT_BOTTOM, so there is no dead navy band between the court and the reel UI."""
    cards = bool(p.get('cards'))
    scale = 0.84 if cards else 0.9                    # never edge-to-edge
    below_cap = (22 + 3 * 78 + 2 * 10 + 16 if cards else 40) + 2 * CAP['lh']
    below_lt = 24 + LT_H if p.get('lowerThirds') else 0
    h_view = p['view']['ymax'] * PXM * scale
    h_fill = min(14 * PXM * scale, CONTENT_BOTTOM - BOARD_TOP - max(below_cap, below_lt))
    h = round(max(h_view, h_fill), 1)
    bottom = BOARD_TOP + h
    cards_top = bottom + 22
    return {'scale': scale, 'h': h, 'ymax': round(h / (PXM * scale), 3), 'left': round((W - W * scale) / 2, 2), 'top': BOARD_TOP,
            'bottom': round(bottom, 1), 'cardsTop': round(cards_top, 1),
            'captionTop': round(cards_top + 3 * 78 + 2 * 10 + 16 if cards else bottom + 40, 1)}


def caption_lines(text):
    per, lines, cur = CAP['cpl'], 1, 0
    for w in text.split():
        if cur and cur + 1 + len(w) > per:
            lines, cur = lines + 1, len(w)
        else:
            cur += (1 if cur else 0) + len(w)
    return lines


def title_size(text, width):
    """FormatReel fitSize (Anton, 0.47 em per char)"""
    return max(52, min(96, math.floor(width / (0.47 * max(4, len(text))))))


# ------------------------------------------------------------------------------------------------ rect helpers
def inter(a, b):
    """overlap area of two rects (x0, y0, x1, y1)"""
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def to_screen(L, r):
    s = L['scale']
    return (L['left'] + r[0] * s, L['top'] + r[1] * s, L['left'] + r[2] * s, L['top'] + r[3] * s)


def bpx(x, y):
    return ((x + 7.5) / 15 * W, y * PXM)


def pill_rect(x, y, text, size, L, lp=(0, 0)):
    """-> (rect in board px, clamped_y?)  (mirrors FormatReel Pill)"""
    w = len(text) * size * 0.66 + 28
    x, y = x + lp[0], y + lp[1]
    cx = max(w / 2 + 6, min(W - w / 2 - 6, x))
    hb = L['ymax'] * PXM
    lo, hi = 0.95 * size + 6, hb - 0.4 * size - 6
    cy = max(lo, min(hi, y))
    return (cx - w / 2, cy - 0.95 * size, cx + w / 2, cy + 0.4 * size), abs(cy - y) > 0.5


# ------------------------------------------------------------------------------------------------ time model
def frame_at(frames, t):
    i = int(round(t * 30))
    i = max(0, min(len(frames) - 1, i))
    f = frames[i]
    if abs(f['t'] - t) > 0.02:                     # not a 30 Hz dump: fall back to a search
        f = min(frames, key=lambda q: abs(q['t'] - t))
    return f


def active_plate(plates, t):
    for p in plates:
        if p['start'] <= t < p['end']:
            return p
    return plates[-1] if plates and t >= plates[-1]['end'] else (plates[0] if plates else None)


def plate_time(p, t):
    k = max(0.0, min(1.0, (t - p['start']) / max(1e-6, p['end'] - p['start'])))
    return p['t0'] + (p['t1'] - p['t0']) * k


def scopes(p):
    """[(name, plates, overlays, [(local t, absolute t)...])] : the main timeline + the two compare clips"""
    fps = p.get('fps', 30)
    D = p['duration']
    cmp_ = p.get('compare')
    ts = [k / fps for k in range(0, int(D * fps), STEP)]
    main = [(t, t) for t in ts if not (cmp_ and cmp_['start'] <= t < cmp_['end'])]
    out = [('main', p['plates'], p['overlays'], main)]
    if cmp_:
        c0, sw = cmp_['start'], cmp_['switchAt']
        tb = sw + cmp_['hold'] + cmp_['rewind']
        wl = [(tl, c0 + tl) for tl in (k / fps for k in range(0, int(sw * fps), STEP))]
        rl_end = cmp_['end'] - c0 - tb
        rl = [(tl, c0 + tb + tl) for tl in (k / fps for k in range(0, int(rl_end * fps), STEP))]
        out += [('wrong', cmp_['wrong']['plates'], cmp_['wrong']['overlays'], wl), ('right', cmp_['right']['plates'], cmp_['right']['overlays'], rl)]
    return out


def positions(p, plates, t, frames_of):
    pl = active_plate(plates, t)
    if not pl:
        return {}
    fr = frames_of(pl['play'])
    pt = max(0.0, min(p['plays'][pl['play']]['duration'], plate_time(pl, t)))
    f = frame_at(fr, pt)
    return {k: bpx(v[0], v[1]) for k, v in f['P'].items()}


def pill_of(o, t, P, L):
    """the label pill of an overlay at local time t: (rect board px, clamped, text) or None"""
    lp = tuple(o.get('lp') or (0, 0))
    s = PXM
    if o['k'] == 'ring' and o.get('label') and o.get('who') in P:
        x, y = P[o['who']]
        r, c = pill_rect(x, y - 1.05 * s, o['label'], 34, L, lp)
        return r, c, o['label']
    if o['k'] == 'lane' and isinstance(o.get('to'), str) and o.get('from') in P and o['to'] in P and t >= o['start'] + 0.45:
        a, b = P[o['from']], P[o['to']]
        txt = 'LANE OPEN' if o.get('status') == 'open' else 'LANE CLOSED'
        r, c = pill_rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.7 * s, txt, 30, L, lp)
        return r, c, txt
    if o['k'] == 'tape' and o.get('a') in P and o.get('b') in P:
        a, b = P[o['a']], P[o['b']]
        m = math.hypot(b[0] - a[0], b[1] - a[1]) / s
        txt = f"{(o['label'] + ' ') if o.get('label') else ''}{m:.1f} M"
        r, c = pill_rect((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.45 * s, txt, 28, L, lp)
        return r, c, txt
    if o['k'] == 'arrow' and o.get('label') and o.get('who') in P and isinstance(o.get('to'), (list, tuple)):
        a = P[o['who']]
        tg = bpx(*o['to'])
        Ln = math.hypot(tg[0] - a[0], tg[1] - a[1])
        ang = math.atan2(tg[1] - a[1], tg[0] - a[0])
        ln = max(0.0, Ln - 1.0 * s)
        e = (a[0] + math.cos(ang) * ln, a[1] + math.sin(ang) * ln)
        r, c = pill_rect((a[0] + e[0]) / 2 + 0.9 * s, (a[1] + e[1]) / 2, o['label'], 30, L, lp)
        return r, c, o['label']
    return None


def screen_texts(p, L, t):
    """screen-space text boxes visible at absolute time t: [(name, rect)]"""
    out = []
    inw = lambda w: w['start'] <= t < w['end']
    for c in p['captions']:
        if inw(c):
            out.append((f"caption '{c['text'][:24]}'", (CAP['left'], L['captionTop'], CAP['right'], L['captionTop'] + caption_lines(c['text']) * CAP['lh'])))
    for c in p.get('cards', []):
        if inw(c):
            out.append(('cards', (90, L['cardsTop'], 930, L['cardsTop'] + 3 * 88 - 10)))
    ask = any(c['start'] <= t < c['start'] + c['n'] for c in p.get('countdown', []))
    for s in p['titles']:
        if inw(s):
            width = 720 if ask else 870
            size = title_size(s['text'], width)
            lines = max(1, math.ceil(len(s['text']) * 0.47 * size / width))
            out.append((f"title '{s['text'][:20]}'", (60, 222, 60 + width, 222 + (36 if s.get('kicker') else 0) + lines * size * 1.02)))
    for l in p.get('lowerThirds', []):
        if inw(l):
            out.append(('lower third', (60, L['bottom'] + 24, 930, L['bottom'] + 24 + LT_H)))
    return out


# ------------------------------------------------------------------------------------------------ placement
def _cands(w, s=PXM):
    side = w / 2 + 0.75 * s
    out = [(0, 0), (0, -0.5 * s), (0, 2.1 * s), (side, 1.05 * s), (-side, 1.05 * s), (side, 0), (-side, 0), (0, 3.0 * s), (0, -1.1 * s)]
    out += [(side, 2.1 * s), (-side, 2.1 * s), (side, -0.8 * s), (-side, -0.8 * s), (0, 4.0 * s), (side * 1.6, 1.05 * s), (-side * 1.6, 1.05 * s)]
    return out


def _cost(rect, clamped, P, placed, texts_s, L):
    c = 0.0
    for q in P.values():
        c += inter(rect, (q[0] - MARKER_R, q[1] - MARKER_R, q[0] + MARKER_R, q[1] + MARKER_R))
    for r in placed:
        c += inter(rect, r)
    rs = to_screen(L, rect)
    for _, r in texts_s:
        c += inter(rs, r) * 2
    if clamped:
        c += 400
    return c


def place_labels(p, frames_of, rounds=3):
    """choose an `lp` offset for every labelled overlay so its pill clears every player marker, every other pill and the screen
    text, over its whole window (coordinate descent: each overlay re-placed against the current placement of all the others,
    `rounds` passes). Deterministic (fixed candidate order, ties -> the earlier candidate, i.e. the default position)."""
    L = p['layout']
    for name, plates, ovs, samples in scopes(p):
        cache = {}

        def P_at(tl):
            if tl not in cache:
                cache[tl] = positions(p, plates, tl, frames_of)
            return cache[tl]

        items = []
        for o in sorted(ovs, key=lambda o: o['start']):
            win = [(tl, ta) for tl, ta in samples if o['start'] <= tl < o['end']]
            probe = next((pr for pr in (pill_of({**o, 'lp': (0, 0)}, tl, P_at(tl), L) for tl, _ in win) if pr), None)
            if probe:
                o['lp'] = [0, 0]
                items.append((o, win, probe[0][2] - probe[0][0]))

        def rects(o, win, lp):
            out = {}
            for tl, _ in win:
                pr = pill_of({**o, 'lp': lp}, tl, P_at(tl), L)
                if pr:
                    out[tl] = pr
            return out

        cur = {id(o): rects(o, win, (0, 0)) for o, win, _ in items}
        for _ in range(rounds):
            changed = False
            for o, win, w in items:
                best = None
                for cand in _cands(w):
                    rr = rects(o, win, cand)
                    cost = 0.0
                    for tl, ta in win:
                        if tl not in rr:
                            continue
                        others = [cur[id(o2)][tl][0] for o2, _, _ in items if o2 is not o and tl in cur[id(o2)]]
                        cost += _cost(rr[tl][0], rr[tl][1], P_at(tl), others, screen_texts(p, L, ta), L)
                    if best is None or cost < best[0] - 1e-6:
                        best = (cost, cand, rr)
                lp = [round(best[1][0], 1), round(best[1][1], 1)]
                if lp != o['lp']:
                    changed = True
                o['lp'] = lp
                cur[id(o)] = best[2]
            if not changed:
                break
    return p


# ------------------------------------------------------------------------------------------------ the check
def text_collisions(p, frames_of, tol=4.0):
    """-> list of error strings (empty = OK). Checked every 2 frames on the main timeline and inside both compare clips."""
    L = p.get('layout') or layout_of(p)
    errs = {}

    class _E:
        def add(self, m):
            k = re.sub(r' at t=[0-9.]+', '', m)
            k = re.sub(r'\d+\.\d M', 'x.x M', k)
            errs.setdefault(k, m)
    E = _E()
    for name, plates, ovs, samples in scopes(p):
        for tl, ta in samples:
            P = positions(p, plates, tl, frames_of)
            pills = []
            for o in ovs:
                if o['start'] <= tl < o['end']:
                    pr = pill_of(o, tl, P, L)
                    if pr:
                        pills.append((o, pr))
            texts = screen_texts(p, L, ta)
            for i, (o, (r, clamped, txt)) in enumerate(pills):
                if clamped:
                    E.add(f'[{name}] LABEL "{txt}" clipped by the board edge (pushed back inside)')
                for pid, q in P.items():
                    if inter(r, (q[0] - MARKER_R, q[1] - MARKER_R, q[0] + MARKER_R, q[1] + MARKER_R)) > tol * tol:
                        E.add(f'[{name}] LABEL "{txt}" covers player {pid} at t={ta:.2f}')
                        break
                for o2, (r2, _, txt2) in pills[i + 1:]:
                    if inter(r, r2) > tol * tol:
                        E.add(f'[{name}] LABELS "{txt}" and "{txt2}" overlap at t={ta:.2f}')
                rs = to_screen(L, r)
                for tn, tr in texts:
                    if inter(rs, tr) > tol * tol:
                        E.add(f'[{name}] LABEL "{txt}" overlaps the {tn} at t={ta:.2f}')
            for i, (n1, r1) in enumerate(texts):
                if r1[0] < 0 or r1[2] > W or r1[1] < 0:
                    E.add(f'TEXT {n1} outside the frame at t={ta:.2f}')
                if n1.startswith('caption') and r1[3] > REEL_UI_TOP:
                    E.add(f'TEXT {n1} runs into the reel UI (bottom {r1[3]:.0f} > {REEL_UI_TOP})')
                if n1.startswith('title') and r1[3] > L['top'] - 4:
                    E.add(f'TEXT {n1} wraps into the board')
                for n2, r2 in texts[i + 1:]:
                    if inter(r1, r2) > tol * tol:
                        E.add(f'TEXT {n1} overlaps {n2} at t={ta:.2f}')
    # dead band: the text stack must reach the reel UI zone (no big empty navy band between the court and the UI)
    stack = max([L['bottom']] + [L['captionTop'] + CAP['lh'] for _ in p['captions'][:1]])
    if REEL_UI_TOP - stack > 260:
        E.add(f'EMPTY BAND {REEL_UI_TOP - stack:.0f} px between the content and the reel UI')
    return sorted(errs.values())
