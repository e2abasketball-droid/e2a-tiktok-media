"""Lab S2 format2skin: white-label skin for the 3D formats (Format2: mind | detail | euro).

Fast tests (no render): Format2 look isolation (<e2a-look> block), disclaimer outside the clean gate, mg palette swap is a no-op
for E2A, whitelabel_format2 props (no E2A colour / text / motto, club lower third in a free window, disclaimer), refusals,
plate planner (gen_format2_plates), placeholder-plate fixture determinism, client_flow request + frame picks, identity manifest.
Opt-in render test (LAB_RENDER=1): Format2 stills on placeholder plates, E2A trips the pixel leak detector, the skin passes.
  python3 -m pytest -q tools/tests/test_lab_format2skin.py
"""
import hashlib
import json
import os
import re
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(REPO, 'tools', 'lab', 'studio'), os.path.join(REPO, 'tools', 'lab', 'formats')]
import whitelabel_format as wl  # noqa: E402
import format2_fixture as fx  # noqa: E402
import gen_format2_plates as gp  # noqa: E402
import e2a_identity as ei  # noqa: E402

F2 = os.path.join(REPO, 'template', 'src', 'lab', 'formats2')
TSX = os.path.join(F2, 'Format2.tsx')
BR = os.path.join(REPO, 'template', 'src', 'lab', 'brands')
CLUBS = ['DEMO_S5_VELMORA', 'DEMO_P10_E_SCHOOL', 'DEMO_P10_B_ACADEMY_V2']
E2A_HEX = {v.upper() for v in wl.E2A_PALETTE.values()}


def brand(i):
    return json.load(open(os.path.join(BR, i + '.json')))


@pytest.fixture(scope='module')
def plans():
    return fx.plans()


# ---------------------------------------------------------------- TSX: one look object, E2A only in its block
def _split():
    src = open(TSX).read()
    a, b = src.index('// <e2a-look>'), src.index('// </e2a-look>')
    assert src.count('// <e2a-look>') == 1 and a < b
    rest = src[:a] + src[b:]
    return src[a:b], '\n'.join(l for l in rest.splitlines() if not l.strip().startswith('//'))


def test_format2_reads_the_e2a_palette_only_in_the_look_block():
    e2a, code = _split()
    assert 'MG.' not in code and 'e2a-logo' not in code and 'brand: E2A' not in code
    assert not [h for h in E2A_HEX if h in code.upper()]
    assert '6,15,34' not in code and 'rgba(11,28,61' not in code
    assert 'MG.navyDeep' in e2a and "staticFile('brand/e2a-logo-2026.png')" in e2a and 'brand: E2A' in e2a
    comp = code[code.index('export const Format2'):]
    assert 'p.skin ? lookOf(p.skin) : E2A_LOOK' in comp
    assert "S.skinned ? <SkinLowerThird" in comp and comp.index('S.skinned ? <SkinLowerThird') < comp.index('<SportsLowerThird')
    assert '{club ? <ClubEndMark' in comp and '<E2AEndLogo' in comp
    look = code[code.index('export const lookOf'):code.index('const LookCtx')]
    assert 'E2A' not in look and 'MG' not in look


def test_disclaimer_on_every_frame_including_the_clean_twin():
    comp = open(TSX).read()
    comp = comp[comp.index('export const Format2'):]
    line = '{club ? <DisclaimerBadge text={club.disclaimer} /> : null}'
    assert line in comp
    # every text layer is gated by !p.clean; the badge is not
    assert '!p.clean' not in comp[comp.index(line) - 5:comp.index(line) + len(line)]
    assert '{club && !p.clean ? <ClubMark club={club} /> : null}' in comp


def test_mg_palette_swap_is_a_noop_for_e2a():
    src = open(os.path.join(F2, 'mgPalette.ts')).read()
    assert 'if (swapped !== null) { Object.assign(TOKENS, E2A_SNAPSHOT); swapped = null; }' in src
    assert 'applyMgPalette(p.skin ? p.skin.mg : null)' in open(TSX).read()
    # mg / mg2 sources untouched by this feature (opt-in swap from outside)
    assert 'applyMgPalette' not in open(os.path.join(REPO, 'template', 'src', 'lab', 'mg', 'core.ts')).read()


def test_plates_comp_is_opt_in_and_restores_e2a():
    src = open(os.path.join(F2, 'plates3d.tsx')).read()
    assert 'applyBrandTheme(undefined);' in src and 'Object.assign(C3T, C3_E2A);' in src
    assert 'KITS_BRAND[d.id] = d.kits;' in src and "kitSet: d.id" in src


# ---------------------------------------------------------------- whitelabel_format2
@pytest.mark.parametrize('bid', CLUBS)
@pytest.mark.parametrize('fmt', ['mind', 'detail', 'euro'])
def test_whitelabel_format2_props(plans, fmt, bid):
    src = plans[fmt]
    P, rep, _ = wl.whitelabel(src, brand(bid), f'lab/brands/{bid}_crest.png')
    assert rep['status'] in ('PASS', 'WARN'), rep['issues']
    assert rep['composition'] == 'Format2' and P['format'] == fmt
    sk = P['skin']
    blob = json.dumps({k: v for k, v in sk.items() if k not in ('club', 'error')}).upper()
    assert not [h for h in E2A_HEX if h in blob]
    for c in re.findall(r'#[0-9A-F]{6}', blob):
        assert not wl.e2a_near(c), c
    assert sk['club']['disclaimer'].startswith(wl.DISCLAIMER_ES)
    texts = json.dumps([P['titles'], P['subs'], P.get('cards'), P.get('readouts'), [o.get('label') for o in P['overlays']], P.get('tag')])
    assert not re.search(r'\bE2A\b', texts) and wl.MOTTO not in texts.upper()
    # the edit is kept: same segments, overlays and timings
    assert P['segs'] == src['segs'] and len(P['overlays']) == len(src['overlays'])
    assert [s['t0'] for s in P['subs']] == [s['t0'] for s in src['subs']]
    lt = sk['club']['lowerThird']
    assert lt, 'club lower third placed'
    busy = [(x['t0'], x['t1']) for x in P['titles'] + (P.get('readouts') or []) + (P.get('cards') or [])]
    busy += [(s['t0'], s['t1']) for s in P['segs'] if s.get('freezeTag')]
    assert not [b for b in busy if b[0] < lt['t1'] and b[1] > lt['t0']]
    assert 'skin' not in src          # pure: the input props are not modified


def test_whitelabel_format2_refusals(plans):
    with pytest.raises(ValueError):
        wl.whitelabel(plans['mind'], dict(brand('DEMO_S5_VELMORA'), is_demo=False))
    with pytest.raises(ValueError):
        wl.whitelabel_format2({'format': 'mind', 'duration': 10}, brand('DEMO_S5_VELMORA'))
    with pytest.raises(ValueError):
        wl.whitelabel_format2({'format': 'three', 'segs': []}, brand('DEMO_S5_VELMORA'))


def test_e2a_source_props_trip_the_text_check(plans):
    """the E2A props really carry E2A text (motto / 'E2A guard'): proves the replacement is not vacuous"""
    blob = json.dumps([plans['mind']['cards'], plans['euro']['cards']]).upper()
    assert 'E2A' in blob and wl.MOTTO in blob


# ---------------------------------------------------------------- plate planner
def test_plate_planner(plans):
    d = plans['detail']
    keys = gp.plates_for(d, 270)
    assert keys[0][0] == 'seq' and ('still', 'wedge') in keys          # freeze + zoom: sequence frame + the layer still
    slow = next(s for s in d['segs'] if s.get('slow'))
    with pytest.raises(ValueError):
        gp.plates_for(d, int((slow['t0'] + slow['t1']) / 2 * 30))
    e = plans['euro']
    assert gp.plates_for(e, 140) == [('still', 'corner')] and gp.plates_for(e, 300) == []   # board plate: nothing to render
    jobs, dst = gp.jobs_for(d, keys)
    assert dst[0].startswith('seq/f') and dst[1] == 'stills/wedge.jpeg' and jobs[0]['rate'] == 0 and jobs[1]['layers'] == ['wedge']
    # JS Math.round semantics (half up), as Format2 seqFrame
    assert gp.seq_index({'t0': 0.0, 'n': 100}, 2.5 / 30) == 3


# ---------------------------------------------------------------- fixture + identity manifest
def test_placeholder_plates_are_deterministic(tmp_path):
    a = fx.synthetic_plate(str(tmp_path / 'a.jpeg'), 7)
    b = fx.synthetic_plate(str(tmp_path / 'b.jpeg'), 7)
    md5 = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()  # noqa: E731
    assert md5(a) == md5(b)
    assert md5(a) != md5(fx.synthetic_plate(str(tmp_path / 'c.jpeg'), 8))


def test_make_pub_rewrites_plate_paths(tmp_path, plans):
    pr = fx.make_pub(str(tmp_path / 'pub'), {'euro': plans['euro']})
    for s in pr['euro']['stills'].values():
        assert s['src'].startswith('euro/stills/') and (tmp_path / 'pub' / s['src']).exists()
    assert (tmp_path / 'pub' / 'brand' / 'e2a-logo-2026.png').exists() and (tmp_path / 'pub' / 'anton.woff2').exists()


def test_identity_manifest_covers_format2():
    man = json.load(open(ei.MANIFEST))
    assert len(man['frames']) == 19                     # FormatReel guard kept
    assert sorted(man['format2_frames']) == sorted(f'{n}_{f}' for n, f in ei.FRAMES2) and len(ei.FRAMES2) == 19
    assert {n.split('_')[0] for n, _ in ei.FRAMES2} == {'mind', 'detail', 'euro'} and any(n.endswith('_clean') for n, _ in ei.FRAMES2)


# ---------------------------------------------------------------- client flow (3D formats)
def test_client_flow_accepts_3d_request_and_picks_frames(plans):
    import client_flow as cf
    r, b = cf.load_request(os.path.join(REPO, 'tools', 'lab', 'studio', 'requests', 'f2_velmora_mind.json'))
    assert r['format'] == 'mind' and b['is_demo'] is True and 'FICTIONAL' in r['note']
    P, _, _ = wl.whitelabel(plans['mind'], b, 'lab/brands/DEMO_S5_VELMORA_crest.png')
    picks = cf.f2_frames(P)
    assert [p[0] for p in picks][0] == 'club lower third' and picks[-1][0] == 'end card' and len(picks) == 3
    for _, f in picks:
        gp.plates_for(P, f)          # never a slow-motion frame (would raise)


def test_client_flow_3d_no_render_no_stills(tmp_path):
    import client_flow as cf
    rep = cf.run(os.path.join(REPO, 'tools', 'lab', 'studio', 'requests', 'f2_velmora_mind.json'), str(tmp_path), do_render=False)
    st = {s['stage']: s['status'] for s in rep['stages']}
    assert rep['status'] == 'PASS', rep['stages']
    assert st['pipeline'] == 'PASS' and st['whitelabel'] == 'PASS' and st['render'] == 'SKIPPED' and 'stills' not in st
    P = json.loads((tmp_path / 'club_props.json').read_text())
    assert P['format'] == 'mind' and 'segs' in P and P['skin']['club']['disclaimer'].startswith(wl.DISCLAIMER_ES)


# ---------------------------------------------------------------- opt-in render (LAB_RENDER=1)
@pytest.mark.skipif(os.environ.get('LAB_RENDER') != '1', reason='renders 4 Format2 stills (set LAB_RENDER=1)')
def test_rendered_format2_leak_check(tmp_path, plans):
    b = 'DEMO_S5_VELMORA'
    cr = f'lab/brands/{b}_crest.png'
    P = wl.whitelabel(plans['detail'], brand(b), cr)[0]
    res = fx.stills({'e2a': plans['detail'], 'club': P, 'club_clean': dict(P, clean=True)},
                    [('e2a', 270), ('club', 270), ('club', 560), ('club_clean', 270)], str(tmp_path), extra=[cr])
    assert not wl.leak_split(res['e2a_270'])['pass']
    for k in ('club_270', 'club_560', 'club_clean_270'):
        assert wl.leak_split(res[k])['pass'], k
