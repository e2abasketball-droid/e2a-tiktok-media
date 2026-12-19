#!/usr/bin/env python3
"""E2A Learn: diagramas tácticos de media pista en SVG (reutilizable por recursos, plataforma y simulador).

Especificación (coordenadas de entrenador, metros, FIBA): x de -7.5 (izquierda) a 7.5, y = 0 en la línea de fondo,
aro en (0, 1.575), medio campo en y = 14. El aro queda ABAJO (vista de pizarra estándar).
  spec = {"title": "...", "players": [{"id": "1", "team": "O"|"X", "at": [x, y], "ball": true}],
          "cones": [[x, y]], "arrows": [{"type": "cut"|"pass"|"dribble"|"screen"|"shot", "pts": [[x, y], ...]}],
          "zones": [{"at": [x, y], "r": 1.2, "label": "..."}], "notes": ["..."]}
Paleta E2A: navy #0B1C3D, dorado #C9A24D, blanco; rojo #E5483A solo para defensa/errores.
  python3 court_svg.py spec.json out.svg
"""
import json, math, sys

NAVY, GOLD, WHITE, RED, LINE = '#0B1C3D', '#C9A24D', '#FFFFFF', '#E5483A', '#8FA3C7'
S = 34.0           # px por metro
PAD = 18
W = 15 * S + 2 * PAD
H = 14 * S + 2 * PAD + 34


def px(x, y):
    return PAD + (x + 7.5) * S, PAD + 34 + (14 - y) * S


def court():
    o = []
    x0, y0 = px(-7.5, 14)
    o.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{15 * S:.1f}" height="{14 * S:.1f}" fill="{NAVY}" stroke="{LINE}" stroke-width="2"/>')
    lx, ly = px(-2.45, 5.8)
    o.append(f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{4.9 * S:.1f}" height="{5.8 * S:.1f}" fill="#13284f" stroke="{LINE}" stroke-width="2"/>')
    cx, cy = px(0, 5.8)
    o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{1.8 * S:.1f}" fill="none" stroke="{LINE}" stroke-width="2"/>')
    # triple: rectas de esquina a 6.6 m del centro hasta donde cortan el arco de 6.75 m
    yc = 1.575 + math.sqrt(6.75 ** 2 - 6.6 ** 2)
    a = math.degrees(math.atan2(yc - 1.575, 6.6))
    p1, p2 = px(-6.6, 0), px(-6.6, yc)
    q1, q2 = px(6.6, 0), px(6.6, yc)
    o.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{LINE}" stroke-width="2"/>')
    o.append(f'<line x1="{q1[0]:.1f}" y1="{q1[1]:.1f}" x2="{q2[0]:.1f}" y2="{q2[1]:.1f}" stroke="{LINE}" stroke-width="2"/>')
    o.append(f'<path d="M {p2[0]:.1f} {p2[1]:.1f} A {6.75 * S:.1f} {6.75 * S:.1f} 0 0 1 {q2[0]:.1f} {q2[1]:.1f}" fill="none" stroke="{LINE}" stroke-width="2"/>')
    rx, ry = px(0, 1.575)
    bx1, by = px(-0.9, 1.2)
    bx2, _ = px(0.9, 1.2)
    o.append(f'<line x1="{bx1:.1f}" y1="{by:.1f}" x2="{bx2:.1f}" y2="{by:.1f}" stroke="{WHITE}" stroke-width="3"/>')
    o.append(f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="{0.23 * S:.1f}" fill="none" stroke="{GOLD}" stroke-width="2.5"/>')
    return o


def _trim(pts, centers, r=15):
    """Recorta el inicio y el final de la flecha si tocan a un jugador."""
    pts = [list(p) for p in pts]
    for idx, nb in ((0, 1), (-1, -2)):
        x, y = pts[idx]
        if any(math.hypot(x - cx, y - cy) < 4 for cx, cy in centers):
            dx, dy = pts[nb][0] - x, pts[nb][1] - y
            L = math.hypot(dx, dy) or 1
            k = min(r, L * 0.4) / L
            pts[idx] = [x + dx * k, y + dy * k]
    return [tuple(p) for p in pts]


def arrow(a, centers=()):
    pts = _trim([px(*p) for p in a['pts']], centers)
    ty = a.get('type', 'cut')
    col = {'pass': WHITE, 'cut': GOLD, 'dribble': GOLD, 'screen': GOLD, 'shot': GOLD, 'defense': RED}.get(ty, GOLD)
    if a.get('color') == 'red':
        col = RED
    d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    dash = ' stroke-dasharray="7 6"' if ty == 'pass' else ''
    o = []
    if ty == 'dribble':
        # zigzag
        zz = [pts[0]]
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            L = math.hypot(x2 - x1, y2 - y1)
            n = max(2, int(L / 12))
            nx, ny = -(y2 - y1) / L, (x2 - x1) / L
            for k in range(1, n):
                t = k / n
                s = 5 if k % 2 else -5
                zz.append((x1 + (x2 - x1) * t + nx * s, y1 + (y2 - y1) * t + ny * s))
            zz.append((x2, y2))
        d = 'M ' + ' L '.join(f'{x:.1f} {y:.1f}' for x, y in zz)
    if a.get('from_ghost'):
        gx, gy = pts[0]
        o.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="10" fill="none" stroke="{col}" stroke-width="2" stroke-dasharray="3 3"/>')
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3"{dash} marker-end="url(#h{"r" if col == RED else ("w" if col == WHITE else "g")})"/>' if ty != 'screen' else
             f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3"/>')
    if ty == 'screen':
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        L = math.hypot(x2 - x1, y2 - y1) or 1
        nx, ny = -(y2 - y1) / L * 11, (x2 - x1) / L * 11
        o.append(f'<line x1="{x2 - nx:.1f}" y1="{y2 - ny:.1f}" x2="{x2 + nx:.1f}" y2="{y2 + ny:.1f}" stroke="{col}" stroke-width="4"/>')
    return o


def render(spec):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" font-family="Inter, Arial, sans-serif">',
         '<defs>' + ''.join(f'<marker id="h{k}" markerUnits="userSpaceOnUse" markerWidth="12" markerHeight="12" refX="10" refY="5" orient="auto" viewBox="0 0 10 10"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
                            for k, c in (('g', GOLD), ('w', WHITE), ('r', RED))) + '</defs>',
         f'<rect width="100%" height="100%" fill="#07142d"/>',
         f'<text x="{PAD}" y="24" fill="{WHITE}" font-size="16" font-weight="700">{spec.get("title", "")}</text>']
    o += court()
    for z in spec.get('zones', []):
        x, y = px(*z['at'])
        o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{z.get("r", 1.2) * S:.1f}" fill="{GOLD}" fill-opacity="0.18" stroke="{GOLD}" stroke-dasharray="4 4"/>')
        if z.get('label'):
            o.append(f'<text x="{x:.1f}" y="{y + 4:.1f}" fill="{GOLD}" font-size="11" text-anchor="middle">{z["label"]}</text>')
    for c in spec.get('cones', []):
        x, y = px(*c)
        o.append(f'<path d="M {x:.1f} {y - 8:.1f} L {x + 7:.1f} {y + 6:.1f} L {x - 7:.1f} {y + 6:.1f} z" fill="#F08A24"/>')
    centers = [px(*p['at']) for p in spec.get('players', [])]
    for a in spec.get('arrows', []):
        o += arrow(a, centers)
    for p in spec.get('players', []):
        x, y = px(*p['at'])
        if p.get('team', 'O') == 'O':
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{WHITE}" stroke="{GOLD}" stroke-width="2.5"/>')
            o.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" fill="{NAVY}" font-size="14" font-weight="700" text-anchor="middle">{p["id"]}</text>')
        else:
            o.append(f'<text x="{x:.1f}" y="{y + 6:.1f}" fill="{RED}" font-size="17" font-weight="800" text-anchor="middle">X{p["id"]}</text>')
        if p.get('ball'):
            o.append(f'<circle cx="{x + 12:.1f}" cy="{y - 11:.1f}" r="5" fill="#E8842A" stroke="{NAVY}"/>')
    o.append('</svg>')
    return '\n'.join(o)


if __name__ == '__main__':
    spec = json.load(open(sys.argv[1]))
    open(sys.argv[2], 'w').write(render(spec))
