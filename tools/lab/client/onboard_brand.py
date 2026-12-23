#!/usr/bin/env python3
"""E2A Lab Client Studio (Wave D, 2026-12-20): brand ONBOARDING CLI.

From a handful of inputs (name, short name, type, 1-3 hex colours, optional logo PNG, tone keyword) it writes:
  <out>/<ID>.json            validated BrandConfig + v2 block (template/src/lab/brandkit.ts shape)
  <out>/preflight/<ID>.preflight.json  machine report (every check, every auto-fix, every problem)
  <out>/preflight/<ID>.preflight.md    the same as a short human report
  <crest-dir>/<ID>_crest.png generated crest (tools/lab/make_brand_crest.py) when no logo is given

  python3 -I tools/lab/client/onboard_brand.py --name "Kestrel Bay College Basketball" --short KB --type academy \
      --colors "#123F35,#8FD3E8" --tone community [--logo path.png] [--id DEMO_W_D_SCHOOL] [--out template/src/lab/brands]

Rules enforced (owner rules + Lab P10 brand QC):
- WCAG contrast: ink on primary >= 4.5 (body text), accent on primary >= 3 (large text), number on jersey >= 3,
  home vs auto rival kit >= 3, text on identity tile >= 3 (same checks as template/scripts/lab-brand-qc.mts, which is also
  CALLED at the end as the authority unless --skip-ts-qc).
- Red is reserved for DEFENSIVE ERRORS: an accent (drives rings / pass lanes) in the red family is an ERROR; a red-family
  identity is a WARN and must stay clearly apart from the error colour.
- Court: identity (key paint) and accent (3D overlays) must read on the parquet; the floor stain is auto-picked if needed.
- Logo: authorised logos only (a real client needs --logo-authorised); size / transparency / padding / contrast checks.
- Fictional demos (default): names that contain a real league / club are refused; every demo renders the
  "Concept identity, not a real ..." label (brandv2/look.ts) and is_demo = true.
The derivation is a Python port of template/src/lab/brandDerive.ts (identityColour, accentColour, deriveBrand3D.qc).
Exit code: 0 = no ERROR (JSON written), 2 = ERROR (JSON not written unless --force), 1 = bad usage."""
import argparse, colorsys, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
TEMPLATE = os.path.join(ROOT, 'template')
PUB = os.path.join(TEMPLATE, 'public')

# ---------------------------------------------------------------- colour maths (port of brandkit.ts / brandDerive.ts)
HEX_RE = re.compile(r'^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$')

def norm_hex(h):
    m = HEX_RE.match(h.strip())
    if not m:
        return None
    s = m.group(1)
    if len(s) == 3:
        s = ''.join(c * 2 for c in s)
    return '#' + s.upper()

def rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]
def to_hex(c): return '#' + ''.join('%02X' % max(0, min(255, round(v))) for v in c)
def mix(a, b, k): return to_hex([x + (y - x) * k for x, y in zip(rgb(a), rgb(b))])

def rel_lum(h):
    c = [v / 255 for v in rgb(h)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]

def contrast(a, b):
    x, y = sorted([rel_lum(a), rel_lum(b)], reverse=True)
    return (x + 0.05) / (y + 0.05)

def is_light(h): return contrast(h, '#000000') > 9           # brandDerive.isLight
def identity_colour(b): return b['secondary'] if is_light(b['primary']) else b['primary']
def accent_colour(b): return b['primary'] if is_light(b['primary']) else b['secondary']

def hsv(h):
    r, g, bl = [v / 255 for v in rgb(h)]
    hh, s, v = colorsys.rgb_to_hsv(r, g, bl)
    return hh * 360, s, v

def hue_gap(a, b):
    (h1, s1, _), (h2, s2, _) = hsv(a), hsv(b)
    if s1 < 0.12 or s2 < 0.12:
        return 180.0
    d = abs(h1 - h2)
    return min(d, 360 - d)

def is_red_family(h):
    """red / crimson / scarlet: the colour family the owner reserves for defensive errors"""
    hh, s, v = hsv(h)
    return (hh >= 345 or hh <= 12) and s >= 0.5 and v >= 0.45

RIVAL_LIGHT = '#ECEAE4'   # deriveBrand3D rival kits (neutral, never red)
RIVAL_DARK = '#2E323A'
INK_LIGHT, INK_DARK = '#FFFFFF', '#15171A'
FLOORS = {'maple': '#B77C49', 'ash': '#CFB491', 'ebony': '#473229'}   # mid tone of Court3D.tsx parquet stains
E2A_PALETTE = {'navy': '#0B1C3D', 'gold': '#C9A24D'}
ERROR_ON_DARK, ERROR_ON_LIGHT = '#E04A3F', '#C2412D'

def derive_qc(b):
    """Python port of deriveBrand3D(...).qc + the two extra checks of lab-brand-qc.mts"""
    jersey = identity_colour(b); acc = accent_colour(b)
    dark = not is_light(jersey)
    num = sorted([b['ink'], acc, '#F4F1EA', INK_DARK], key=lambda c: -contrast(c, jersey))[0]
    rival = RIVAL_LIGHT if dark else RIVAL_DARK
    deep = mix(jersey, '#000000', 0.45 if dark else 0.7)
    navy = jersey if dark else deep
    on_id = INK_LIGHT if contrast(INK_LIGHT, jersey) >= contrast(INK_DARK, jersey) else INK_DARK
    rows = [('number_on_jersey', contrast(num, jersey), 3), ('home_vs_rival_jersey', contrast(jersey, rival), 3),
            ('accent_on_theme_navy', contrast(acc, navy), 2), ('ink_on_primary', contrast(b['ink'], b['primary']), 4.5),
            ('text_on_identity_tile', contrast(on_id, jersey), 3), ('accent_text_on_primary (large)', contrast(b['secondary'], b['primary']), 3)]
    return [{'check': c, 'value': round(v, 2), 'min': m, 'pass': v >= m} for c, v, m in rows]

# ---------------------------------------------------------------- presets
FONT_STACK = {'Anton': 'Anton, Impact, sans-serif', 'Inter': 'Inter, Arial, sans-serif'}
def stack(fam, fallback):
    return FONT_STACK.get(fam) or f'"{fam}", {fallback}, sans-serif'

TONES = {  # tone keyword -> v2 presentation preset (only bundled fonts, only existing layouts)
    'matchday':      dict(display_font='Anton', body_font='Inter', intro='arena', outro='arena', scoreboard='block', crest_shape='shield', accent_weight='bold'),
    'development':   dict(display_font='Barlow Condensed', body_font='Barlow Semi Condensed', intro='grid', outro='grid', scoreboard='pill', crest_shape='roundsquare', accent_weight='regular'),
    'institutional': dict(display_font='Archivo', body_font='Inter', intro='institutional', outro='institutional', scoreboard='minimal', crest_shape='circle', accent_weight='light'),
    'campaign':      dict(display_font='Archivo Black', body_font='Inter Tight', intro='campaign', outro='campaign', scoreboard='slash', crest_shape='hexagon', accent_weight='bold'),
    'community':     dict(display_font='Inter Tight', body_font='Inter', intro='grid', outro='institutional', scoreboard='block', crest_shape='shield', accent_weight='regular'),
}
TONE_ALIASES = {'loud': 'matchday', 'arena': 'matchday', 'pro': 'matchday', 'growth': 'development', 'training': 'development',
                'youth': 'development', 'educational': 'institutional', 'official': 'institutional', 'education': 'institutional',
                'dynamic': 'campaign', 'cinematic': 'campaign', 'bold': 'campaign', 'school': 'community', 'league': 'community',
                'grassroots': 'community', 'friendly': 'community'}
TYPE_DEFAULT_TONE = {'club': 'matchday', 'academy': 'development', 'federation': 'institutional', 'brand': 'campaign',
                     'league': 'matchday', 'school': 'community'}   # league / school: Wave F (opt-in types)
TYPE_COPY = {  # original, generic copy; every field can be overridden on the command line
    'club': ('Matchday tactics', 'Built on our floor.', 'Next home game: be loud'),
    'academy': ('Player development', 'Every rep has a reason.', 'Train this read this week'),
    'federation': ('Coaching education', 'One language for every coach.', 'Coaching education resource'),
    'brand': ('Campaign', 'Play the smarter game.', 'See the read. Make the play.'),
    'league': ('League tactics', 'One league. One way to read the game.', 'Spot this read this weekend'),
    'school': ('School basketball programme', 'Learn it in class. Play it on court.', 'Run this read at Friday practice'),
}
KINDS = ' | '.join(TYPE_COPY)
# real leagues / clubs / bodies a FICTIONAL demo must never be named after (not exhaustive: a safety net, not a TM check)
REAL_NAMES = ['real madrid', 'barcelona', 'barca', 'barça', 'baskonia', 'unicaja', 'valencia basket', 'joventut', 'manresa',
              'olympiacos', 'panathinaikos', 'fenerbahce', 'efes', 'maccabi', 'partizan', 'crvena zvezda', 'red star', 'zalgiris',
              'virtus', 'olimpia milano', 'armani', 'as monaco', 'asvel', 'bayern', 'alba berlin', 'lakers', 'celtics', 'warriors',
              'bulls', 'knicks', 'spurs', 'heat', 'sydney kings', 'melbourne united', 'perth wildcats', 'brisbane bullets',
              'adelaide 36ers', 'illawarra hawks', 'tasmania jackjumpers', 'new zealand breakers', 'south east melbourne phoenix',
              'cairns taipans', 'nba', 'wnba', 'euroleague', 'eurocup', 'fiba', 'acb', 'nbl', 'wnbl', 'ncaa', 'basketball australia',
              'feb ', 'e2a']

# ---------------------------------------------------------------- wordmark fit (brandv2/BrandIntro.tsx geometry)
# layout -> (font px, usable width px, what must fit). Measured with the real bundled display font (Pillow).
INTRO_FIT = {'grid': (200, 900, 'each word, uppercase'), 'arena': (150, 960, 'each word but the last two, uppercase'),
             'institutional': (104, 860, 'each word, mixed case'), 'campaign': (160, 1000, 'whole name on one line, uppercase')}

def wordmark_fit(name, display_font, layout):
    """(fits, widest px, limit px) for the intro wordmark; None if the font cannot be measured"""
    try:
        from PIL import ImageFont
        sys.path.insert(0, os.path.join(ROOT, 'tools', 'lab'))
        from make_brand_crest import FONT_FILE
        fpath, var = FONT_FILE[display_font]
        size, limit, _ = INTRO_FIT[layout]
        font = ImageFont.truetype(os.path.join(PUB, fpath), size)
        if var:
            font.set_variation_by_name(var)
    except Exception:
        return None
    w = name.split()
    parts = {'grid': [x.upper() for x in w], 'arena': [x.upper() for x in (w[:-2] or w)],
             'institutional': w, 'campaign': [name.upper()]}[layout]
    widest = max(font.getlength(x) for x in parts)
    return widest <= limit, round(widest), limit

# ---------------------------------------------------------------- report helpers
class Report:
    def __init__(self):
        self.items = []
    def add(self, sev, code, msg, **data):
        self.items.append({'severity': sev, 'code': code, 'message': msg, **data})
    def count(self, sev): return sum(1 for i in self.items if i['severity'] == sev)
    def codes(self, sev=None): return [i['code'] for i in self.items if sev is None or i['severity'] == sev]

def adjust_until(colour, ok, away_from):
    """move colour towards white or black (away from `away_from` lightness) in 4 % steps until ok(colour); None if never"""
    for tgt in ([ '#000000', '#FFFFFF'] if rel_lum(colour) <= rel_lum(away_from) else ['#FFFFFF', '#000000']):
        for k in range(1, 16):
            c = mix(colour, tgt, 0.04 * k)
            if ok(c):
                return c
    return None

# ---------------------------------------------------------------- logo checks
def check_logo(path, primary, authorised, is_demo, rep):
    try:
        from PIL import Image
    except ImportError:
        rep.add('WARN', 'logo_unchecked', 'Pillow missing: logo not checked'); return
    if not os.path.isfile(path):
        rep.add('ERROR', 'logo_missing', f'logo file not found: {path}'); return
    try:
        im = Image.open(path); im.load()
    except Exception as e:
        rep.add('ERROR', 'logo_unreadable', f'logo is not a readable image: {e}'); return
    if (im.format or '').upper() != 'PNG':
        rep.add('WARN', 'logo_not_png', f'logo format {im.format}: deliver a PNG with transparency')
    if not is_demo and not authorised:
        rep.add('ERROR', 'logo_not_authorised', 'real client logo without --logo-authorised (written permission needed; never redraw a logo)')
    if is_demo:
        rep.add('WARN', 'logo_on_demo', 'a demo uses a generated crest; a supplied logo must be an ORIGINAL concept mark (never a real club)')
    w, h = im.size
    if min(w, h) < 256:
        rep.add('ERROR', 'logo_too_small', f'logo {w}x{h}: needs >= 512 px on the short side (centre court is ~3 m wide)', size=[w, h])
    elif min(w, h) < 512:
        rep.add('WARN', 'logo_small', f'logo {w}x{h}: >= 512 px recommended', size=[w, h])
    if max(w, h) / max(1, min(w, h)) > 2.5:
        rep.add('WARN', 'logo_aspect', f'logo aspect {w}x{h} is very wide/tall: the crest slots are square')
    rgba = im.convert('RGBA')
    alpha = rgba.getchannel('A')
    hist = alpha.histogram()
    n = w * h
    opaque = sum(hist[128:]) / n
    if im.mode not in ('RGBA', 'LA', 'PA') and 'transparency' not in im.info:
        rep.add('WARN', 'logo_no_alpha', 'logo has no transparency: it will show as a box on the court and cards')
    elif opaque < 0.03:
        rep.add('ERROR', 'logo_empty', f'logo is almost fully transparent ({opaque:.1%} opaque pixels)')
        return
    bbox = alpha.point(lambda a: 255 if a >= 128 else 0).getbbox()
    if bbox and hist[0] > 0:
        fill = max((bbox[2] - bbox[0]) / w, (bbox[3] - bbox[1]) / h)
        if fill < 0.5:
            rep.add('WARN', 'logo_padding', f'visible mark fills only {fill:.0%} of the canvas: trim the transparent padding', fill=round(fill, 2))
    # average colour of the visible pixels vs the brand background (logo invisible on its own primary?)
    raw = rgba.resize((64, 64)).tobytes()
    px = [raw[i:i + 4] for i in range(0, len(raw), 4) if raw[i + 3] >= 128]
    if px:
        avg = to_hex([sum(p[i] for p in px) / len(px) for i in range(3)])
        c = contrast(avg, primary)
        if c < 1.5:
            rep.add('WARN', 'logo_low_contrast', f'logo average colour {avg} vs primary {primary}: contrast {c:.2f} < 1.5 (add an outline / light version)', value=round(c, 2))

# ---------------------------------------------------------------- main build
def build(a):
    rep = Report()
    kind = a.type
    if kind not in TYPE_COPY:
        rep.add('ERROR', 'bad_type', f'type must be {KINDS}, got {kind!r}'); return None, rep
    name = ' '.join(a.name.split())
    short = a.short.strip().upper()
    if not re.fullmatch(r'[A-Z0-9]{2,4}', short):
        rep.add('ERROR', 'bad_short', f'short name must be 2-4 letters/digits, got {a.short!r}')
    if len(name) < 3 or len(name) > 48:
        rep.add('ERROR', 'bad_name', f'name must be 3-48 characters (got {len(name)})')
    is_demo = not a.real_client
    low = ' ' + name.lower() + ' '
    hits = [r for r in REAL_NAMES if re.search(r'(?<![a-z])' + re.escape(r.strip()) + r'(?![a-z])', low)]
    if hits:
        rep.add('ERROR' if is_demo else 'WARN', 'real_name', f'name contains a real organisation/league ({", ".join(hits)}): '
                + ('fictional demos must use invented names' if is_demo else 'confirm written authorisation'), hits=hits)
    if is_demo:
        rep.add('INFO', 'concept_label', f'is_demo = true: every output carries "Concept identity · not a real {kind}"')
    else:
        rep.add('WARN', 'real_client', 'is_demo = false: name and logo need the client\'s written authorisation before any render is shown')
    # colours
    raw = [c for c in re.split(r'[,\s]+', a.colors.strip()) if c]
    cols = [norm_hex(c) for c in raw]
    if not 1 <= len(cols) <= 3:
        rep.add('ERROR', 'colour_count', f'give 1-3 hex colours, got {len(cols)}'); return None, rep
    if any(c is None for c in cols):
        rep.add('ERROR', 'bad_hex', f'not hex colours: {[r for r, c in zip(raw, cols) if c is None]}'); return None, rep
    primary = cols[0]
    # ink: 3rd colour if it passes, else the best of white / near-black
    best_ink = INK_LIGHT if contrast(INK_LIGHT, primary) >= contrast(INK_DARK, primary) else INK_DARK
    if max(contrast(INK_LIGHT, primary), contrast(INK_DARK, primary)) < 4.5:
        if a.autofix_primary:
            fixed = adjust_until(primary, lambda c: max(contrast(INK_LIGHT, c), contrast(INK_DARK, c)) >= 4.5, primary)
            rep.add('FIXED', 'primary_mid_tone', f'primary {primary} is a mid tone (no text colour reaches 4.5): moved to {fixed}; confirm with the client',
                    before=primary, after=fixed)
            primary = fixed
            best_ink = INK_LIGHT if contrast(INK_LIGHT, primary) >= contrast(INK_DARK, primary) else INK_DARK
        else:
            rep.add('ERROR', 'primary_mid_tone', f'primary {primary}: neither white ({contrast(INK_LIGHT, primary):.2f}) nor near-black '
                    f'({contrast(INK_DARK, primary):.2f}) text reaches WCAG 4.5. Use a darker/lighter primary or --autofix-primary')
    ink = best_ink
    if len(cols) == 3:
        if contrast(cols[2], primary) >= 4.5:
            ink = cols[2]
        else:
            rep.add('FIXED', 'ink_low_contrast', f'text colour {cols[2]} on {primary} = {contrast(cols[2], primary):.2f} < 4.5: using {best_ink}',
                    before=cols[2], after=best_ink)
    # accent: 2nd colour (adjusted until every kit/text check passes) or derived from the primary
    def accent_ok(c):
        b = {'primary': primary, 'secondary': c, 'ink': ink}
        return all(q['pass'] for q in derive_qc(b)) and not is_red_family(c)
    if len(cols) >= 2:
        sec = cols[1]
        if is_red_family(sec):
            rep.add('ERROR', 'accent_is_red', f'accent {sec} is in the red family: the accent draws rings and pass lanes, and red is reserved '
                    'for defensive errors. Pick a non-red accent (or put the red in the primary)')
        elif not accent_ok(sec):
            fixed = adjust_until(sec, accent_ok, primary)
            if fixed:
                rep.add('FIXED', 'accent_adjusted', f'accent {sec} failed a contrast check '
                        f'({", ".join(q["check"] for q in derive_qc({"primary": primary, "secondary": sec, "ink": ink}) if not q["pass"])}): '
                        f'moved to {fixed} (same hue)', before=sec, after=fixed)
                sec = fixed
            else:
                rep.add('ERROR', 'accent_unfixable', f'accent {sec} cannot pass the contrast checks on {primary} by lightening/darkening')
    else:
        # derived accent: a strong tint (dark primary) or shade (light primary) of the primary hue
        sec = None
        for k in [0.62, 0.7, 0.78, 0.55, 0.85]:
            c = mix(primary, '#FFFFFF' if not is_light(primary) else '#000000', k)
            if accent_ok(c):
                sec = c; break
        if sec is None:
            sec = mix(primary, '#FFFFFF' if not is_light(primary) else '#000000', 0.7)
        rep.add('INFO', 'accent_derived', f'no accent given: derived {sec} from the primary (tonal accent)', after=sec)
    b = {'primary': primary, 'secondary': sec, 'ink': ink}
    identity = identity_colour(b)
    # red rule for the identity colour
    error = ERROR_ON_LIGHT if is_light(primary) else ERROR_ON_DARK
    for role, c in (('primary', primary), ('identity', identity)):
        if is_red_family(c):
            rep.add('WARN', f'{role}_red_family', f'{role} {c} is red-family: allowed as identity, but red overlays stay reserved for '
                    f'defensive errors; check the error colour stays distinct')
            break
    # the accent (brand.secondary) draws the 3D rings / pass lanes: confusable with the error red = ERROR;
    # an identity-only colour (jersey / key paint) that is close = WARN
    for role, c, sev in (('accent', sec, 'ERROR'), ('identity', identity, 'WARN')):
        if role == 'identity' and c == sec:
            continue
        ce = contrast(c, error)
        if hue_gap(c, error) < 20 and ce < 1.6:
            rep.add(sev, f'{role}_vs_error', f'{role} {c} is confusable with the defensive-error red {error} '
                    f'(contrast {ce:.2f}, hue gap {hue_gap(c, error):.0f} deg)' + (': overlays in this colour would read as defensive errors' if sev == 'ERROR' else ''))
    # neutral defence colour: ink pulled towards the background, desaturated
    defence = mix(mix(ink, primary, 0.38), '#8A8F98', 0.35)
    # court: key paint (identity) and accent overlays must read on the parquet
    tone = a.tone.lower().strip() if a.tone else TYPE_DEFAULT_TONE[kind]
    tone_key = tone if tone in TONES else TONE_ALIASES.get(tone)
    if not tone_key:
        rep.add('WARN', 'unknown_tone', f'tone {tone!r} unknown: using the {kind} default ({TYPE_DEFAULT_TONE[kind]}). Known: '
                + ', '.join(sorted(set(TONES) | set(TONE_ALIASES))))
        tone_key = TYPE_DEFAULT_TONE[kind]
    preset = dict(TONES[tone_key])
    def court_ok(fl):
        f = FLOORS[fl]
        p_ok = contrast(identity, f) >= 1.5 or hue_gap(identity, f) >= 40
        a_ok = contrast(sec, f) >= 1.5 or hue_gap(sec, f) >= 40   # overlays use brand.secondary (gen_brand3d_props)
        return p_ok, a_ok
    floor = a.floor or ('ebony' if tone_key == 'campaign' and not is_light(primary) else 'maple')
    p_ok, a_ok = court_ok(floor)
    if not (p_ok and a_ok):
        alt = [f for f in ('maple', 'ash', 'ebony') if f != floor and all(court_ok(f))]
        msg = (f'identity {identity} (key paint)' if not p_ok else f'accent {sec} (3D overlays)') + f' too close to the {floor} parquet {FLOORS[floor]}'
        if alt and not a.floor:
            rep.add('FIXED', 'court_floor', msg + f': floor stain switched to {alt[0]}', before=floor, after=alt[0])
            floor = alt[0]
        else:
            rep.add('WARN', 'court_close', msg + ('' if alt else ': no floor stain separates it; expect a soft key paint / overlay'))
    # distinctness vs existing demos and E2A itself
    for c, label in ((E2A_PALETTE['navy'], 'E2A navy'), (E2A_PALETTE['gold'], 'E2A gold')):
        if contrast(identity, c) < 1.25 and hue_gap(identity, c) < 25:
            rep.add('WARN', 'looks_like_e2a', f'identity {identity} is close to {label} {c}: a client must not look like E2A')
    bdir = os.path.join(TEMPLATE, 'src', 'lab', 'brands')
    for f in sorted(os.listdir(bdir)) if os.path.isdir(bdir) else []:
        if not f.endswith('.json'):
            continue
        try:
            o = json.load(open(os.path.join(bdir, f)))
            oid = identity_colour(o)
        except Exception:
            continue
        if o.get('client_id') in (a.id, getattr(a, 'supersedes', None)):   # itself / the demo this fixed variant replaces
            continue
        cc, dh = contrast(identity, oid), hue_gap(identity, oid)
        if cc < 1.3 and dh < 40:
            rep.add('WARN', 'close_to_existing', f'identity {identity} confusable with {o.get("client_id")} ({oid}): contrast {cc:.2f}, hue gap {dh:.0f}')
    # intro wordmark must fit the 1080 px card in the chosen layout; else switch to a layout where it fits
    intro = a.intro or preset['intro']
    fit = wordmark_fit(name, preset['display_font'], intro)
    if fit is None:
        rep.add('WARN', 'wordmark_unchecked', 'display font could not be measured: check the intro still by eye')
    elif not fit[0]:
        msg = f'name too wide for the {intro} intro in {preset["display_font"]} ({fit[1]} px > {fit[2]} px, {INTRO_FIT[intro][2]})'
        order = list(dict.fromkeys([preset['outro'], 'arena', 'institutional', 'grid', 'campaign']))   # the tone's outro layout first
        alt = [l for l in order if l != intro and (wordmark_fit(name, preset['display_font'], l) or (False,))[0]]
        if alt and not a.intro:
            rep.add('FIXED', 'wordmark_overflow', msg + f': intro switched to {alt[0]}', before=intro, after=alt[0]); intro = alt[0]
        else:
            rep.add('ERROR' if not alt else 'WARN', 'wordmark_overflow', msg + ('' if alt else ': shorten the display name'))
    preset['intro'] = intro
    eyebrow, tagline, cta = TYPE_COPY[kind]
    v2 = {'kind': kind, **{k: preset[k] for k in ('display_font', 'body_font')}, 'eyebrow': a.eyebrow or eyebrow,
          'tagline': a.tagline or tagline, 'scoreboard': preset['scoreboard'], 'intro': preset['intro'], 'outro': preset['outro'],
          'floor': floor, 'accent_weight': preset['accent_weight'], 'crest_shape': a.crest_shape or preset['crest_shape'],
          'rival': (a.rival or 'GST').upper()[:3], 'cta': a.cta or cta}
    if not re.fullmatch(r'[A-Z]{3}', v2['rival']) or any(r.strip() == v2['rival'].lower() for r in REAL_NAMES):
        rep.add('ERROR', 'bad_rival', f'rival code must be 3 neutral letters, got {v2["rival"]!r}')
    cid = a.id or f'DEMO_{short}_{kind.upper()}' if is_demo else (a.id or f'CLIENT_{short}')
    if not re.fullmatch(r'[A-Z0-9_]{3,40}', cid):
        rep.add('ERROR', 'bad_id', f'client id must be A-Z 0-9 _ (got {cid!r})')
    brand = {'client_id': cid, 'is_demo': is_demo, 'name': name, 'short': short}
    if a.logo:
        brand['logo'] = f'lab/brands/{cid}_logo.png'
        check_logo(a.logo, primary, a.logo_authorised, is_demo, rep)
    brand.update({'primary': primary, 'secondary': sec, 'ink': ink, 'defence': defence, 'error': error,
                  'display': stack(v2['display_font'], 'Impact'), 'body': stack(v2['body_font'], 'Arial'), 'language': 'en',
                  'producer_credit': True, 'v2': v2})
    if getattr(a, 'supersedes', None):   # Wave F: fixed variant of an existing demo (new id; the old file is never overwritten)
        brand = {**{k: v for k, v in brand.items() if k != 'v2'}, 'supersedes': a.supersedes, 'v2': v2}
    qc = derive_qc(brand)
    for q in qc:
        if not q['pass']:
            rep.add('ERROR', 'qc_' + q['check'].split(' ')[0], f'{q["check"]} = {q["value"]} < {q["min"]}')
    ce2 = contrast(error, primary)
    if ce2 < 3:
        rep.add('WARN', 'error_on_primary', f'defensive-error red {error} on primary {primary} = {ce2:.2f} (< 3): error marks rely on the court, not the cards')
    return {'brand': brand, 'qc': qc, 'tone': tone_key}, rep

def run_ts_qc(brand_path, rep):
    node = shutil.which('node')
    if not node:
        rep.add('WARN', 'ts_qc_skipped', 'node not found: lab-brand-qc.mts not run'); return None
    r = subprocess.run([node, '--experimental-strip-types', '--no-warnings', 'scripts/lab-brand-qc.mts', os.path.abspath(brand_path)],
                       cwd=TEMPLATE, capture_output=True, text=True, timeout=120)
    ok = r.returncode == 0 and 'QC PASS' in r.stdout
    rep.add('INFO' if ok else 'ERROR', 'ts_qc', 'lab-brand-qc.mts ' + ('PASS' if ok else 'FAIL'), output=r.stdout.strip().splitlines()[-12:])
    return ok

def write_md(path, brand, rep, qc, tone):
    L = [f'# Brand pre-flight: {brand["name"]} ({brand["client_id"]})', '',
         f'type **{brand["v2"]["kind"]}** · tone **{tone}** · demo **{brand["is_demo"]}** · '
         f'ERROR {rep.count("ERROR")} · WARN {rep.count("WARN")} · FIXED {rep.count("FIXED")}', '',
         f'palette: primary `{brand["primary"]}` · accent `{brand["secondary"]}` · ink `{brand["ink"]}` · defence `{brand["defence"]}` · '
         f'error (defensive errors only) `{brand["error"]}`', '', '| check | value | min | |', '|---|---|---|---|']
    L += [f'| {q["check"]} | {q["value"]} | {q["min"]} | {"ok" if q["pass"] else "FAIL"} |' for q in qc]
    L += ['', '## Findings']
    L += [f'- **{i["severity"]}** `{i["code"]}`: {i["message"]}' for i in rep.items]
    if brand['is_demo']:
        L += ['', f'Concept identity, not a real {brand["v2"]["kind"]}. Invented for demonstration; not trademark-checked.']
    open(path, 'w').write('\n'.join(L) + '\n')

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--name', required=True); ap.add_argument('--short', required=True)
    ap.add_argument('--type', required=True, help='club | academy | federation | brand | league | school')
    ap.add_argument('--colors', required=True, help='1-3 hex: primary[,accent[,text]]')
    ap.add_argument('--logo', help='authorised logo PNG (else a crest is generated)')
    ap.add_argument('--logo-authorised', action='store_true', help='the client gave written permission for this logo')
    ap.add_argument('--tone', help='matchday | development | institutional | campaign | community (+ aliases)')
    ap.add_argument('--id'); ap.add_argument('--supersedes', help='client_id of the demo this fixed variant replaces (new id, old file kept)')
    ap.add_argument('--real-client', action='store_true', help='is_demo = false (needs authorisation)')
    ap.add_argument('--eyebrow'); ap.add_argument('--tagline'); ap.add_argument('--cta'); ap.add_argument('--rival')
    ap.add_argument('--floor', choices=list(FLOORS)); ap.add_argument('--intro', choices=list(INTRO_FIT)); ap.add_argument('--crest-shape', choices=['circle', 'shield', 'roundsquare', 'hexagon'])
    ap.add_argument('--autofix-primary', action='store_true', help='allow moving a mid-tone primary until text reaches 4.5')
    ap.add_argument('--out', default=os.path.join(TEMPLATE, 'src', 'lab', 'brands'))
    ap.add_argument('--crest-dir', default=os.path.join(PUB, 'lab', 'brands'))
    ap.add_argument('--report-dir', help='pre-flight reports (default <out>/preflight, kept out of the brands/*.json glob)')
    ap.add_argument('--skip-ts-qc', action='store_true'); ap.add_argument('--no-crest', action='store_true')
    ap.add_argument('--force', action='store_true', help='write the JSON even with ERRORs (for inspection only)')
    a = ap.parse_args(argv)
    res, rep = build(a)
    os.makedirs(a.out, exist_ok=True)
    if res is None:
        for i in rep.items:
            print(f'{i["severity"]:5} {i["code"]}: {i["message"]}')
        print('PRE-FLIGHT FAIL (inputs rejected before derivation)'); return 2
    brand = res['brand']; cid = brand['client_id']
    bpath = os.path.join(a.out, cid + '.json')
    errors = rep.count('ERROR')
    if errors == 0 or a.force:
        json.dump(brand, open(bpath, 'w'), indent=1, ensure_ascii=False); open(bpath, 'a').write('\n')
        if a.logo and os.path.isfile(a.logo) and errors == 0:
            os.makedirs(a.crest_dir, exist_ok=True)
            shutil.copyfile(a.logo, os.path.join(a.crest_dir, f'{cid}_logo.png'))
        elif not a.logo and not a.no_crest:
            os.makedirs(a.crest_dir, exist_ok=True)
            cp = os.path.join(a.crest_dir, f'{cid}_crest.png')
            r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', 'lab', 'make_brand_crest.py'), bpath, cp], capture_output=True, text=True)
            rep.add('INFO' if r.returncode == 0 else 'ERROR', 'crest', f'generated crest {cp}' if r.returncode == 0 else r.stderr[-400:])
        if not a.skip_ts_qc and errors == 0:
            run_ts_qc(bpath, rep)
    errors = rep.count('ERROR')
    out = {'client_id': cid, 'status': 'FAIL' if errors else 'PASS', 'errors': errors, 'warnings': rep.count('WARN'),
           'fixed': rep.count('FIXED'), 'tone': res['tone'], 'brand': brand, 'qc': res['qc'], 'findings': rep.items,
           'brand_json': bpath if (errors == 0 or a.force) else None}
    rdir = a.report_dir or os.path.join(a.out, 'preflight'); os.makedirs(rdir, exist_ok=True)
    json.dump(out, open(os.path.join(rdir, cid + '.preflight.json'), 'w'), indent=1, ensure_ascii=False)
    write_md(os.path.join(rdir, cid + '.preflight.md'), brand, rep, res['qc'], res['tone'])
    for i in rep.items:
        print(f'{i["severity"]:5} {i["code"]}: {i["message"]}')
    print(f'PRE-FLIGHT {out["status"]} {cid}: {errors} error(s), {out["warnings"]} warning(s), {out["fixed"]} auto-fix(es)')
    return 2 if errors else 0

if __name__ == '__main__':
    sys.exit(main())
