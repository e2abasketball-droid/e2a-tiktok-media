#!/usr/bin/env python3
"""E2AL-041 V3 (Graphics Engine V3 remake, 25 Dec 2026): move two spacing spots that stand ON the 3-point line.

The V2 plays put the cutter's start (WING_R, |x| 5.55, y 5.35 -> 6.71 m from the rim, arc 6.75) and the corner spacer
(CORNER_R, |x| 6.65, y 1.4 -> corner line 6.60) with their feet on the line; the new engine draws the line and the feet
sharply, so it reads as a mistake (same issue as E2AL-017 / 042: corner spot 6.75 -> 6.95).

Re-running plays.py does not reproduce the V2 plays bit for bit (6 of 20 changed since V2), so the fix is applied to the
V2 props instead: every key of O2/O3 that sits on the old spot moves to the new spot (0.25 m behind the arc, 0.35 m
behind the corner line), and the first 0.6 s after the player leaves the spot blend the offset back to zero, so the
timing, the cut, the catch, the screens and the defence are unchanged. The ov3 openSpace drawn on the corner follows.

  python3 learn/episodes/E2AL-041/gev3_spots.py   (from template/) -> learn/episodes/E2AL-041/e2al041.gev3.props.json
"""
import json, math, os

D = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(D, 'e2al041.props.json')
OUT = os.path.join(D, 'e2al041.gev3.props.json')
BLEND = 0.6
# (player, old |x|, old y, new |x|, new y)
SPOTS = [('O2', 5.55, 5.35, 5.75, 5.50), ('O3', 6.65, 1.40, 6.95, 1.40)]
# spots a player ARRIVES at and holds to the end of the play (play, player, old |x|, old y, new |x|, new y):
# flow = the cutter refills the right corner after the drive and stands there 2.5 s
END_SPOTS = [('flow', 'O2', 6.65, 1.60, 6.95, 1.60)]


def shift_end(track, ox, oy, nx, ny):
    """the hold at the END of the track on (+-ox, oy) -> (+-nx, ny); the BLEND s before the arrival blend the offset in"""
    n = len(track)
    first = n
    while first > 0 and abs(abs(track[first - 1][1]) - ox) < 1e-6 and abs(track[first - 1][2] - oy) < 1e-6:
        first -= 1
    if first == n:
        return 0
    s = math.copysign(1.0, track[-1][1])
    dx, dy = s * nx - s * ox, ny - oy
    t_first = track[first][0]
    for i in range(n - 1, -1, -1):
        t, x, y = track[i]
        if i >= first:
            f = 1.0
        elif t_first - t < BLEND:
            u = (t_first - t) / BLEND
            f = 1.0 - u * u * (3 - 2 * u)
        else:
            break
        track[i] = [t, round(x + dx * f, 4), round(y + dy * f, 4)]
    return 1


def shift(track, ox, oy, nx, ny):
    """keys at (+-ox, oy) -> (+-nx, ny); the keys after the last one on the spot blend the offset to 0 in BLEND s"""
    on = [i for i, (t, x, y) in enumerate(track) if abs(abs(x) - ox) < 1e-6 and abs(y - oy) < 1e-6]
    if not on or on[0] != 0:
        return 0
    last = on[0]
    while last + 1 < len(track) and last + 1 in on:
        last += 1
    s = math.copysign(1.0, track[0][1])
    dx, dy = s * nx - s * ox, ny - oy
    t_last = track[last][0]
    for i, (t, x, y) in enumerate(track):
        if i <= last:
            f = 1.0
        elif t - t_last < BLEND:
            u = (t - t_last) / BLEND
            f = 1.0 - u * u * (3 - 2 * u)
        else:
            break
        track[i] = [t, round(x + dx * f, 4), round(y + dy * f, 4)]
    return last + 1


# LAYUP TRAVEL (25 Dec, step count on the V3 bodies: plant edges of anim feet between the catch and the layup release):
# 6 layups had 3 plants after the catch. The catch moves onto the first plant (+2 frames) = the 0-step, so 2 steps remain;
# the pass keeps its flight (t0 and t1 shift together, the passer holds longer), the layup release time is unchanged.
# play: (old catch t1, delta s)
TRAVEL = {'anticip': (5.034, 0.233), 'decoy': (3.982, 0.085), 'flow': (7.452, 0.295), 'game2': (9.871, 0.326),
          'game3': (7.271, 0.276), 'pnr-show': (8.871, 0.326)}


def fix_travel(p):
    for pid, (t1, d) in TRAVEL.items():
        b = p['episode']['plays'][pid]['ball']
        i = next(i for i, a in enumerate(b) if a['type'] == 'pass' and abs(a['t1'] - t1) < 1e-3)
        a = b[i]
        assert b[i - 1]['type'] == 'hold' and abs(b[i - 1]['to'] - a['t0']) < 1e-3 and b[i + 1]['type'] == 'hold'
        b[i - 1]['to'] = round(b[i - 1]['to'] + d, 3)
        a['t0'], a['t1'] = round(a['t0'] + d, 3), round(a['t1'] + d, 3)
        b[i + 1]['from'] = round(b[i + 1]['from'] + d, 3)
        assert b[i + 1]['from'] < b[i + 1]['to']


NAME_W = 680   # px left of the court in the Learn cameras (left 64; court/backboard start ~750)


def fit_names(p):
    """long coverage names (Anton 112 px, letterSpacing 3) ran over the backboard: wrap them at NAME_W in at most 2 lines,
    shrinking the font in 4 px steps (min 72) until the longest line fits; short names stay as they were"""
    try:
        from PIL import ImageFont
        from fontTools.ttLib import TTFont
    except ImportError:
        raise SystemExit('pip install pillow fonttools brotli')
    ttf = '/tmp/anton-learn.ttf'
    if not os.path.exists(ttf):
        f = TTFont(os.path.join(D, '../../../public/anton.woff2'))
        f.flavor = None
        f.save(ttf)
    for it in p['learn']:
        if it.get('type') != 'name':
            continue
        size = 112
        while True:
            F = ImageFont.truetype(ttf, size)
            w = lambda t: F.getlength(t) + 3 * len(t)
            lines, cur = [], ''
            for word in it['text'].split():
                nxt = (cur + ' ' + word).strip()
                if cur and w(nxt) > NAME_W:
                    lines.append(cur)
                    cur = word
                else:
                    cur = nxt
            lines.append(cur)
            if (len(lines) <= 2 and max(w(l) for l in lines) <= NAME_W) or size <= 72:
                break
            size -= 4
        if len(lines) > 1 or size < 112:
            it['size'], it['maxW'] = size, NAME_W + 20
            print(f"name {it['text']!r}: {size} px, {len(lines)} lines")


def main():
    p = json.load(open(SRC))
    n = 0
    for pid, play in p['episode']['plays'].items():
        for who, ox, oy, nx, ny in SPOTS:
            n += bool(shift(play['tracks'][who], ox, oy, nx, ny))
    for pid, who, ox, oy, nx, ny in END_SPOTS:
        n += shift_end(p['episode']['plays'][pid]['tracks'][who], ox, oy, nx, ny)
    for shot in p['episode']['shots']:
        for it in shot.get('ov3') or []:
            a = it.get('at')
            if it.get('type') == 'openSpace' and a and abs(abs(a[0]) - 6.65) < 1e-6 and abs(a[1] - 1.4) < 1e-6:
                it['at'] = [math.copysign(6.95, a[0]), 1.4]
    fit_names(p)
    fix_travel(p)
    json.dump(p, open(OUT, 'w'))
    print(f'{n} tracks moved -> {OUT}')


if __name__ == '__main__':
    main()
