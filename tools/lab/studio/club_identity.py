#!/usr/bin/env python3
"""E2A Innovation Lab S2 / Team F studio3, task 6.1: CLUB IDENTITY GENERATOR.

Re-skins a full E2A video to a club: a complete visual language derived from ONE brand JSON (Brand Engine v2 shape,
template/src/lab/brands/*.json), not a logo swap:
  palette roles   identity / accent / ink / deep / overlay accent (checked against the floor and the reserved error red)
  kits            home jersey + shorts + trim + numbers + socks + collar, and a GUEST kit chosen per identity (neutral,
                  never red, contrast >= 3 vs the home jersey AND shorts)
  fonts           display + body from the bundled fonts only (brandv2/fonts.ts FONT_FILES); unknown = Anton / Inter + WARN
  court           parquet stain, key paint, apron colour + apron wordmark, centre-court crest (size, opacity)
  scoreboard      block | pill | minimal | slash (fictional score, neutral guest code)
  graphics        3D ring / pass-lane accent colour + weight (max 2 tactical overlays, Visual Standard v1)
  transitions     MG style family: shutter | slash | dip | iris, with its length in frames
  end screen      outro layout + takeaways + CTA, concept disclaimer for demos
The source is the SAME play for every identity: a factory spec (tools/lab/factory/specs/*.json: render.play/t0/t1) or an
existing LabBrand3D props file (`episode` key) or a bare Tactical3D episode (`shots` + `plays`). The play file is used as is
(validated canonical file); only render options and the skin change.

  python3 -I tools/lab/studio/club_identity.py <brand.json> <source spec|props> --out DIR [--overrides o.json]
        [--crest lab/brands/<ID>_crest.png] [--dur 6] [--intro-frames 75] [--outro-frames 90] [--score 58,55,Q3,252]
Writes DIR/identity.json (the visual language + QC), DIR/brand_resolved.json, DIR/props.json (composition
LabClubIdentity, entry template/src/lab/studio/entry.tsx) and DIR/IDENTITY.md. Exit 0 = PASS/WARN, 2 = ERROR (props still
written for inspection, flagged in identity.json).
"""
import argparse
import copy
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(LAB))
TEMPLATE = os.path.join(REPO, 'template')
PUB = os.path.join(TEMPLATE, 'public')
sys.path[:0] = [os.path.join(LAB, 'client'), LAB]
import onboard_brand as ob  # noqa: E402  (colour maths, floor tones, red-family test: same numbers as lab-brand-qc)

BUNDLED_FONTS = ['Anton', 'Inter', 'Barlow Condensed', 'Barlow Semi Condensed', 'Archivo', 'Archivo Black', 'Inter Tight']
# motion / graphics language per layout family (v2.intro). Every value can be overridden with --overrides.
STYLE = {
    'arena':         {'transition': 'shutter', 'trans_frames': 14, 'kit': 'classic',  'apron': 'none', 'logo_alpha': 0.9,  'logo_w': 3.2, 'collar': True},
    'campaign':      {'transition': 'slash',   'trans_frames': 12, 'kit': 'contrast', 'apron': 'none',  'logo_alpha': 0.95, 'logo_w': 3.8, 'collar': False},
    'institutional': {'transition': 'dip',     'trans_frames': 16, 'kit': 'clean',    'apron': 'none',  'logo_alpha': 0.6,  'logo_w': 2.6, 'collar': True},
    'grid':          {'transition': 'iris',    'trans_frames': 14, 'kit': 'training', 'apron': 'none', 'logo_alpha': 0.8,  'logo_w': 3.0, 'collar': False},
}
TRANSITIONS = ['cut', 'shutter', 'slash', 'dip', 'iris']
KIT_STYLES = ['classic', 'contrast', 'clean', 'training']
# neutral guest kits (no real team, never red): bone, charcoal, slate, stone, ink
GUEST_POOL = ['#ECEAE4', '#2E323A', '#6B7480', '#C9C4B8', '#1E2A38']
NUM_POOL = ['#FFFFFF', '#F4F1EA', '#15171A']
APRON_MAX_CHARS = 16


def best(cands, against):
    return max(cands, key=lambda c: min(ob.contrast(c, a) for a in against))


def readable_on_floor(colour, floor_hex):
    return ob.contrast(colour, floor_hex) >= 1.5 or ob.hue_gap(colour, floor_hex) >= 40


def overlay_accent(accent, floor_hex, error):
    """the 3D ring / lane colour: the brand accent, moved lighter/darker in its own hue until it reads on the parquet and
    stays away from the error red (owner rule: red only for defensive errors)"""
    if readable_on_floor(accent, floor_hex) and not ob.is_red_family(accent):
        return accent, None
    for k in (0.15, 0.3, 0.45, 0.6):
        for tgt in ('#FFFFFF', '#000000'):
            c = ob.mix(accent, tgt, k)
            if readable_on_floor(c, floor_hex) and not ob.is_red_family(c) and ob.hue_gap(c, error) >= 20:
                return c, f'overlay accent moved {accent} -> {c} (floor readability / red distance)'
    return accent, 'overlay accent could not be made readable on the floor'


def build_kits(b, style, guest_override=None):
    jersey = ob.identity_colour(b)
    acc = ob.accent_colour(b)
    dark = not ob.is_light(jersey)
    deep = ob.mix(jersey, '#000000', 0.5 if dark else 0.72)
    kit = style['kit']
    if kit == 'contrast':
        shorts = acc if ob.contrast(acc, jersey) >= 3 else deep
        trim = acc
    elif kit == 'clean':
        shorts = jersey
        trim = '#FFFFFF' if dark else ob.INK_DARK
    elif kit == 'training':
        shorts = deep
        trim = acc
    else:  # classic
        shorts = jersey
        trim = acc
    num = best([b['ink'], acc] + NUM_POOL, [jersey])
    home = {'jersey': jersey, 'trim': trim, 'number': num, 'numOutline': acc if dark and acc != num else ob.INK_DARK, 'shorts': shorts,
            'shoe': '#F2F2F0' if dark else '#15171A', 'sole': '#1A1A1A' if dark else '#F2F2F2',
            'sock': jersey if (dark and kit != 'clean') else '#F4F4F4', 'full': '1'}
    if style.get('collar'):
        home['vCollar'] = '1'
    notes = []
    if guest_override:
        g = ob.norm_hex(guest_override)
        pool = [g] if g else GUEST_POOL
        if not g:
            notes.append(f'guest override {guest_override!r} is not a hex colour: pool used')
    else:
        pool = GUEST_POOL
    ok = [c for c in pool if not ob.is_red_family(c) and ob.contrast(c, jersey) >= 3 and ob.contrast(c, shorts) >= 3]
    gj = (ok[0] if guest_override and ok else best(ok or pool, [jersey, shorts]))
    gdark = not ob.is_light(gj)
    gtrim = '#9AA0A8' if gdark else '#4A4F58'
    guest = {'jersey': gj, 'trim': gtrim, 'number': best(NUM_POOL + ['#2B2F36'], [gj]), 'numOutline': '#15171A' if gdark else '#B9BDC4',
             'shorts': gj, 'shoe': '#F2F2F0' if gdark else '#2B2F36', 'sole': '#1A1A1A' if gdark else '#F2F2F2', 'sock': gj, 'full': '1'}
    return {'O': home, 'X': guest}, deep, notes


def resolve(brand, overrides=None, crest=None):
    """brand JSON (+ overrides) -> (identity dict, resolved brand JSON). Pure function, no I/O except the crest check."""
    o = overrides or {}
    b = copy.deepcopy(brand)
    v2 = dict(b.get('v2') or {})
    issues = []   # (level, check, note)
    layout = o.get('layout') or v2.get('intro') or 'arena'
    if layout not in STYLE:
        issues.append(('WARN', 'layout', f'unknown layout {layout!r}: arena used'))
        layout = 'arena'
    style = {**STYLE[layout], **{k: o[k] for k in ('transition', 'trans_frames', 'kit', 'apron', 'logo_alpha', 'logo_w', 'collar') if k in o}}
    if style['transition'] not in TRANSITIONS:
        issues.append(('ERROR', 'transition', f'unknown transition {style["transition"]!r} (allowed {TRANSITIONS})'))
    if style['kit'] not in KIT_STYLES:
        issues.append(('ERROR', 'kit', f'unknown kit style {style["kit"]!r} (allowed {KIT_STYLES})'))
        style['kit'] = 'classic'
    # fonts: bundled only
    for key, default in (('display_font', 'Anton'), ('body_font', 'Inter')):
        f = o.get(key, v2.get(key, default))
        if f not in BUNDLED_FONTS:
            issues.append(('WARN', key, f'{f!r} is not bundled in template/public: {default} used (no network fonts)'))
            f = default
        v2[key] = f
    floor = o.get('floor', v2.get('floor', 'ebony' if layout == 'campaign' else 'maple'))
    if floor not in ob.FLOORS:
        issues.append(('WARN', 'floor', f'unknown floor {floor!r}: maple used'))
        floor = 'maple'
    # key paint must read on the parquet: switch the stain (like onboard_brand.py) when the chosen one fails
    ident_col = ob.identity_colour(b)
    def paint_ok(fl):
        return ob.contrast(ident_col, ob.FLOORS[fl]) >= 1.5 or ob.hue_gap(ident_col, ob.FLOORS[fl]) >= 40
    if not paint_ok(floor):
        alt = next((fl for fl in ('ebony', 'ash', 'maple') if paint_ok(fl)), None)
        if alt:
            issues.append(('WARN', 'floor', f'key paint {ident_col} does not read on {floor}: floor switched to {alt}'))
            floor = alt
    outro = o.get('outro') or (layout if 'layout' in o else v2.get('outro', layout))
    v2.update({'intro': layout, 'outro': outro, 'floor': floor,
               'scoreboard': o.get('scoreboard', v2.get('scoreboard', {'arena': 'block', 'campaign': 'slash', 'institutional': 'minimal', 'grid': 'pill'}[layout])),
               'accent_weight': o.get('accent_weight', v2.get('accent_weight', 'regular'))})
    v2.setdefault('kind', 'club')
    b['v2'] = v2
    b['display'] = f'"{v2["display_font"]}", Impact, sans-serif'
    b['body'] = f'"{v2["body_font"]}", Arial, sans-serif'

    kits, deep, knotes = build_kits(b, style, o.get('guest'))
    issues += [('WARN', 'guest_kit', n) for n in knotes]
    jersey = kits['O']['jersey']
    dark = not ob.is_light(jersey)
    floor_hex = ob.FLOORS[floor]
    ov_acc, ov_note = overlay_accent(b['secondary'], floor_hex, b['error'])
    if ov_note:
        issues.append(('WARN' if 'moved' in ov_note else 'ERROR', 'overlay_accent', ov_note))
    apron = deep if dark else ob.mix(jersey, '#000000', 0.72)
    apron_ink = best(['#F3EEE4', '#15171A', ob.accent_colour(b)], [apron])
    word = {'short': b['short'].upper(), 'name': b['name'].upper(), 'none': ''}.get(style['apron'], '')
    if word:
        issues.append(('WARN', 'apron_word', 'the engine paints courtLook.word between the arc and half court, under the centre crest: '
                                             'the crest is moved to logoY 12.6 m'))
    if len(word) > APRON_MAX_CHARS:
        short_word = b['name'].split()[0].upper()
        issues.append(('WARN', 'apron_word', f'"{word}" > {APRON_MAX_CHARS} chars: "{short_word}" used'))
        word = short_word
    r, g, bl = ob.rgb(jersey)
    court = {'floor': floor, 'paint': f'rgba({r},{g},{bl},{0.94 if style["kit"] != "clean" else 0.86})', 'word': word,
             'ink': apron_ink, 'matte': 1, 'logoFlip': True, 'logoY': 12.6 if word else 10.6, 'logoW': style['logo_w']}
    stands = ob.mix(apron, '#000000', 0.3)
    theme = {'navy': apron, 'gold': ov_acc, 'standA': stands, 'standB': ob.mix(apron, '#000000', 0.15), 'bg': ob.mix(apron, '#000000', 0.55),
             'courtLogoAlpha': style['logo_alpha']}
    crest_ok = None
    if crest:
        crest_ok = os.path.exists(os.path.join(PUB, crest))
        if not crest_ok:
            issues.append(('ERROR', 'crest', f'{crest} not found under template/public'))
    qc = [
        ('ink_on_primary', ob.contrast(b['ink'], b['primary']), 4.5),
        ('number_on_home_jersey', ob.contrast(kits['O']['number'], jersey), 3),
        ('number_on_guest_jersey', ob.contrast(kits['X']['number'], kits['X']['jersey']), 3),
        ('home_vs_guest_jersey', ob.contrast(jersey, kits['X']['jersey']), 3),
        ('home_shorts_vs_guest', ob.contrast(kits['O']['shorts'], kits['X']['jersey']), 3),
        ('overlay_accent_on_floor', max(ob.contrast(ov_acc, floor_hex), 1.5 if ob.hue_gap(ov_acc, floor_hex) >= 40 else 0), 1.5),
        ('overlay_accent_vs_error_hue', ob.hue_gap(ov_acc, b['error']), 20),
        ('key_paint_on_floor', max(ob.contrast(jersey, floor_hex), 1.5 if ob.hue_gap(jersey, floor_hex) >= 40 else 0), 1.5),
        ('apron_word_on_apron', ob.contrast(apron_ink, apron), 3 if word else 0),
    ]
    qc = [{'check': c, 'value': round(v, 2), 'min': m, 'pass': v >= m} for c, v, m in qc]
    for q in qc:
        if not q['pass']:
            issues.append(('ERROR', q['check'], f"{q['value']} < {q['min']}"))
    if ob.is_red_family(ov_acc):
        issues.append(('ERROR', 'overlay_red', f'overlay accent {ov_acc} is in the red family reserved for defensive errors'))
    status = 'ERROR' if any(l == 'ERROR' for l, _, _ in issues) else 'WARN' if issues else 'PASS'
    ident = {
        'schema': 'e2a.lab.club_identity/v1', 'client_id': b['client_id'], 'name': b['name'], 'is_demo': b.get('is_demo', True),
        'layout': layout, 'status': status,
        'palette': {'identity': jersey, 'accent': b['secondary'], 'overlay_accent': ov_acc, 'ink': b['ink'], 'deep': deep, 'apron': apron,
                    'error': b['error']},
        'kits': kits, 'kit_style': style['kit'],
        'fonts': {'display': v2['display_font'], 'body': v2['body_font']},
        'court': court, 'theme': theme,
        'scoreboard': v2['scoreboard'],
        'graphics': {'overlay_accent': ov_acc, 'accent_weight': v2['accent_weight'], 'max_overlays': 2},
        'transition': {'style': style['transition'], 'frames': int(style['trans_frames'])},
        'end_screen': {'layout': v2['outro'], 'cta': v2.get('cta', ''), 'tagline': v2.get('tagline', '')},
        'disclaimer': f"Concept identity · not a real {v2['kind']}" if b.get('is_demo', True) else None,
        'qc': qc, 'issues': [{'level': l, 'check': c, 'note': n} for l, c, n in issues],
    }
    return ident, b


def source_kind(src):
    if 'render' in src and 'plays' in src and 'content_type' in src:
        return 'factory_spec'
    if 'episode' in src:
        return 'brand3d_props'
    if 'shots' in src and 'plays' in src:
        return 'episode'
    raise ValueError('source is neither a factory spec, LabBrand3D props nor a Tactical3D episode')


def recolour_overlays(ep, ident):
    acc = ident['graphics']['overlay_accent']
    for sh in ep.get('shots', []):
        for ov in sh.get('ov3', []) or []:
            if ov.get('type') in ('ring', 'passLane', 'route', 'arrow') and ov.get('color') != ident['palette']['error']:
                ov['color'] = acc
    return ep


def episode_from_source(src, kind, brand_path, crest, a):
    """-> (episode, title, kicker, source description). Factory specs go through gen_brand3d_props.py (same play, same
    PREMIUM render options, same accent overlays as the factory's brand3d renderer)."""
    if kind == 'factory_spec':
        r = dict(src['render'])
        if a.window:
            r['t0'], r['t1'] = [float(v) for v in a.window.split(',')]
            r['candidate_s'] = a.dur or (r['t1'] - r['t0'])
        play_id = r['play']
        sys.path.insert(0, os.path.join(LAB, 'factory'))
        from spec import resolve_play
        play_path = resolve_play(play_id, os.path.dirname(os.path.abspath(a.source)))
        play = json.load(open(play_path))
        canonical = os.path.dirname(play_path) == os.path.join(TEMPLATE, 'tactical', 'plays')
        dur = a.dur or r.get('candidate_s', r['t1'] - r['t0'])
        t1 = r['t0'] + (r['t1'] - r['t0']) * (dur / r.get('candidate_s', dur)) if a.dur else r['t1']
        kick = next((e['t1'] for e in play.get('ball', []) if e.get('type') == 'pass' and r['t0'] <= e['t0'] <= t1), None)
        tmp = os.path.join(a.out, '_brand3d_props.json')
        # gen_brand3d_props.py reads canonical ids only; a spec-local play (pb2v board -> play) is swapped in afterwards
        gen_id = os.path.basename(play_path)[:-5] if canonical else 'horns-rp-a-help'
        cmd = [sys.executable, '-I', os.path.join(LAB, 'gen_brand3d_props.py'), brand_path, crest, tmp, '--play', gen_id,
               '--t0', str(r['t0']), '--t1', str(round(t1, 3)), '--dur', str(dur), '--title', r.get('title', src['concept'][:40]),
               '--kicker', r.get('sub', '')]
        if kick is not None:
            cmd += ['--kick', str(kick)]
        if a.camera_json:
            cmd += ['--camera-json', a.camera_json]
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode:
            raise RuntimeError('gen_brand3d_props.py failed: ' + p.stderr[-400:])
        P = json.load(open(tmp))
        os.remove(tmp)
        if not canonical:
            import gen_brand3d_props as g3
            P['episode']['plays']['A'] = {**play, **g3.PREMIUM}
            P['episode']['shots'][0]['ov3'] = []   # horns-only accent overlays do not apply to another play
        return P['episode'], P['title'], P['kicker'], f"factory spec {src['id']}: play {play_id} {r['t0']}-{round(t1, 2)} s -> {dur} s"
    if kind == 'brand3d_props':
        return copy.deepcopy(src['episode']), src.get('title', ''), src.get('kicker', ''), f"LabBrand3D props {src['episode'].get('id')}"
    return copy.deepcopy(src), src.get('title', ''), '', f"episode {src.get('id')}"


POINTS = {'horns-rp-a-help': ['Five rolls, Four pops', 'The helper tags the roll', 'Kick it to the pop for three']}


def build(brand_path, source_path, out, a):
    brand = json.load(open(brand_path))
    overrides = json.load(open(a.overrides)) if a.overrides else {}
    crest = a.crest or f"lab/brands/{brand['client_id']}_crest.png"
    os.makedirs(out, exist_ok=True)
    ident, rb = resolve(brand, overrides, crest)
    rb_path = os.path.join(out, 'brand_resolved.json')
    json.dump(rb, open(rb_path, 'w'), indent=1)
    src = json.load(open(source_path))
    kind = source_kind(src)
    ep, title, kicker, desc = episode_from_source(src, kind, rb_path, crest, a)
    ep = recolour_overlays(ep, ident)
    ep['id'] = f"lab-club-{brand['client_id'].lower()}-{ep.get('id', 'src')}"[:120]
    play_ids = sorted({p.get('id', k) for k, p in ep.get('plays', {}).items()})
    h, w, per, clk = (a.score or '58,55,Q3,252').split(',')
    first_play = next(iter(ep.get('plays', {}).values()), {})
    props = {'identity': ident, 'episode': ep, 'brand': rb, 'crest': crest, 'title': title, 'kicker': kicker,
             'score': None if a.no_score else {'home': int(h), 'away': int(w), 'period': per, 'clock': float(clk)},
             'points': overrides.get('points') or POINTS.get(first_play.get('id', ''), ['Read the help', 'Make the extra pass']),
             'lower': {'title': title, 'sub': kicker, 'from': 0.4, 'to': 4.6},
             'introFrames': a.intro_frames, 'outroFrames': a.outro_frames}
    ident['source'] = {'kind': kind, 'path': os.path.relpath(source_path, REPO) if source_path.startswith(REPO) else source_path,
                       'description': desc, 'plays': play_ids}
    json.dump(ident, open(os.path.join(out, 'identity.json'), 'w'), indent=1)
    json.dump(props, open(os.path.join(out, 'props.json'), 'w'))
    write_md(os.path.join(out, 'IDENTITY.md'), ident)
    return ident, props


def write_md(path, I):
    k = I['kits']
    L = [f"# Club identity: {I['name']} ({I['client_id']}) — {I['status']}", '',
         f"{I['disclaimer'] or 'Authorised client identity'} · source: {I['source']['description']}", '',
         '| element | value |', '|---|---|',
         f"| layout family | {I['layout']} |",
         f"| palette | identity {I['palette']['identity']}, accent {I['palette']['accent']}, overlay accent {I['palette']['overlay_accent']}, apron {I['palette']['apron']} |",
         f"| home kit ({I['kit_style']}) | jersey {k['O']['jersey']}, shorts {k['O']['shorts']}, trim {k['O']['trim']}, number {k['O']['number']}, socks {k['O']['sock']}{', v-collar' if k['O'].get('vCollar') else ''} |",
         f"| guest kit | jersey {k['X']['jersey']}, trim {k['X']['trim']}, number {k['X']['number']} |",
         f"| fonts | display {I['fonts']['display']}, body {I['fonts']['body']} (bundled) |",
         f"| court | {I['court']['floor']} parquet, key {I['court']['paint']}, apron word \"{I['court']['word']}\", crest {I['court']['logoW']} m at {I['theme']['courtLogoAlpha']} opacity |",
         f"| scoreboard | {I['scoreboard']} |",
         f"| graphics | rings / pass lanes in {I['graphics']['overlay_accent']}, weight {I['graphics']['accent_weight']}, max {I['graphics']['max_overlays']} overlays |",
         f"| transitions | {I['transition']['style']} ({I['transition']['frames']} frames) |",
         f"| end screen | {I['end_screen']['layout']} · CTA \"{I['end_screen']['cta']}\" |", '',
         '| QC check | value | min | pass |', '|---|---|---|---|']
    L += [f"| {q['check']} | {q['value']} | {q['min']} | {'yes' if q['pass'] else 'NO'} |" for q in I['qc']]
    if I['issues']:
        L += ['', 'Issues:'] + [f"- {i['level']} {i['check']}: {i['note']}" for i in I['issues']]
    open(path, 'w').write('\n'.join(L) + '\n')


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('brand'); ap.add_argument('source'); ap.add_argument('--out', required=True)
    ap.add_argument('--overrides', help='JSON with any of: layout transition trans_frames kit apron logo_alpha logo_w collar guest '
                                        'display_font body_font floor scoreboard outro accent_weight points')
    ap.add_argument('--crest', help='staticFile path (default lab/brands/<client_id>_crest.png)')
    ap.add_argument('--camera-json', help='camera keys to reuse (e.g. a factory run camera/keys.json)')
    ap.add_argument('--window', help='t0,t1 play seconds overriding the spec render window (factory specs only)')
    ap.add_argument('--dur', type=float, help='play segment seconds (default: the spec candidate_s)')
    ap.add_argument('--intro-frames', type=int, default=75); ap.add_argument('--outro-frames', type=int, default=90)
    ap.add_argument('--score', help='home,away,period,clock_s (FICTIONAL)'); ap.add_argument('--no-score', action='store_true')
    a = ap.parse_args(argv)
    a.out = os.path.abspath(a.out)
    try:
        ident, props = build(os.path.abspath(a.brand), os.path.abspath(a.source), a.out, a)
    except (ValueError, RuntimeError, FileNotFoundError) as e:
        print('ERROR', e, file=sys.stderr)
        return 2
    print(f"{ident['client_id']}: {ident['status']} · {ident['layout']} · kit {ident['kit_style']} · {ident['transition']['style']} · "
          f"floor {ident['court']['floor']} · {len(ident['issues'])} issue(s) -> {a.out}")
    return 2 if ident['status'] == 'ERROR' else 0


if __name__ == '__main__':
    sys.exit(main())
