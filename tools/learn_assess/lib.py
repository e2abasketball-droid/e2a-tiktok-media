"""Shared paths, loaders, play sampling and court-frame SVG for the E2A Learn assessment bank.

Play sampling reuses interactive/learn-iq/iq_lib.py (track interpolation + ball position), which works for both the IQ V03
plays (props format, sampled frames in scenarios.json) and the tactical play files (template/tactical/plays/*.json).
The SVG court geometry follows docs/e2a-learn/pilot-resources/court_svg.py (same metres, colours, 6.75 m arc) and adds:
full-court view when a frame reaches past half court, movement trails of the last ~1.5 s, lettered spot markers.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MAIN = '/home/user/e2a-tiktok-media'
LAB = '/home/user/wt/_lab'
OUT_DIR = os.path.join(REPO, 'docs', 'e2a-learn', 'assessments')
MEDIA_DIR = os.path.join(OUT_DIR, 'media')
BANK = os.path.join(OUT_DIR, 'bank.json')
EXAMS = os.path.join(OUT_DIR, 'exams.json')
IQ = os.path.join(REPO, 'interactive', 'learn-iq', 'scenarios.json')
LESSONS = os.path.join(REPO, 'docs', 'e2a-learn', 'pilot-resources', 'out', 'lessons.json')
CHAPTERS = os.path.join(REPO, 'docs', 'e2a-learn', 'pilot-resources', 'chapters.json')
ASSESS_OLD = os.path.join(REPO, 'docs', 'e2a-learn', 'content', 'assessments.json')
CONCEPTS = os.path.join(REPO, 'docs', 'e2a-learn', 'content', 'concepts.json')
REGISTRY = os.path.join(REPO, 'docs', 'e2a-learn', 'E2A_LEARN_REGISTRY.json')
TACT_PLAYS = [os.path.join(REPO, 'template', 'tactical', 'plays'), os.path.join(LAB, 'template', 'tactical', 'plays')]
LAB_ITEMS = os.path.join(LAB, 'tools', 'lab', 'learnlab', 'items.json')
SITUATIONS_INTERACT = [os.path.join(REPO, 'interactive', 'learn-situations', 'situations.json'),
                       '/home/user/wt/interact/interactive/learn-situations/situations.json']
# review V005: the integrated repo copy first (the academy agent's worktree no longer exists, which silently
# dropped academy_competencies and level floors on a rebuild); the old worktree path is kept as a fallback
ACADEMY = next((p for p in (os.path.join(REPO, 'docs', 'e2a-learn', 'academy', 'academy.json'),
                            '/home/user/wt/academy/docs/e2a-learn/academy/academy.json') if os.path.exists(p)),
               os.path.join(REPO, 'docs', 'e2a-learn', 'academy', 'academy.json'))
PROPS_DIRS = ['/tmp/learnreg/props_latest', '/tmp/learnreg/props_cur']
LOGO = os.path.join(MAIN, 'template', 'public', 'brand', 'e2a-logo-2026.png')

sys.path.insert(0, os.path.join(REPO, 'interactive', 'learn-iq'))
import iq_lib  # noqa: E402

LEVELS = {'L1': 'Foundation', 'L2': 'Intermediate', 'L3': 'Advanced'}
NAVY, GOLD, DEEP_GOLD, WHITE, RED, LINE = '#0B1C3D', '#C9A24D', '#A9842F', '#FFFFFF', '#E5483A', '#8FA3C7'


def jload(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def jdump(p, data):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write('\n')


def episode_ids():
    """real master ids from the registry + planned ids from academy.json when it exists"""
    ids = {e['id'] for e in jload(REGISTRY)}
    return ids


def concept_ids():
    return {c['id'] for c in jload(CONCEPTS)['concepts']}


# ------------------------------------------------------------------------------------------------- plays
_IQ = None
_TACT = {}


def iq_data():
    global _IQ
    if _IQ is None:
        _IQ = jload(IQ)
    return _IQ


def tactical_play(pid):
    if pid not in _TACT:
        for d in TACT_PLAYS:
            p = os.path.join(d, pid + '.json')
            if os.path.exists(p):
                _TACT[pid] = jload(p)
                break
        else:
            _TACT[pid] = None
    return _TACT[pid]


def frame_iq(play_id, t):
    """IQ V03 play: nearest sampled frame (15 fps) -> {pid: (x, y)}, ball (x, y), holder"""
    p = iq_data()['plays'][play_id]
    fr = min(p['frames'], key=lambda f: abs(f['t'] - t))
    return {k: (v[0], v[1]) for k, v in fr['P'].items()}, tuple(fr['B'][:2]), fr.get('h'), p


def frame_tactical(pid, t):
    play = tactical_play(pid)
    P = {k: iq_lib.pos(tr, t) for k, tr in play['tracks'].items()}
    h = iq_lib.holder(play, t)
    b = P[h] if h else iq_lib.ball_xy(play, t)
    return P, tuple(b), h, play


def frame(ref, t):
    """ref = 'iq:<E2AL-xxx/play>' or 'tac:<play id>'"""
    kind, pid = ref.split(':', 1)
    return frame_iq(pid, t) if kind == 'iq' else frame_tactical(pid, t)


def clip(ref, t0, t1, hz=10):
    """compact frames for the app's animation: [{t, P:{id:[x,y]}, B:[x,y], h}]"""
    out, n = [], max(1, int(round((t1 - t0) * hz)))
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        P, B, h, _ = frame(ref, t)
        out.append({'t': round(t, 2), 'P': {k: [round(v[0], 2), round(v[1], 2)] for k, v in P.items()},
                    'B': [round(B[0], 2), round(B[1], 2)], 'h': h})
    return out


def play_duration(ref):
    kind, pid = ref.split(':', 1)
    if kind == 'iq':
        return iq_data()['plays'][pid]['duration']
    return tactical_play(pid)['duration']


# ------------------------------------------------------------------------------------------------- svg
S, PAD, TOP = 30.0, 14, 40


def _px(x, y, y1):
    return PAD + (x + 7.5) * S, TOP + (y1 - y) * S


def frame_svg(P, ball=None, title='', trails=None, spots=None, highlight=(), y1=None, note=''):
    """P: {pid: (x, y)}; trails: {pid: [(x, y), ...]} older->newer; spots: [(label, x, y)]; highlight: pids ringed in gold.
    Never pass the answer in `highlight` for a question frame (validator checks media does not leak)."""
    ymax = max([y for _, y in P.values()] + [y for _, _, y in (spots or [])] + [0])
    y1 = y1 or (14.0 if ymax <= 14.3 else 28.0)
    W, H = 15 * S + 2 * PAD, y1 * S + TOP + PAD + (22 if note else 0)
    px = lambda x, y: _px(x, y, y1)  # noqa: E731
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}" '
         f'font-family="Inter, Arial, sans-serif" role="img" aria-label="{_esc(title or "court diagram")}">',
         '<defs><marker id="hg" markerUnits="userSpaceOnUse" markerWidth="10" markerHeight="10" refX="8" refY="5" '
         f'orient="auto" viewBox="0 0 10 10"><path d="M0,0 L10,5 L0,10 z" fill="{GOLD}"/></marker></defs>',
         f'<rect width="100%" height="100%" fill="#07142d"/>',
         f'<text x="{PAD}" y="26" fill="{WHITE}" font-size="15" font-weight="700">{_esc(title)}</text>']
    x0, y0 = px(-7.5, y1)
    o.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{15 * S:.1f}" height="{y1 * S:.1f}" fill="{NAVY}" stroke="{LINE}" stroke-width="2"/>')
    ends = [(0.0, 1)] + ([(28.0, -1)] if y1 > 14.5 else [])
    if y1 > 14.5:
        a, b = px(-7.5, 14), px(7.5, 14)
        o.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{LINE}" stroke-width="2"/>')
        c = px(0, 14)
        o.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{1.8 * S:.1f}" fill="none" stroke="{LINE}" stroke-width="2"/>')
    for base, sg in ends:
        f = lambda dy: base + sg * dy  # noqa: E731
        lx, ly = px(-2.45, max(f(0), f(5.8)))
        o.append(f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{4.9 * S:.1f}" height="{5.8 * S:.1f}" fill="#13284f" stroke="{LINE}" stroke-width="2"/>')
        cx, cy = px(0, f(5.8))
        o.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{1.8 * S:.1f}" fill="none" stroke="{LINE}" stroke-width="2"/>')
        yc = 1.575 + math.sqrt(6.75 ** 2 - 6.6 ** 2)
        for sx in (-6.6, 6.6):
            p1, p2 = px(sx, f(0)), px(sx, f(yc))
            o.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="{LINE}" stroke-width="2"/>')
        p2, q2 = px(-6.6, f(yc)), px(6.6, f(yc))
        sweep = 1 if sg > 0 else 0
        o.append(f'<path d="M {p2[0]:.1f} {p2[1]:.1f} A {6.75 * S:.1f} {6.75 * S:.1f} 0 0 {sweep} {q2[0]:.1f} {q2[1]:.1f}" fill="none" stroke="{LINE}" stroke-width="2"/>')
        rx, ry = px(0, f(1.575))
        b1, b2 = px(-0.9, f(1.2)), px(0.9, f(1.2))
        o.append(f'<line x1="{b1[0]:.1f}" y1="{b1[1]:.1f}" x2="{b2[0]:.1f}" y2="{b2[1]:.1f}" stroke="{WHITE}" stroke-width="3"/>')
        o.append(f'<circle cx="{rx:.1f}" cy="{ry:.1f}" r="{0.23 * S:.1f}" fill="none" stroke="{GOLD}" stroke-width="2.5"/>')
    for pid, pts in (trails or {}).items():
        if len(pts) < 2 or math.dist(pts[0], pts[-1]) < 0.8:
            continue
        d = 'M ' + ' L '.join('%.1f %.1f' % px(*p) for p in pts)
        col = GOLD if pid.startswith('O') else '#F08080'
        o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="0.55" stroke-width="2" stroke-dasharray="4 4"/>')
    for lab, x, y in spots or []:
        sx, sy = px(x, y)
        o.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="13" fill="{GOLD}" fill-opacity="0.22" stroke="{GOLD}" stroke-width="2" stroke-dasharray="3 3"/>')
        o.append(f'<text x="{sx:.1f}" y="{sy + 5:.1f}" fill="{GOLD}" font-size="14" font-weight="800" text-anchor="middle">{_esc(lab)}</text>')
    for pid in sorted(P):
        x, y = px(*P[pid])
        if pid in highlight:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="18" fill="none" stroke="{GOLD}" stroke-width="2.5"/>')
        if pid.startswith('O'):
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{WHITE}" stroke="{GOLD}" stroke-width="2.5"/>')
            o.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" fill="{NAVY}" font-size="13" font-weight="700" text-anchor="middle">{pid[1:]}</text>')
        else:
            o.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="{NAVY}" stroke="#F08080" stroke-width="2"/>')
            o.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" fill="#F7B0B0" font-size="12" font-weight="800" text-anchor="middle">{_esc(pid)}</text>')
    if ball:
        bx, by = px(*ball)
        o.append(f'<circle cx="{bx + 13:.1f}" cy="{by - 13:.1f}" r="5.5" fill="#E8842A" stroke="{NAVY}"/>')
    if note:
        o.append(f'<text x="{PAD}" y="{H - 8:.0f}" fill="{LINE}" font-size="11">{_esc(note)}</text>')
    o.append('</svg>')
    return '\n'.join(o)


def _esc(s):
    return str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def play_frame_svg(ref, t, title='', spots=None, highlight=(), trail_s=1.5, hide=()):
    P, B, h, _ = frame(ref, t)
    trails = {}
    for pid in P:
        pts = []
        for k in range(7):
            tt = max(0.0, t - trail_s + trail_s * k / 6)
            pts.append(frame(ref, tt)[0][pid])
        trails[pid] = pts
    P = {k: v for k, v in P.items() if k not in hide}
    # never print the play id (ids such as '...-wrong' or 'm-norelocate' would give the answer away)
    return frame_svg(P, B, title=title, trails=trails, spots=spots, highlight=highlight,
                     note=f'Freeze frame. Dashed lines = movement in the last {trail_s:.1f} s. Rim at the bottom.')
