#!/usr/bin/env python3
"""E2A Learn VIZ-LAB fast 2D previews (V004): one SVG per metric, drawn ONLY from play data (tracks, ball events) and the
viz_metrics result. No master frame, no engine: < 50 ms per preview, safe to commit (small, text-based).

    python3 template/learn/lib/viz_preview.py --examples <props_dir> <out_dir>      # the 18 catalogue examples
    python3 template/learn/lib/viz_preview.py <props.json> <play> <metric> key=value ... --out x.svg

Layout: basket at the TOP (the usual Learn camera, yaw 0, looks from half court at the basket), 40 px per metre.
"""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import viz_metrics as V  # noqa: E402
from teach_overlays import pos  # noqa: E402

NAVY, GOLD, DGOLD, WHITE, CORAL, BLUE, FLOOR = '#0B1C3D', '#C9A24D', '#A9842F', '#FFFFFF', '#E5483A', '#7FB2FF', '#14284F'
S, PAD, YMAX = 40, 20, 12.0
W, H = int(15 * S + 2 * PAD), int(YMAX * S + 2 * PAD + 96)


def Y(y):
    return PAD + 60 + y * S


def P(p):
    return f'{X(p[0]):.1f},{Y(p[1]):.1f}'


def esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


class Svg:
    def __init__(self):
        self.el = []

    def add(self, s):
        self.el.append(s)

    def line(self, a, b, col, w=2, dash=None, op=1.0):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<line x1="{X(a[0]):.1f}" y1="{Y(a[1]):.1f}" x2="{X(b[0]):.1f}" y2="{Y(b[1]):.1f}" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}"{d} stroke-linecap="round"/>')

    def circle(self, c, r_m, col, fill='none', w=2, op=1.0, fop=0.0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<circle cx="{X(c[0]):.1f}" cy="{Y(c[1]):.1f}" r="{r_m * S:.1f}" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" fill="{fill}" fill-opacity="{fop}"{d}/>')

    def poly(self, pts, col, w=2, fill='none', fop=0.0, op=1.0, closed=False, dash=None):
        tag = 'polygon' if closed else 'polyline'
        d = f' stroke-dasharray="{dash}"' if dash else ''
        self.add(f'<{tag} points="{" ".join(P(p) for p in pts)}" stroke="{col}" stroke-width="{w}" stroke-opacity="{op}" fill="{fill}" fill-opacity="{fop}" stroke-linejoin="round"{d}/>')

    def rect(self, x0, y0, x1, y1, fill, op):
        self.add(f'<rect x="{X(x0):.1f}" y="{Y(y0):.1f}" width="{(x1 - x0) * S:.1f}" height="{(y1 - y0) * S:.1f}" fill="{fill}" fill-opacity="{op:.3f}"/>')

    def text(self, p, s, col=WHITE, size=13, anchor='middle', bold=False, px=False):
        x, y = (p if px else (X(p[0]), Y(p[1])))
        b = ' font-weight="700"' if bold else ''
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" fill="{col}" font-size="{size}" text-anchor="{anchor}" font-family="Inter, Arial, sans-serif"{b}>{esc(s)}</text>')

    def arrow(self, a, b, col, w=2.5, op=1.0, dash=None):
        self.line(a, b, col, w, dash, op)
        L = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        n = (-u[1], u[0])
        h = 0.32
        self.poly([b, (b[0] - u[0] * h + n[0] * h * 0.55, b[1] - u[1] * h + n[1] * h * 0.55), (b[0] - u[0] * h - n[0] * h * 0.55, b[1] - u[1] * h - n[1] * h * 0.55)], col, 1, fill=col, fop=op, op=op, closed=True)

    def svg(self):
        return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">' + ''.join(self.el) + '</svg>\n'


def court(sv):
    sv.add(f'<rect width="{W}" height="{H}" fill="{NAVY}"/>')
    sv.rect(-7.5, 0, 7.5, YMAX, FLOOR, 1)
    L = '#3B5287'
    sv.poly([(-7.5, 0), (7.5, 0), (7.5, YMAX), (-7.5, YMAX)], L, 2, closed=True)
    sv.poly([(-2.45, 0), (-2.45, 5.8), (2.45, 5.8), (2.45, 0)], L, 2)
    sv.circle((0, 5.8), 1.8, L, w=2)
    arc = [(6.6, 0), (6.6, 1.575 + math.sqrt(6.75 ** 2 - 6.6 ** 2))]
    arc += [(6.75 * math.sin(a), 1.575 + 6.75 * math.cos(a)) for a in [math.radians(d) for d in range(78, -79, -3)]]
    arc += [(-6.6, 1.575 + math.sqrt(6.75 ** 2 - 6.6 ** 2)), (-6.6, 0)]
    sv.poly(arc, L, 2)
    sv.line((-0.9, 1.2), (0.9, 1.2), WHITE, 3, op=0.8)
    sv.circle(V.RIM, 0.23, GOLD, w=2.5)
    if YMAX > 14:
        sv.line((-7.5, 14), (7.5, 14), L, 2)
        sv.circle((0, 14), 1.8, L, w=2)
        sv.poly([(-2.45, 28), (-2.45, 22.2), (2.45, 22.2), (2.45, 28)], L, 2)
        sv.line((-0.9, 26.8), (0.9, 26.8), WHITE, 3, op=0.8)
        sv.circle((0, 28 - 1.575), 0.23, GOLD, w=2.5)


def players(sv, play, t, hi=(), dim=()):
    hold, b, _ = V.ball_state(play, t)
    for q in sorted(play['tracks']):
        p = pos(play, q, t)
        op = 0.35 if q in dim else 1.0
        if V.team_of(play, q) == 'O':
            sv.circle(p, 0.34, DGOLD if q not in hi else WHITE, fill=GOLD, w=2.5 if q in hi else 1.5, op=op, fop=op)
            sv.text((X(p[0]), Y(p[1]) + 4.5), q, NAVY, 12, bold=True, px=True)
        else:
            sv.circle(p, 0.34, WHITE, fill=NAVY, w=2.5, op=op, fop=0.9 * op)
            sv.text((X(p[0]), Y(p[1]) + 4.5), q, WHITE, 12, bold=True, px=True)
    sv.circle(b, 0.13, '#000000', fill='#E8873A', w=1, fop=1)


def header(sv, title, sub, lines):
    sv.text((PAD, 26), title, GOLD, 20, 'start', True, px=True)
    sv.text((PAD, 48), sub, WHITE, 12, 'start', px=True)
    for i, s in enumerate(lines[:3]):
        sv.text((PAD, H - 62 + i * 18), s, WHITE, 13, 'start', px=True)
    sv.text((W - PAD, H - 8), '2D preview from play data (not a master frame) - REVIEW_REQUIRED (coach)', '#8FA3C8', 10, 'end', px=True)


def heat(sv, grid, area, cell, vmax, col, thr=0.0, alpha=0.55):
    x0, y0 = area[0], area[1]
    for j, row in enumerate(grid):
        for i, v in enumerate(row):
            u = v / vmax if vmax else 0
            if u > thr and y0 + j * cell < YMAX:
                sv.rect(x0 + i * cell, y0 + j * cell, x0 + (i + 1) * cell, min(YMAX, y0 + (j + 1) * cell), col, alpha * u)


# ---------------------------------------------------------------- per-metric layers
def set_view(full):
    """half court (basket at the top, 40 px/m, y 0-12) or the whole floor for full-court plays (20 px/m, y 0-28)"""
    global S, YMAX, W, H
    S, YMAX = (20, 28.0) if full else (40, 12.0)
    W, H = int(15 * S + 2 * PAD) if not full else int(15 * 40 + 2 * PAD), int(YMAX * S + 2 * PAD + 96)


def X(x):
    return PAD + (x + 7.5) * S + (W - 2 * PAD - 15 * S) / 2


def render(play, metric, args, ref=''):
    set_view(play.get('court') == 'full')
    sv = Svg()
    court(sv)
    r = V.M[metric](play, **args)
    t = float(args.get('t', args.get('t1', args.get('t_screen', 0.0))))
    hi, lines = (), []
    if metric == 'passing_lanes':
        p = pos(play, r['passer'], t)
        for l in r['lanes']:
            q = pos(play, l['dst'], t)
            sv.line(p, q, GOLD if l['open'] else CORAL, 3, None if l['open'] else '6 5', 0.9)
            sv.text(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 0.15), f"{l['clearance']:.1f}", GOLD if l['open'] else CORAL, 12, bold=True)
        hi = (r['passer'],)
        lines = [f"passer {r['passer']}: open lanes " + ', '.join(l['dst'] for l in r['lanes'] if l['open']),
                 'number = closest defender to the lane (m); dashed coral = closed (< 1.0 m)']
    elif metric == 'spacing_heatmap':
        heat(sv, r['grid'], r['area'], r['cell'], r['cap'], GOLD, 0.45, 0.4)
        lines = [f"attack spacing: mean pair {r['mean_pair']} m, tightest pair {r['min_pair']} m, hull {r['hull_area']} m2",
                 'gold = metres to the nearest defender (> 1.8 m shown, 4 m = full)']
    elif metric == 'defensive_gaps':
        for g in r['gaps'][:6]:
            a, b = pos(play, g['a'], t), pos(play, g['b'], t)
            sv.line(a, b, GOLD if g['drivable'] else '#6F86B8', 3 if g['drivable'] else 1.5, None if g['drivable'] else '4 4')
            sv.text((g['mid'][0], g['mid'][1] - 0.2), f"{g['width']:.1f}", GOLD if g['drivable'] else '#9FB3DA', 12, bold=g['drivable'])
            if g['drivable']:
                sv.circle(g['mid'], min(1.2, g['width'] * 0.25), GOLD, fill=GOLD, w=1.5, fop=0.18)
        d = [g for g in r['gaps'] if g['drivable']]
        lines = [f"widest gap {r['gaps'][0]['a']}-{r['gaps'][0]['b']} {r['gaps'][0]['width']} m; drivable (> {V.GAP_M} m): {len(d)}",
                 'neighbouring defenders only (Gabriel graph)']
    elif metric == 'screen_angle':
        sc = pos(play, args['screener'], r['t_hit'])
        pts = [pos(play, args['user'], x) for x in V.frange(float(args['t0']), float(args['t1']), 0.1)]
        sv.poly(pts, GOLD, 3, dash='2 0')
        a0, a1 = r['approach'], r['exit']
        m = pos(play, args['user'], r['t_hit'])
        sv.arrow((m[0] - a0[0], m[1] - a0[1]), m, WHITE, 2, 0.7, '5 4')
        sv.arrow(m, (m[0] + a1[0], m[1] + a1[1]), GOLD, 3)
        sv.circle(sc, r['shave'], CORAL if not r['tight'] else GOLD, w=1.5, dash=None)
        sv.text((sc[0], sc[1] + 0.9), f"turn {r['turn_deg']:.0f} deg", GOLD, 13, bold=True)
        t = r['t_hit']; hi = (args['user'], args['screener'])
        lines = [f"{args['user']} off {args['screener']}: closest {r['shave']} m ({'tight' if r['tight'] else 'loose'}), turn {r['turn_deg']} deg, exit {r['exit_kind']}",
                 'white dashed = approach, gold = exit; ring = how close he shaved the screen']
    elif metric == 'player_separation':
        t = r['max']['t']
        a, b = pos(play, args['a'], t), pos(play, args['b'], t)
        sv.line(a, b, GOLD, 3)
        sv.text(((a[0] + b[0]) / 2 + 0.4, (a[1] + b[1]) / 2), f"{r['max']['d']:.1f} m", GOLD, 15, 'start', True)
        hi = (args['a'], args['b'])
        lines = [f"{args['a']}-{args['b']}: max {r['max']['d']} m at {r['max']['t']} s, min {r['min']['d']} m at {r['min']['t']} s (frame = max)"]
    elif metric == 'driving_lanes':
        p = pos(play, r['driver'], t)
        for l in r['lanes']:
            col = GOLD if l['open'] else CORAL
            sv.poly([p, l['end']], col, 26 if l['name'] == r['best'] else 14, op=0.28)
            sv.line(p, l['end'], col, 2, None if l['open'] else '6 5')
            sv.text((l['end'][0], l['end'][1] + 0.45), f"{l['name']} {l['clearance']:.1f}", col, 12, bold=True)
        hi = (r['driver'],)
        lines = [f"driver {r['driver']}: best lane {r['best']}; number = closest defender to the lane (m)"]
    elif metric == 'help_defense':
        p = pos(play, r['driver'], t)
        sv.line(p, V.RIM, WHITE, 1.5, '4 4', 0.7)
        for h in r['helpers'][:4]:
            q = pos(play, h['id'], t)
            col = CORAL if h['id'] == r['first_helper'] else '#9FB3DA'
            if h['left']:
                sv.line(q, pos(play, h['left'], t), col, 2 if h['id'] == r['first_helper'] else 1, '3 4')
            sv.text((q[0] + 0.5, q[1] - 0.4), f"{h['to_line']:.1f}", col, 12, 'start', h['id'] == r['first_helper'])
        hi = (r['driver'],)
        fh = next((h for h in r['helpers'] if h['id'] == r['first_helper']), None)
        lines = [f"driver {r['driver']} (own defender {r['own']}); first helper {r['first_helper']}" + (f", leaves {fh['left']} ({fh['left_gap']} m)" if fh else ''),
                 'number = metres to the driver-rim line; dotted = the man he left']
    elif metric == 'closeout_distance':
        pts = [pos(play, args['defender'], x) for x in V.frange(r['t0'], r['t_arrive'], 0.05)]
        t = r['t_arrive']
        sv.poly(pts, CORAL if r['late'] else GOLD, 3.5)
        sv.circle(pts[-1], 0.42, CORAL if r['late'] else GOLD, w=2.5)
        m = pts[len(pts) // 2]
        sv.text((m[0], m[1] - 0.4), f"{r['route_m']:.1f} m", WHITE, 15, bold=True)
        hi = (args['shooter'],)
        lines = [f"{args['defender']} closes {r['route_m']} m in {r['t_arrive'] - r['t0']:.2f} s; arrives {'LATE' if r['late'] else 'in time'} (next action {r['next_action']} s)"]
    elif metric == 'weak_side_rotation':
        t = float(args['t1'])
        for w in r['weak']:
            sv.circle(w['from'], 0.3, BLUE, w=1.5, dash=None, op=0.7)
            if w['moved'] > 0.3:
                sv.arrow(w['from'], w['to'], BLUE if w['rotated'] else '#6F86B8', 2.5 if w['rotated'] else 1.5)
        lines = [f"ball side {'+x' if r['ball_side'] > 0 else '-x'}; weak-side defenders rotated: {', '.join(r['rotated']) or 'none'}",
                 'rings = start spots, arrows = movement t0 -> t1 (bold = > 1 m toward the ball)']
    elif metric == 'defensive_recovery':
        t = r['worst']['t']
        a, b = pos(play, args['defender'], t), pos(play, args['attacker'], t)
        sv.line(a, b, CORAL, 3)
        sv.text(((a[0] + b[0]) / 2 + 0.4, (a[1] + b[1]) / 2), f"{r['worst']['d']:.1f} m", CORAL, 15, 'start', True)
        pts = [pos(play, args['defender'], x) for x in V.frange(float(args['t0']), r['recovered_at'] or play['duration'], 0.1)]
        sv.poly(pts, WHITE, 2, dash='4 3', op=0.8)
        hi = (args['attacker'],)
        lines = [f"{args['defender']} vs {args['attacker']}: worst {r['worst']['d']} m at {r['worst']['t']} s; " +
                 (f"back within 1.2 m after {r['recovery_s']} s" if r['recovered'] else 'never recovers in the window')]
    elif metric in ('transition_advantage', 'numerical_advantage'):
        if metric == 'numerical_advantage' and r['r']:
            sv.circle(r['center'], r['r'], GOLD, fill=GOLD, w=1.5, fop=0.06, op=0.6)
        for q in r['attackers']:
            sv.circle(pos(play, q, t), 0.6, GOLD, w=2.5)
        for q in r['defenders']:
            sv.circle(pos(play, q, t), 0.6, CORAL, w=2, op=0.8)
        b = r.get('ball') or r['center']
        sv.text((b[0], b[1] - 1.0), r['label'], GOLD, 24, bold=True)
        lines = [f"{r['label']} ({'ahead of the ball toward the rim' if metric == 'transition_advantage' else ('within %.1f m of the ball' % r['r'] if r['r'] else 'behind the trap: handler + trappers excluded')})"]
    elif metric == 'pnr_coverage':
        f = r['features']
        t = float(args['t_screen']) + 0.6
        sv.line(pos(play, args['handler'], t), pos(play, f['screener_def'], t), GOLD, 2.5)
        sp = pos(play, args['screener'], float(args['t_screen']))
        sv.text((sp[0], sp[1] + 1.4), r['coverage'].upper(), GOLD, 22, bold=True)
        pts = [pos(play, f['screener_def'], x) for x in V.frange(float(args['t_screen']) - 0.5, float(args['t_screen']) + 1.5, 0.1)]
        sv.poly(pts, CORAL, 2, dash='4 3')
        hi = (args['handler'], args['screener'])
        lines = [f"geometry says {r['coverage'].upper()} ({r['family']}, confidence {r['confidence']}): {r['why']}",
                 f"depth {f['depth']:+.1f} m, max out {f['max_out']:+.1f} m, double {f['double_s']} s, swap {f['swap_s']} s"]
    elif metric == 'open_shot_window':
        t = r['t_release']
        s = pos(play, args['shooter'], t)
        c = r['closest_at_release']
        sv.line(s, pos(play, c['id'], t), CORAL if r['contested'] else GOLD, 2.5)
        sv.circle(s, V.CONTEST_M, CORAL if r['contested'] else GOLD, w=1.5, dash=None, op=0.6)
        sv.text((s[0], s[1] - 0.8), f"{r['window_s']:.2f} s", GOLD, 18, bold=True)
        hi = (args['shooter'],)
        lines = [f"{args['shooter']}: catch {r['t_catch']} -> release {r['t_release']} = {r['window_s']} s; closest at release {c['id']} {c['d']} m ({'contested' if r['contested'] else 'open'})"]
    elif metric == 'defensive_attention':
        b = r['ball']
        for d in r['defenders']:
            p = pos(play, d['id'], t)
            ub = ((b[0] - p[0]), (b[1] - p[1])); L = math.hypot(*ub) or 1
            sv.arrow(p, (p[0] + ub[0] / L * 1.3, p[1] + ub[1] / L * 1.3), GOLD, 2)
            if d['man']:
                m = pos(play, d['man'], t); um = (m[0] - p[0], m[1] - p[1]); Lm = math.hypot(*um) or 1
                sv.arrow(p, (p[0] + um[0] / Lm * 1.0, p[1] + um[1] / Lm * 1.0), CORAL if not d['sees_both'] else WHITE, 1.8, 0.9, '3 3')
            sv.text((p[0], p[1] + 0.75), f"{d['angle']:.0f}", CORAL if not d['sees_both'] else '#BFD0EE', 11)
        lines = [f"ball-you-man angles; cannot see both (> 150 deg): {', '.join(r['lost']) or 'none'}",
                 'gold = to the ball, white dashed = to his man (assignment geometry, not eye tracking)']
    elif metric == 'off_ball_trails':
        t = float(args['t1'])
        for i, tr in enumerate(r['trails'][:4]):
            sv.poly(tr['pts'], GOLD if i == 0 else WHITE, 3 if i == 0 else 2, op=0.9 if i == 0 else 0.6)
            sv.text((tr['pts'][-1][0] + 0.5, tr['pts'][-1][1] + 0.6), f"{tr['length']:.1f} m", GOLD if i == 0 else WHITE, 12, 'start')
        lines = ['off-ball paths ' + ', '.join(f"{x['id']} {x['length']} m ({x['speed']} m/s)" for x in r['trails'][:4])]
    elif metric == 'potential_passing_options':
        p = pos(play, r['passer'], t)
        for i, o in enumerate(r['all']):
            q = pos(play, o['dst'], t)
            top = i < 2
            sv.line(p, q, GOLD if i == 0 else (WHITE if top else '#6F86B8'), 3 if top else 1, None if top else '3 4')
            sv.text((q[0], q[1] - 0.6), f"#{i + 1} {o['score']:.2f}", GOLD if i == 0 else WHITE, 12, bold=i == 0)
        hi = (r['passer'],)
        lines = [f"best options for {r['passer']}: " + ', '.join(f"{o['dst']} ({o['score']})" for o in r['options']),
                 'score = lane clearance x receiver space / length (ranking aid, not the actual pass)']
    elif metric == 'court_occupancy':
        mx = max(max(row) for row in r['grid']) or 1
        heat(sv, r['grid'], r['area'], r['cell'], mx, GOLD, 0.02, 0.75)
        t = float(args['t1'])
        z = r['zones']
        lines = [f"{r['team']} occupancy {args['t0']}-{args['t1']} s: " + ', '.join(f"{k} {v * 100:.0f}%" for k, v in z.items())]
    players(sv, play, t, hi)
    header(sv, metric.replace('_', ' ').upper(), f'{ref}  t = {t:.2f} s', lines)
    return sv.svg(), r


# catalogue examples on real plays (/tmp/learnreg/props_cur/NNN.json): (metric, episode, play, args)
EXAMPLES = [
    ('passing_lanes', '020', 'ex4', {'t': 5.6, 'passer': 'O3'}),
    ('spacing_heatmap', '020', 'base', {'t': 2.3}),
    ('defensive_gaps', '004', 'blitz-split', {'t': 2.9}),
    ('screen_angle', '004', 'drop-good', {'screener': 'O5', 'user': 'O1', 't0': 1.4, 't1': 3.2}),
    ('player_separation', '004', 'drop-pullup', {'a': 'O1', 'b': 'X5', 't0': 1.5, 't1': 3.86}),
    ('driving_lanes', '020', 'ex2', {'t': 3.3, 'driver': 'O3'}),
    ('help_defense', '020', 'ex4', {'t': 4.6, 'driver': 'O3'}),
    ('closeout_distance', '020', 'ex1', {'defender': 'X3', 'shooter': 'O3'}),
    ('weak_side_rotation', '004', 'drop-good', {'t0': 2.2, 't1': 3.6}),
    ('defensive_recovery', '004', 'hedge-good', {'defender': 'X5', 'attacker': 'O5', 't0': 2.05, 't1': 5.0}),
    ('transition_advantage', '038', 'p2', {'t': 1.2}),
    ('numerical_advantage', '004', 'blitz-short', {'t': 3.1, 'r': None, 'exclude': ['O1', 'X1', 'X5']}),
    ('pnr_coverage', '004', 'ice-good', {'handler': 'O1', 'screener': 'O5', 't_screen': 2.05}),
    ('open_shot_window', '020', 'ex1', {'shooter': 'O3'}),
    ('defensive_attention', '020', 'base', {'t': 2.0}),
    ('off_ball_trails', '044', 'problem', {'t0': 0.0, 't1': 3.3}),
    ('potential_passing_options', '004', 'blitz-good', {'t': 3.9}),
    ('court_occupancy', '020', 'ex5', {'t0': 0.0, 't1': 10.8}),
]


def load_play(props_dir, ep, pid):
    return json.load(open(os.path.join(props_dir, f'{ep}.json')))['episode']['plays'][pid]


def run_examples(props_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    summary = []
    for metric, ep, pid, args in EXAMPLES:
        play = load_play(props_dir, ep, pid)
        svg, r = render(play, metric, dict(args), f'E2AL-{ep} play "{pid}"')
        open(os.path.join(out_dir, f'{metric}.svg'), 'w').write(svg)
        summary.append({'metric': metric, 'episode': ep, 'play': pid, 'args': args, 'result': _short(r)})
        print(f'{metric:28s} E2AL-{ep} {pid:12s} {len(svg) // 1024} KB')
    json.dump(summary, open(os.path.join(out_dir, 'examples.json'), 'w'), indent=1)
    return summary


def _short(r):
    """the example result without bulky arrays (grids, series, point lists)"""
    if isinstance(r, dict):
        return {k: _short(v) for k, v in r.items() if k not in ('grid', 'series', 'pts')}
    if isinstance(r, list):
        return [_short(x) for x in r]
    return r


def main(argv):
    if len(argv) >= 4 and argv[1] == '--examples':
        run_examples(argv[2], argv[3]); return 0
    if len(argv) < 4 or '--out' not in argv:
        print(__doc__); return 2
    props, pid, metric = argv[1:4]
    args = {}
    for a in argv[4:]:
        if '=' in a:
            k, v = a.split('=', 1)
            try:
                args[k] = float(v)
            except ValueError:
                args[k] = v
    play = json.load(open(props))['episode']['plays'][pid]
    svg, r = render(play, metric, args, f'{os.path.basename(props)} play "{pid}"')
    open(argv[argv.index('--out') + 1], 'w').write(svg)
    print(json.dumps(_short(r))[:600])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
