#!/usr/bin/env python3
"""E2A Lab S2 / studio5: WHITE-LABEL a pipeline FormatReel (2D format: iq | wrongright | three) in a club's identity.

  python3 -I tools/lab/studio/whitelabel_format.py <FormatReel props.json> <brand.json> --out club_props.json [--crest lab/brands/X.png]

Input = the props written by tools/lab/pipeline/run.py (stage edit, build_format.py). Output = props for the SAME composition
FormatReel (template/src/lab/formats/entry.tsx) with its optional `skin` prop (formatskin 2026-12-21; the studio5 fork
ClubFormatReel.tsx was removed): the SAME plays, timings, overlays, titles and captions, plus
  skin       club palette for every surface (page, court board, panels, pills, accent, kicker, lower third, countdown, compare chips)
             and the club's bundled display / body fonts (club_identity.resolve: bundled fonts only)
  skin.club  name lower third (placed in a window free of captions / cards / coverage lower thirds), crest (generated FICTIONAL
         crest under template/public/lab/brands), disclaimer "DEMO CON MARCA FICTICIA" (drawn on every frame)
QC (exit 2 on ERROR): contrast of every text/overlay pair, accent distinguishable from the white overlay tone, accent never in
the red family (red = defensive errors only), no colour of the skin within RGB distance 24 of the E2A palette (navy/gold/
deep gold/navy deep + legacy theme navy/gold), no "E2A" left in on-screen text, disclaimer present, demo brands only.
`leak_ratio(image)` measures E2A-palette pixels in rendered frames (used by client_flow.py on the real MP4).
format2skin (2026-12-21): the 3D formats (mind | detail | euro, composition Format2) are white-labelled too: whitelabel() dispatches
to whitelabel_format2() -> Format2 props + `skin` (F2Skin in template/src/lab/formats2/Format2.tsx: palette, fonts, mg2 overlay
tokens, club mark, name lower third, crest on the end card, disclaimer on every frame incl. the clean twin). The 3D PLATES keep the
E2A court / kits unless they are rendered with the brand3d option (tools/lab/formats/gen_format2_plates.py --brand).
"""
import argparse
import copy
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
sys.path[:0] = [HERE, os.path.join(LAB, 'client')]
import club_identity as ci  # noqa: E402
import onboard_brand as ob  # noqa: E402

SCHEMA = 'e2a.lab.whitelabel_format/v1'
DISCLAIMER_ES = 'DEMO CON MARCA FICTICIA'
# E2A palette (CLAUDE.md rule 4 + mg/core MG + legacy src/theme.ts): must never appear in a white-labelled reel
E2A_PALETTE = {'navy': '#0B1C3D', 'navyDeep': '#060F22', 'gold': '#C9A24D', 'goldDeep': '#A9842F', 'goldLight': '#E6C374',
               'theme_navy': '#081428', 'theme_navy2': '#12294D', 'theme_gold': '#E2B33C'}
LEAK_DIST = 24          # RGB euclidean distance that counts as "the E2A colour" ...
LEAK_HUE = 25           # ... when the hue is also within 25 deg (near-blacks / greys of another hue are not the E2A navy)
PIXEL_LEAK_DIST = 14    # stricter for pixels (anti-aliasing blends pass through many colours)
DARK_TEXT = '#101010'   # neutral (hue-less) dark text: #15171A would read as the E2A navy deep
DISPLAY_W = {'Anton': 400, 'Inter': 800, 'Barlow Condensed': 800, 'Barlow Semi Condensed': 700, 'Archivo': 800, 'Archivo Black': 400, 'Inter Tight': 800}
# average uppercase glyph width / font size at the display weight (fit titles on one line; Anton = 0.47 as in FormatReel)
DISPLAY_K = {'Anton': 0.47, 'Inter': 0.72, 'Barlow Condensed': 0.48, 'Barlow Semi Condensed': 0.55, 'Archivo': 0.72, 'Archivo Black': 0.80, 'Inter Tight': 0.72}
BODY_W = {'Anton': 400, 'Inter': 600, 'Barlow Condensed': 700, 'Barlow Semi Condensed': 600, 'Archivo': 600, 'Archivo Black': 400, 'Inter Tight': 600}
FORMATS_2D = ('iq', 'wrongright', 'three')
FORMATS_3D = ('mind', 'detail', 'euro')


def dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(ob.rgb(a), ob.rgb(b))) ** 0.5


def _sat(c):
    r, g, b = ob.rgb(c)
    return (max(r, g, b) - min(r, g, b)) / max(1, max(r, g, b))


def e2a_near(c, d=LEAK_DIST):
    """-> name of the E2A colour within d (RGB) AND LEAK_HUE (hue, chromatic colours only) of c, or None"""
    hits = [(dist(c, v), k) for k, v in E2A_PALETTE.items()
            if dist(c, v) < d and _sat(c) > 0.12 and ob.hue_gap(c, v) < LEAK_HUE]
    return min(hits)[1] if hits else None


def darken_until(c, ok, toward='#000000', steps=12):
    for i in range(steps + 1):
        x = ob.mix(c, toward, i / steps * 0.9)
        if ok(x):
            return x
    return ob.mix(c, toward, 0.9)


def away_from_e2a(c):
    """nudge a colour (lighter, then darker) until it is not an E2A palette colour"""
    if not e2a_near(c):
        return c
    for k in (0.12, 0.2, 0.3, 0.4):
        for tgt in ('#FFFFFF', '#000000'):
            x = ob.mix(c, tgt, k)
            if not e2a_near(x):
                return x
    return c


def hexes(obj):
    return re.findall(r'#[0-9A-Fa-f]{6}\b', json.dumps(obj))


def derive_skin(ident, brand):
    """club identity + resolved brand -> FormatSkin (all hex, see FormatReel.tsx FormatSkin) + qc rows + issues"""
    issues = []
    idc = ident['palette']['identity']
    # page background: the club colour taken deep (white text >= 10:1)
    def reads(c, x):
        return ob.contrast(c, x) >= 3 and ob.contrast(c, '#FFFFFF') >= 1.25 and not ob.is_red_family(c)
    # deepen the club colour until white reads (>= 7) AND, when possible, one of the two brand colours reads on it as accent
    court = darken_until(idc, lambda x: ob.contrast('#FFFFFF', x) >= 7 and any(reads(c, x) for c in (brand['secondary'], brand['primary'])))
    if ob.contrast(court, '#000000') < 1.6:   # went to black: keep the club colour, the accent search below widens
        court = darken_until(idc, lambda x: ob.contrast('#FFFFFF', x) >= 7)
    court = away_from_e2a(court)
    bg_deep = away_from_e2a(darken_until(ob.mix(court, '#000000', 0.5), lambda x: ob.contrast('#FFFFFF', x) >= 12))
    bg = court
    # 2D court board = the club colour (dark enough for white lines / white overlays >= 7:1), page = the same colour deeper
    # accent (gold tone replacement): first brand colour that reads on the court, is not white-like, not red, not E2A
    cands = [brand['secondary'], brand['primary'], ident['palette']['overlay_accent'], ident['palette']['accent']]
    cands += [ob.mix(c, t, k) for c in cands[:2] for k in (0.2, 0.35, 0.5) for t in ('#FFFFFF', '#000000')]

    def accent_ok(c):
        return (ob.contrast(c, court) >= 3 and ob.contrast(c, '#FFFFFF') >= 1.25 and not ob.is_red_family(c)
                and ob.hue_gap(c, brand['error']) >= 20 and not e2a_near(c))
    accent = next((c for c in cands if accent_ok(c)), None)
    if accent is None:
        accent = brand['secondary']
        issues.append(('ERROR', 'accent', f'no club colour reads on the court {court} and stays distinct from white / red / E2A'))
    elif accent != brand['secondary']:
        issues.append(('WARN', 'accent', f'accent {brand["secondary"]} -> {accent} (court readability / white distance / red / E2A)'))
    accent_deep = away_from_e2a(ob.mix(accent, '#000000', 0.3))
    on_accent = ci.best(['#FFFFFF', DARK_TEXT, bg_deep], [accent])
    on_white = bg_deep if ob.contrast(bg_deep, '#FFFFFF') >= 7 else DARK_TEXT
    panel_hex = away_from_e2a(ob.mix(court, '#000000', 0.2))
    r, g, b = ob.rgb(panel_hex)
    # title ink: light brand primaries (cream, bone) become the title colour, otherwise white
    ink = brand['primary'] if ob.is_light(brand['primary']) and ob.contrast(brand['primary'], bg_deep) >= 7 else '#FFFFFF'
    defence = brand['defence']
    if ob.contrast(defence, court) < 3:
        defence = darken_until(defence, lambda x: ob.contrast(x, court) >= 3, toward='#FFFFFF')
        issues.append(('WARN', 'defence', f'defence {brand["defence"]} -> {defence} (reads on the court)'))
    disp, body = ident['fonts']['display'], ident['fonts']['body']
    skin = {'bg': bg, 'bgDeep': bg_deep, 'panel': f'rgba({r},{g},{b},0.93)', 'panelHex': panel_hex, 'accent': accent, 'accentDeep': accent_deep,
            'onAccent': on_accent, 'ink': ink, 'muted': 'rgba(255,255,255,0.74)', 'onWhite': on_white, 'error': brand['error'],
            'display': f'"{disp}", Impact, sans-serif', 'displayW': DISPLAY_W.get(disp, 400), 'displayK': DISPLAY_K.get(disp, 0.6), 'body': f'"{body}", Arial, sans-serif',
            'bodyW': BODY_W.get(body, 600), 'upper': True,
            'board': {'primary': court, 'secondary': accent, 'ink': '#FFFFFF', 'defence': defence, 'error': brand['error'], 'body': f'"{body}", Arial, sans-serif'}}
    qc = [('title_ink_on_page', ob.contrast(ink, bg_deep), 7), ('white_caption_on_page', ob.contrast('#FFFFFF', bg_deep), 7),
          ('white_text_on_panel', ob.contrast('#FFFFFF', panel_hex), 4.5), ('court_lines_white', ob.contrast('#FFFFFF', court), 4.5),
          ('accent_on_court', ob.contrast(accent, court), 3), ('accent_vs_white_tone', ob.contrast(accent, '#FFFFFF'), 1.25),
          ('text_on_accent', ob.contrast(on_accent, accent), 4.5), ('text_on_white_pill', ob.contrast(on_white, '#FFFFFF'), 4.5),
          ('defence_on_court', ob.contrast(defence, court), 3), ('accent_vs_error_hue', ob.hue_gap(accent, brand['error']), 20)]
    qc = [{'check': c, 'value': round(v, 2), 'min': m, 'pass': v >= m} for c, v, m in qc]
    for q in qc:
        if not q['pass']:
            issues.append(('ERROR', q['check'], f"{q['value']} < {q['min']}"))
    if ob.is_red_family(accent):
        issues.append(('ERROR', 'accent_red', f'accent {accent} is red family (reserved for defensive errors)'))
    leaks = sorted({(c.upper(), e2a_near(c)) for c in hexes({k: v for k, v in skin.items() if k != 'error'}) if e2a_near(c)})
    for c, k in leaks:
        issues.append(('ERROR', 'e2a_palette_leak', f'skin colour {c} is the E2A {k}'))
    return skin, qc, issues


def free_window(props, dur=2.2, start=0.35):
    """first window of `dur` s with no caption, cards, coverage lower third or compare (the club lower third goes there)"""
    busy = [(c['start'], c['end']) for c in props['captions']] + [(c['start'], c['end']) for c in props['cards']]
    busy += [(c['start'], c['end']) for c in props['lowerThirds']]
    if props.get('compare'):
        busy.append((props['compare']['start'], props['compare']['end']))
    t = start
    end = props['duration'] - 0.2
    while t + dur <= end:
        clash = [b for b in busy if b[0] < t + dur and b[1] > t]
        if not clash:
            return round(t, 2), round(t + dur, 2)
        t = max(b[1] for b in clash) + 0.1
    return None


def whitelabel(props, brand, crest=None, overrides=None):
    """FormatReel props + brand JSON -> (skinned FormatReel props, report, identity). Pure (no rendering).
    The club block lives in P['skin']['club'] (FormatReel also still reads a legacy top-level P['club'])."""
    if not brand.get('is_demo', True):
        raise ValueError('whitelabel_format.py builds FICTIONAL demo identities only (is_demo true); a real club needs written authorisation')
    if props.get('format') in FORMATS_3D:
        return whitelabel_format2(props, brand, crest, overrides)
    if props.get('format') not in FORMATS_2D:
        raise ValueError(f"format {props.get('format')!r} is not a 2D FormatReel format {FORMATS_2D}")
    ident, rb = ci.resolve(brand, overrides or {})
    skin, qc, issues = derive_skin(ident, rb)
    P = copy.deepcopy(props)
    short = brand['short'].upper()
    replaced = 0
    for key in ('titles', 'captions', 'lowerThirds'):
        for s in P.get(key, []):
            for f in ('text', 'kicker', 'title'):
                if isinstance(s.get(f), str) and re.search(r'\bE2A\b', s[f]):
                    s[f] = re.sub(r'\bE2A\b', short, s[f])
                    replaced += 1
    win = free_window(P) or free_window(P, dur=1.4)
    lt = None
    if not win and P['captions']:
        # no free window: the club lower third takes the opening (0.35-2.15 s) and the first caption starts after it
        c0 = min(P['captions'], key=lambda c: c['start'])
        if c0['end'] - 2.15 >= 1.0:
            win = (0.35, 2.15)
            c0['start'] = 2.15
            issues.append(('WARN', 'club_lower_third', f"opening window used: first caption trimmed to {2.15}-{round(c0['end'], 2)} s"))
    if win:
        lt = {'kicker': {'club': 'CLUB TACTICS', 'academy': 'ACADEMY LAB', 'school': 'SCHOOL TEAM'}.get(rb['v2'].get('kind', 'club'), 'TACTICS'),
              'title': brand['name'].upper(), 'start': win[0], 'end': win[1]}
    else:
        issues.append(('WARN', 'club_lower_third', 'no 2.2 s window free of captions / cards / lower thirds: the club name stays in the top mark only'))
    disclaimer = f"{DISCLAIMER_ES} · {ident['disclaimer'] or 'concept identity'}"
    P.pop('club', None)
    P['skin'] = dict(skin, club={'client_id': brand['client_id'], 'name': brand['name'], 'short': short, 'crest': crest, 'disclaimer': disclaimer,
                                 'lowerThird': lt})
    P['id'] = f"wl-{brand['client_id'].lower()}-{props['id']}"[:120]
    P.setdefault('meta', {})['whitelabel'] = {'schema': SCHEMA, 'client_id': brand['client_id'], 'source_id': props['id']}
    if crest and not os.path.exists(os.path.join(REPO, 'template', 'public', crest)):
        issues.append(('ERROR', 'crest', f'{crest} not found under template/public'))
    texts = ' '.join(str(s.get(f, '')) for k in ('titles', 'captions', 'lowerThirds') for s in P.get(k, []) for f in ('text', 'kicker', 'title'))
    if re.search(r'\bE2A\b', texts):
        issues.append(('ERROR', 'e2a_text', 'on-screen text still says E2A'))
    if DISCLAIMER_ES not in P['skin']['club']['disclaimer']:
        issues.append(('ERROR', 'disclaimer', 'disclaimer missing'))
    status = 'ERROR' if any(l == 'ERROR' for l, _, _ in issues) else 'WARN' if issues else 'PASS'
    rep = {'schema': SCHEMA, 'status': status, 'client_id': brand['client_id'], 'name': brand['name'], 'format': props['format'],
           'source_id': props['id'], 'duration_s': props['duration'], 'skin': skin, 'qc': qc, 'club_lower_third': lt,
           'e2a_text_replaced': replaced, 'disclaimer': disclaimer, 'identity_status': ident['status'],
           'issues': [{'level': l, 'check': c, 'note': n} for l, c, n in issues]}
    return P, rep, ident


F2_TEXT = (('titles', ('title', 'kicker')), ('subs', ('text',)), ('cards', ('title', 'kicker', 'sub')), ('readouts', ('label',)),
           ('overlays', ('label',)))
MOTTO = 'MORE THAN A GAME'      # the E2A motto (end card sub of build_format2): never on a club reel


def f2_free_window(props, dur=1.6, start=0.3):
    """first window of `dur` s free of titles, readouts, opening / lower cards, freeze tags and the end card (club lower third, top band)"""
    busy = [(x['t0'], x['t1']) for x in props.get('titles', [])] + [(x['t0'], x['t1']) for x in props.get('readouts', []) or []]
    busy += [(c['t0'], c['t1']) for c in props.get('cards', []) or []]
    busy += [(s['t0'], s['t1']) for s in props['segs'] if s.get('freezeTag')]
    end = min([c['t0'] for c in props.get('cards', []) or [] if c['type'] == 'end'] + [props['duration']]) - 0.1
    t = start
    while t + dur <= end:
        clash = [b for b in busy if b[0] < t + dur + 0.05 and b[1] > t - 0.05]
        if not clash:
            return round(t, 2), round(t + dur, 2)
        t = max(b[1] for b in clash) + 0.1
    return None


def whitelabel_format2(props, brand, crest=None, overrides=None):
    """Format2 props (mind | detail | euro, build_format2) + brand JSON -> (skinned Format2 props, report, identity). Pure."""
    if not brand.get('is_demo', True):
        raise ValueError('whitelabel_format2 builds FICTIONAL demo identities only (is_demo true)')
    if props.get('format') not in FORMATS_3D or 'segs' not in props:
        raise ValueError(f"not Format2 props (format {props.get('format')!r}, needs segs): use whitelabel() for FormatReel")
    ident, rb = ci.resolve(brand, overrides or {})
    sk, qc, issues = derive_skin(ident, rb)
    P = copy.deepcopy(props)
    short = brand['short'].upper()
    replaced = 0
    tagline = ((brand.get('v2') or {}).get('tagline') or brand['name']).upper()
    for key, fields in F2_TEXT:
        for s in P.get(key, []) or []:
            for f in fields:
                v = s.get(f)
                if not isinstance(v, str):
                    continue
                if v.strip().upper() == MOTTO:
                    s[f] = tagline
                    replaced += 1
                elif re.search(r'\bE2A\b', v):
                    s[f] = re.sub(r'\bE2A\b', short, v)
                    replaced += 1
    if isinstance(P.get('tag'), str) and re.search(r'\bE2A\b', P['tag']):
        P['tag'] = re.sub(r'\bE2A\b', short, P['tag'])
    win = f2_free_window(P) or f2_free_window(P, dur=1.2)
    lt = None
    if win:
        lt = {'kicker': {'club': 'CLUB TACTICS', 'academy': 'ACADEMY LAB', 'school': 'SCHOOL TEAM'}.get(rb['v2'].get('kind', 'club'), 'TACTICS'),
              'title': brand['name'].upper(), 't0': win[0], 't1': win[1], 'y': 230}
    else:
        issues.append(('WARN', 'club_lower_third', 'no 1.2 s window free of titles / cards / readouts / freeze tags: club name in the top mark only'))
    disclaimer = f"{DISCLAIMER_ES} · {ident['disclaimer'] or 'concept identity'}"
    r, g, b = ob.rgb(sk['bgDeep'])
    light = away_from_e2a(ob.mix(sk['accent'], '#FFFFFF', 0.3))
    f2 = {'bgDeep': sk['bgDeep'], 'gradeRgb': f'{r},{g},{b}', 'accent': sk['accent'], 'onAccent': sk['onAccent'], 'ink': sk['ink'], 'soft': '#FFFFFF',
          'panel': sk['panel'], 'error': sk['error'], 'display': sk['display'], 'displayW': sk['displayW'], 'displayK': sk['displayK'], 'body': sk['body'],
          'bodyW': sk['bodyW'], 'upper': True, 'board': {k: v for k, v in sk['board'].items() if k != 'error'},
          'mg': {'navy': sk['onAccent'], 'navyDeep': sk['bgDeep'], 'gold': sk['accent'], 'goldDeep': sk['accentDeep'], 'goldLight': light,
                 'red': sk['error'], 'display': sk['display'], 'body': sk['body']},
          'club': {'client_id': brand['client_id'], 'name': brand['name'], 'short': short, 'crest': crest, 'disclaimer': disclaimer, 'lowerThird': lt}}
    P['skin'] = f2
    P['tag'] = (P.get('tag') or '').replace('LAB PROTOTYPE', 'DEMO') or None
    P.setdefault('meta', {})
    P['meta'] = dict(P['meta'] or {}, whitelabel={'schema': SCHEMA, 'client_id': brand['client_id'], 'source_format': props['format'],
                                                   'plates': 'E2A court/kits unless rendered with gen_format2_plates.py --brand'})
    if crest and not os.path.exists(os.path.join(REPO, 'template', 'public', crest)):
        issues.append(('ERROR', 'crest', f'{crest} not found under template/public'))
    texts = ' '.join(str(s.get(f, '')) for k, fs in F2_TEXT for s in P.get(k, []) or [] for f in fs) + ' ' + str(P.get('tag') or '')
    if re.search(r'\bE2A\b', texts) or MOTTO in texts.upper():
        issues.append(('ERROR', 'e2a_text', 'on-screen text still says E2A / the E2A motto'))
    leaks = sorted({(c.upper(), e2a_near(c)) for c in hexes({k: v for k, v in f2.items() if k not in ('error', 'club')}) if e2a_near(c)})
    for c, k in leaks:
        issues.append(('ERROR', 'e2a_palette_leak', f'skin colour {c} is the E2A {k}'))
    status = 'ERROR' if any(l == 'ERROR' for l, _, _ in issues) else 'WARN' if issues else 'PASS'
    rep = {'schema': SCHEMA, 'status': status, 'client_id': brand['client_id'], 'name': brand['name'], 'format': props['format'],
           'composition': 'Format2', 'source_id': (props.get('play') or {}).get('id'), 'duration_s': props['duration'], 'skin': sk, 'skin_f2': f2,
           'qc': qc, 'club_lower_third': lt, 'e2a_text_replaced': replaced, 'disclaimer': disclaimer, 'identity_status': ident['status'],
           'plates_note': 'the 3D plates (court, kits, stands) carry the E2A look unless rendered with gen_format2_plates.py --brand',
           'issues': [{'level': l, 'check': c, 'note': n} for l, c, n in issues]}
    return P, rep, ident


def club_of(props):
    """the club block of skinned FormatReel props (skin.club; legacy studio5 props: top-level club) or None"""
    return (props.get('skin') or {}).get('club') or props.get('club')


def leak_ratio(img, d=PIXEL_LEAK_DIST, palette=None):
    """share of pixels that are an E2A palette colour (within d RGB, same hue +-LEAK_HUE, chromatic). img = PIL image or path."""
    import numpy as np
    from PIL import Image
    im = Image.open(img) if isinstance(img, str) else img
    a = np.asarray(im.convert('RGB'), dtype=np.float64).reshape(-1, 3)
    mx, mn = a.max(1), a.min(1)
    sat = (mx - mn) / np.maximum(1, mx)

    def hue(arr):
        r, g, b = arr[:, 0], arr[:, 1], arr[:, 2]
        return (np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) + 360) % 360
    h = hue(a)
    hit = np.zeros(len(a), dtype=bool)
    per = {}
    for k, v in (palette or E2A_PALETTE).items():
        c = np.array(ob.rgb(v), dtype=np.float64)
        hc = hue(c[None])[0]
        gap = np.abs((h - hc + 180) % 360 - 180)
        m = (((a - c) ** 2).sum(1) < d * d) & (sat > 0.12) & (gap < LEAK_HUE)
        per[k] = int(m.sum())
        hit |= m
    return float(hit.mean()), per


GOLD_KEYS = ('gold', 'goldDeep', 'goldLight', 'theme_gold')
GOLD_MAX = 0.001    # gold is distinctive: > 0.1 % of a frame = a real leak (pills, rules, kicker, cards)
NAVY_MAX = 0.02     # navy is near-black: h264 shifts very dark club colours toward it; a real leak = the page (> 30 %)


def leak_split(img):
    """-> {'gold': share, 'navy': share, 'pass': bool} for one frame"""
    from PIL import Image
    im = Image.open(img) if isinstance(img, str) else img
    g, _ = leak_ratio(im, palette={k: v for k, v in E2A_PALETTE.items() if k in GOLD_KEYS})
    nv, _ = leak_ratio(im, palette={k: v for k, v in E2A_PALETTE.items() if k not in GOLD_KEYS})
    return {'gold': round(g, 6), 'navy': round(nv, 6), 'pass': g < GOLD_MAX and nv < NAVY_MAX}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('props'); ap.add_argument('brand'); ap.add_argument('--out', required=True)
    ap.add_argument('--crest', help='staticFile path (default lab/brands/<client_id>_crest.png)')
    ap.add_argument('--overrides', help='club_identity overrides JSON')
    a = ap.parse_args(argv)
    brand = json.load(open(a.brand))
    crest = a.crest or f"lab/brands/{brand['client_id']}_crest.png"
    try:
        P, rep, _ = whitelabel(json.load(open(a.props)), brand, crest, json.load(open(a.overrides)) if a.overrides else None)
    except ValueError as e:
        print('ERROR', e, file=sys.stderr)
        return 2
    json.dump(P, open(a.out, 'w'))
    json.dump(rep, open(os.path.splitext(a.out)[0] + '.report.json', 'w'), indent=1)
    print(f"{rep['client_id']} {rep['format']}: {rep['status']} · accent {rep['skin']['accent']} · court {rep['skin']['board']['primary']} · "
          f"{len(rep['issues'])} issue(s) -> {a.out}")
    return 2 if rep['status'] == 'ERROR' else 0


if __name__ == '__main__':
    sys.exit(main())
