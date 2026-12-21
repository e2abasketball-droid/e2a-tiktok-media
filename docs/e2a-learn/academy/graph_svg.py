"""Dependency graph of the E2A Learn academy as a standalone SVG (brand colours: navy #0B1C3D, gold #C9A24D,
deep gold #A9842F, white; Anton + Inter with system fallbacks). Masters = white-outlined cards, new lessons = gold cards.
Edges = prerequisites (from the prerequisite to the lesson that needs it)."""
from xml.sax.saxutils import escape

NAVY, GOLD, DGOLD, WHITE = '#0B1C3D', '#C9A24D', '#A9842F', '#FFFFFF'
COL_W, NODE_W, NODE_H, GAP_X, GAP_Y, PER_ROW = 830, 146, 44, 10, 12, 5
TOP, LEFT, MOD_HEAD = 150, 40, 30


def short(t, n=24):
    return t if len(t) <= n else t[:n - 1].rstrip() + '\u2026'


def layout(academy):
    pos, bands = {}, []
    heights = []
    for li, L in enumerate(academy['levels']):
        x0 = LEFT + li * COL_W
        y = TOP
        for m in L['modules']:
            rows = (len(m['lessons']) + PER_ROW - 1) // PER_ROW
            bands.append((x0, y, m))
            for i, lid in enumerate(m['lessons']):
                r, c = divmod(i, PER_ROW)
                pos[lid] = (x0 + 10 + c * (NODE_W + GAP_X), y + MOD_HEAD + r * (NODE_H + GAP_Y))
            y += MOD_HEAD + rows * (NODE_H + GAP_Y) + 22
        heights.append(y)
    return pos, bands, max(heights) + 70


def render(academy):
    lessons = {l['id']: l for l in academy['lessons']}
    pos, bands, H = layout(academy)
    W = LEFT * 2 + COL_W * 3 - 40
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
         'font-family="Inter, Helvetica, Arial, sans-serif">' % (W, H, W, H),
         '<rect width="100%%" height="100%%" fill="%s"/>' % NAVY,
         '<defs><marker id="arr" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" '
         'orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="%s" fill-opacity="0.8"/></marker></defs>' % GOLD,
         '<text x="%d" y="56" font-family="Anton, Impact, sans-serif" font-size="40" fill="%s" '
         'letter-spacing="1">E2A LEARN \u00b7 ACADEMY STRUCTURE \u00b7 PREREQUISITE GRAPH</text>' % (LEFT, WHITE),
         '<text x="%d" y="86" font-size="16" fill="%s">Level by knowledge required. Arrows go from a prerequisite '
         'to the lesson that needs it. White cards = existing masters (60) \u00b7 gold cards = new planned lessons '
         '(%d). REVIEW_REQUIRED (coach).</text>' % (LEFT, GOLD, sum(1 for x in lessons if x[5] == 'N'))]
    for li, L in enumerate(academy['levels']):
        x0 = LEFT + li * COL_W
        o.append('<text x="%d" y="128" font-family="Anton, Impact, sans-serif" font-size="26" fill="%s">%s \u00b7 %s'
                 '</text>' % (x0, GOLD, L['id'], escape(L['name'].upper())))
        o.append('<text x="%d" y="128" font-size="14" fill="%s" text-anchor="end">%d masters + %d new \u00b7 ~%sh '
                 '\u00b7 %s</text>' % (x0 + PER_ROW * (NODE_W + GAP_X) + 10, WHITE, L['masters'], L['new_lessons'], L['est_hours'],
                                       L['final_assessment']))
    for x0, y, m in bands:
        rows = (len(m['lessons']) + PER_ROW - 1) // PER_ROW
        h = MOD_HEAD + rows * (NODE_H + GAP_Y) + 4
        o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="%s" fill-opacity="0.06" stroke="%s" '
                 'stroke-opacity="0.35"/>' % (x0, y, PER_ROW * (NODE_W + GAP_X) + 10, h, WHITE, DGOLD))
        o.append('<text x="%d" y="%d" font-size="13" font-weight="700" fill="%s">%s \u00b7 %s</text>' % (
            x0 + 10, y + 20, GOLD, m['id'], escape(m['name'])))
    # edges under nodes
    for l in academy['lessons']:
        x2, y2 = pos[l['id']]
        for p in l['prerequisites']:
            x1, y1 = pos[p]
            sx, sy = x1 + NODE_W / 2, y1 + NODE_H
            ex, ey = x2 + NODE_W / 2, y2
            if abs(y1 - y2) < 4:  # same row: arc above the cards so the edge never crosses a card
                sx, sy, ex, ey = x1 + NODE_W / 2, y1, x2 + NODE_W / 2, y2
                lift = 14 + 0.05 * abs(ex - sx)
                o.append('<path d="M%.0f,%.0f C%.0f,%.0f %.0f,%.0f %.0f,%.0f" fill="none" stroke="%s" '
                         'stroke-opacity="0.38" stroke-width="1.3" marker-end="url(#arr)"/>' % (
                             sx, sy, sx, sy - lift, ex, ey - lift, ex, ey, GOLD))
                continue
            if ey < sy:
                sy, ey = y1, y2 + NODE_H
            mid = (sy + ey) / 2
            o.append('<path d="M%.0f,%.0f C%.0f,%.0f %.0f,%.0f %.0f,%.0f" fill="none" stroke="%s" '
                     'stroke-opacity="0.38" stroke-width="1.3" marker-end="url(#arr)"/>' % (
                         sx, sy, sx, mid, ex, mid, ex, ey, GOLD))
    for lid, (x, y) in pos.items():
        l = lessons[lid]
        new = lid[5] == 'N'
        fill, stroke, tc = (GOLD, DGOLD, NAVY) if new else (NAVY, WHITE, WHITE)
        o.append('<g><title>%s %s (%s, cat %s)</title>' % (lid, escape(l['title']), l['level'], l['category']))
        o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="6" fill="%s" stroke="%s" stroke-width="1.4"/>' % (
            x, y, NODE_W, NODE_H, fill, stroke))
        o.append('<text x="%d" y="%d" font-size="11" font-weight="700" fill="%s">%s \u00b7 %s</text>' % (
            x + 7, y + 17, tc if new else GOLD, lid.replace('E2AL-', ''), l['category']))
        o.append('<text x="%d" y="%d" font-size="10.5" fill="%s">%s</text></g>' % (
            x + 7, y + 34, tc, escape(short(l['title']))))
    o.append('<text x="%d" y="%d" font-size="12" fill="%s">Categories: A IQ fundamentals \u00b7 B individual offense '
             '\u00b7 C team offense \u00b7 D individual defense \u00b7 E team defense \u00b7 F positions/roles \u00b7 '
             'G collective intelligence &amp; mindset. Source: docs/e2a-learn/academy/academy.json</text>' % (
                 LEFT, H - 28, WHITE))
    o.append('</svg>')
    return '\n'.join(o) + '\n'
