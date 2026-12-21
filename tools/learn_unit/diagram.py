#!/usr/bin/env python3
"""Static tactical diagrams (SVG, E2A brand) computed from a play of a lesson props (V005, PROJECT 11).

Reuses docs/e2a-learn/pilot-resources/court_svg.py (palette, half-court drawing, arrows) for half-court plays and adds a
full-court variant for presses / press breaks. Everything is derived from the play data, never drawn by hand:
  initial positions (t = 0), ball movement (passes = white dashed arrows, passer at release -> receiver at catch),
  dribbles (gold zigzag), cuts (attackers moving >= 1.5 m without the ball, gold), screens (screen actions: gold bar at the
  screener's position), defensive rotations / help (defenders moving >= 1.5 m, red), final positions as ghost rings.
Coordinates: props are in engine metres (x = -coach x); court_svg expects coach coordinates, so x is mirrored here.
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'docs', 'e2a-learn', 'pilot-resources'))
sys.path.insert(0, os.path.join(ROOT, 'template', 'learn', 'tools'))
import court_svg as C  # noqa: E402
import learn_qa as Q  # noqa: E402

MOVE_MIN = 1.5


def P(tr, t):
    x, y = Q.interp(tr, t)
    return [round(-x, 2), round(y, 2)]          # engine -> coach x


def simplify(pts, tol=0.35):
    out = [pts[0]]
    for p in pts[1:-1]:
        if math.dist(p, out[-1]) >= tol * 3:
            out.append(p)
    if math.dist(pts[-1], out[-1]) > 0.05:
        out.append(pts[-1])
    return out


def path(tr, t0, t1, n=12):
    return simplify([P(tr, t0 + (t1 - t0) * i / n) for i in range(n + 1)])


def spec_from_play(play, title, t_end=None, max_arrows=14, t0=0.0):
    """Diagram spec (court_svg format, coach coordinates) + `full` flag + facts used by the question generator."""
    T = float(play.get('duration', 0)) if t_end is None else t_end
    tr = play['tracks']
    teams = {p['id']: p.get('team', p['id'][0]) for p in play.get('players', [])}
    ball = sorted(play.get('ball', []), key=lambda b: float(b['from'] if b['type'] == 'hold' else b.get('t0', 0)))
    first = next((b for b in ball if b['type'] == 'hold' and b['from'] <= t0 + 0.05 <= b['to'] + 0.05), None) or \
        next((b for b in ball if b['type'] == 'hold' and b['to'] >= t0), None)
    players = [{'id': pid[1:], 'team': teams.get(pid, pid[0]), 'at': P(t, t0), 'ball': bool(first and first.get('player') == pid)}
               for pid, t in sorted(tr.items()) if t and teams.get(pid, pid[0]) in ('O', 'X')]
    arrows, facts = [], {'passes': [], 'dribbles': [], 'cuts': [], 'rotations': [], 'screens': [], 'shots': []}
    holders = {}
    for b in ball:
        if b['type'] == 'pass' and b.get('from') in tr and b.get('to') in tr and t0 - 0.05 <= b['t0'] <= T:
            arrows.append({'type': 'pass', 'pts': [P(tr[b['from']], b['t0']), P(tr[b['to']], b['t1'])]})
            facts['passes'].append((b['from'], b['to'], round(b['t0'], 2)))
        elif b['type'] == 'hold' and b.get('dribble') and b.get('player') in tr and b['from'] <= T and b['to'] >= t0:
            pp = path(tr[b['player']], max(b['from'], t0), min(b['to'], T))
            if len(pp) >= 2 and math.dist(pp[0], pp[-1]) >= 1.0:
                arrows.append({'type': 'dribble', 'pts': pp})
                facts['dribbles'].append((b['player'], round(b['from'], 2), round(math.dist(pp[0], pp[-1]), 1)))
        if b['type'] == 'hold':
            holders.setdefault(b.get('player'), []).append((b['from'], b['to']))
        if b['type'] in ('shot', 'layup') and b.get('player') and t0 - 0.05 <= b.get('t0', 0) <= T:
            facts['shots'].append((b['player'], round(b.get('t0', 0), 2), b['type']))
    for pid, t in tr.items():
        team = teams.get(pid, pid[0])
        if not t or team not in ('O', 'X'):
            continue
        a0, a1 = P(t, t0), P(t, T)
        if math.dist(a0, a1) < MOVE_MIN:
            continue
        # off-ball part only for attackers (the dribble is already drawn)
        hold = holders.get(pid, [])
        t_stop = min([h[0] for h in hold if h[0] > t0 + 0.05] + [T])
        pp = path(t, t0, t_stop)
        if len(pp) < 2 or math.dist(pp[0], pp[-1]) < MOVE_MIN:
            continue
        if team == 'O':
            arrows.append({'type': 'cut', 'pts': pp})
            facts['cuts'].append((pid, round(math.dist(pp[0], pp[-1]), 1)))
        else:
            arrows.append({'type': 'defense', 'pts': pp})
            facts['rotations'].append((pid, round(math.dist(pp[0], pp[-1]), 1)))
    for pid, acts in play.get('actions', {}).items():
        for a in acts:
            if a.get('type') == 'screen' and pid in tr and t0 - 0.05 <= a.get('from', 0) <= T:
                q = P(tr[pid], a.get('from', 0))
                target = a.get('face')
                if target in tr:
                    v = P(tr[target], a.get('from', 0))
                    d = math.dist(q, v) or 1
                    arrows.append({'type': 'screen', 'pts': [[q[0] - (v[0] - q[0]) / d * 0.6, q[1] - (v[1] - q[1]) / d * 0.6], q]})
                else:
                    arrows.append({'type': 'screen', 'pts': [[q[0], q[1] + 0.6], q]})
                facts['screens'].append((pid, target, round(a.get('from', 0), 2)))
    arrows = arrows[:max_arrows]
    ys = [p['at'][1] for p in players] + [pt[1] for a in arrows for pt in a['pts']]
    full = max(ys + [0]) > 14.3
    notes = []
    return {'title': title, 'players': players, 'arrows': arrows, 'notes': notes, 'full': full}, facts


# ------------------------------------------------------------------------------------------------ full court
S = 20.0
PAD = 16
FW, FH = 15 * S + 2 * PAD, 28 * S + 2 * PAD + 34


def fpx(x, y):
    return PAD + (x + 7.5) * S, PAD + 34 + (28 - y) * S


def full_court():
    o = []
    x0, y0 = fpx(-7.5, 28)
    o.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{15 * S:.1f}" height="{28 * S:.1f}" fill="{C.NAVY}" stroke="{C.LINE}" stroke-width="2"/>')
    hx1, hy = fpx(-7.5, 14)
    hx2, _ = fpx(7.5, 14)
    o.append(f'<line x1="{hx1:.1f}" y1="{hy:.1f}" x2="{hx2:.1f}" y2="{hy:.1f}" stroke="{C.LINE}" stroke-width="2"/>')
    cx, cy = fpx(0, 14)
    o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{1.8 * S:.1f}" fill="none" stroke="{C.LINE}" stroke-width="2"/>')
    for base, sgn in ((0.0, 1), (28.0, -1)):
        ly = base if sgn > 0 else base - 5.8
        lx, lyy = fpx(-2.45, ly + 5.8)
        o.append(f'<rect x="{lx:.1f}" y="{lyy:.1f}" width="{4.9 * S:.1f}" height="{5.8 * S:.1f}" fill="#13284f" stroke="{C.LINE}" stroke-width="2"/>')
        ry = base + sgn * 1.575
        rx, rpy = fpx(0, ry)
        o.append(f'<circle cx="{rx:.1f}" cy="{rpy:.1f}" r="{0.23 * S:.1f}" fill="none" stroke="{C.GOLD}" stroke-width="2.5"/>')
        yc = math.sqrt(6.75 ** 2 - 6.6 ** 2)
        p1, p2 = fpx(-6.6, base), fpx(-6.6, ry + sgn * yc)
        q1, q2 = fpx(6.6, base), fpx(6.6, ry + sgn * yc)
        o.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{C.LINE}" stroke-width="2"/>')
        o.append(f'<line x1="{q1[0]:.1f}" y1="{q1[1]:.1f}" x2="{q2[0]:.1f}" y2="{q2[1]:.1f}" stroke="{C.LINE}" stroke-width="2"/>')
        sweep = 1 if sgn > 0 else 0
        o.append(f'<path d="M {p2[0]:.1f} {p2[1]:.1f} A {6.75 * S:.1f} {6.75 * S:.1f} 0 0 {sweep} {q2[0]:.1f} {q2[1]:.1f}" fill="none" stroke="{C.LINE}" stroke-width="2"/>')
    return o


def render_full(spec):
    """Same look as court_svg.render on a vertical full court (rim of the attacked basket at the bottom)."""
    old = C.px
    C.px = fpx                         # court_svg.arrow() projects through C.px: reuse it with the full-court projection
    try:
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {FW:.0f} {FH:.0f}" width="{FW:.0f}" height="{FH:.0f}" font-family="Inter, Arial, sans-serif">',
             '<defs>' + ''.join(f'<marker id="h{k}" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" refX="10" refY="5" orient="auto" viewBox="0 0 10 10"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                                for k, c in (('g', C.GOLD), ('w', C.WHITE), ('r', C.RED))) + '</defs>',
             '<rect width="100%" height="100%" fill="#07142d"/>',
             f'<text x="{PAD}" y="24" fill="{C.WHITE}" font-size="14" font-weight="700">{spec.get("title", "")}</text>']
        o += full_court()
        centers = [fpx(*p['at']) for p in spec.get('players', [])]
        for a in spec.get('arrows', []):
            o += C.arrow(a, centers)
        for p in spec.get('players', []):
            x, y = fpx(*p['at'])
            if p.get('team', 'O') == 'O':
                o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="10" fill="{C.WHITE}" stroke="{C.GOLD}" stroke-width="2.5"/>')
                o.append(f'<text x="{x:.1f}" y="{y + 4:.1f}" fill="{C.NAVY}" font-size="12" font-weight="700" text-anchor="middle">{p["id"]}</text>')
            else:
                o.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" fill="{C.RED}" font-size="14" font-weight="800" text-anchor="middle">X{p["id"]}</text>')
            if p.get('ball'):
                o.append(f'<circle cx="{x + 10:.1f}" cy="{y - 9:.1f}" r="4.5" fill="#E8842A" stroke="{C.NAVY}"/>')
        o.append('</svg>')
        return '\n'.join(o)
    finally:
        C.px = old


LEGEND = [('pass', 'pass'), ('dribble', 'dribble'), ('cut', 'cut / move'), ('screen', 'screen'), ('defense', 'help / rotation')]


def render(spec, footer=None):
    """SVG string; adds a brand footer (legend + source + review status) under the court."""
    svg = render_full(spec) if spec.get('full') else C.render(spec)
    used = {a['type'] for a in spec.get('arrows', [])}
    leg = ' · '.join(lbl for k, lbl in LEGEND if k in used)
    W = FW if spec.get('full') else C.W
    H = FH if spec.get('full') else C.H
    maxc = int((W - 20) / 5.0)                   # ~5 px per char at 9 px Inter
    lines, cur = [], ''
    for w in str(footer or '').split(' '):
        if len(cur) + len(w) + 1 > maxc and cur:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + ' ' + w).strip()
    if cur:
        lines.append(cur)
    if 80 + 5.6 * len(leg) > W - 10:              # legend does not fit beside the brand: own line
        lines.insert(0, None)
    extra = 26 + 12 * len(lines)
    foot = (f'<rect x="0" y="{H:.0f}" width="{W:.0f}" height="{extra}" fill="#07142d"/>'
            f'<text x="10" y="{H + 15:.0f}" fill="{C.GOLD}" font-size="11" font-weight="700">E2A LEARN</text>'
            + (f'<text x="80" y="{H + 15:.0f}" fill="{C.WHITE}" font-size="10">{leg}</text>' if lines[:1] != [None] else
               f'<text x="10" y="{H + 30:.0f}" fill="{C.WHITE}" font-size="10">{leg}</text>') +
            ''.join(f'<text x="10" y="{H + 30 + 12 * i:.0f}" fill="#8FA3C7" font-size="9">{ln}</text>' for i, ln in enumerate(lines) if ln))
    svg = svg.replace(f'viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}"',
                      f'viewBox="0 0 {W:.0f} {H + extra:.0f}" width="{W:.0f}" height="{H + extra:.0f}"', 1)
    return svg.replace('</svg>', foot + '</svg>')
