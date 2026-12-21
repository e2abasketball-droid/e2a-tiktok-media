"""Lab S2 studio5: client flow (coach request -> club identity -> white-label 2D reel -> showcase -> quote).

Fast tests (no render): white-label props, disclaimer always present, no E2A palette leak (props, TSX source, pixel detector),
quote lines MEASURED vs ASSUMPTION, request validation, client flow end to end with --no-render (real pipeline run, ~10 s).
formatskin (2026-12-21): the white-label renderer is FormatReel + optional `skin` (the ClubFormatReel fork was removed); the club
block is props.skin.club. Opt-in render test (LAB_RENDER=1): one E2A still trips the pixel leak detector, skinned stills pass.
"""
import json
import os
import re
import sys

import pytest
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
STUDIO = os.path.join(REPO, 'tools', 'lab', 'studio')
sys.path.insert(0, STUDIO)
import client_flow as cf  # noqa: E402
import cost_estimator as ce  # noqa: E402
import whitelabel_format as wl  # noqa: E402

BR = os.path.join(REPO, 'template', 'src', 'lab', 'brands')
TSX = os.path.join(REPO, 'template', 'src', 'lab', 'formats', 'FormatReel.tsx')
CLUBS = ['DEMO_S5_VELMORA', 'DEMO_P10_E_SCHOOL', 'DEMO_P10_B_ACADEMY_V2']
REQS = ['s5_velmora_three.json', 's5_kestrel_iq.json', 's5_talvero_wrongright.json']
E2A_HEX = {v.upper() for v in wl.E2A_PALETTE.values()}


def brand(i):
    return json.load(open(os.path.join(BR, i + '.json')))


def fake_props(fmt='three', compare=False, cards=False, e2a_text=False):
    """minimal FormatReel props (same keys as build_format.py)"""
    p = {'format': fmt, 'id': 'unit', 'fps': 30, 'duration': 12.0, 'view': {'ymax': 10}, 'plays': {}, 'plates': [],
         'overlays': [{'k': 'ring', 'who': 'O1', 'tone': 'gold', 'start': 1, 'end': 3}],
         'titles': [{'text': 'E2A READ' if e2a_text else 'THE READ', 'kicker': 'BASKETBALL IQ', 'start': 0, 'end': 3}],
         'captions': [{'text': 'one', 'start': 0.3, 'end': 4.0}, {'text': 'two', 'start': 7.0, 'end': 12.0}],
         'cards': [{'items': [], 'highlight': [], 'start': 4.0, 'end': 6.5}] if cards else [], 'countdown': [], 'fx': [], 'lowerThirds': [],
         'compare': {'start': 3.0, 'end': 9.0, 'switchAt': 1, 'hold': 0.5, 'rewind': 0.4, 'why': '', 'wrongLabel': 'W', 'rightLabel': 'R',
                     'wrong': {'plates': [], 'overlays': []}, 'right': {'plates': [], 'overlays': []}} if compare else None, 'meta': {}}
    return p


# ---------------------------------------------------------------- white-label props
@pytest.mark.parametrize('bid', CLUBS)
def test_whitelabel_props_pass_and_keep_the_edit(bid):
    src = fake_props()
    P, rep, ident = wl.whitelabel(src, brand(bid), f'lab/brands/{bid}_crest.png')
    assert rep['status'] in ('PASS', 'WARN'), rep['issues']
    assert all(q['pass'] for q in rep['qc']), rep['qc']
    for k in ('plays', 'plates', 'overlays', 'titles', 'cards', 'countdown', 'fx', 'lowerThirds', 'compare', 'duration', 'fps', 'view'):
        assert P[k] == src[k], k        # the basketball / edit is untouched; only skin + club are added
    C = P['skin']['club']
    assert 'club' not in P and wl.club_of(P) is C
    assert C['name'] == brand(bid)['name'] and C['crest'].endswith('_crest.png')
    assert P['skin']['display'].split(',')[0].strip('"') == ident['fonts']['display']
    assert C['lowerThird'] and C['lowerThird']['title'] == brand(bid)['name'].upper()


def test_three_clubs_have_clearly_different_skins():
    skins = [wl.whitelabel(fake_props(), brand(b))[1]['skin'] for b in CLUBS]
    for key in ('bgDeep', 'accent', 'display'):
        assert len({s[key] for s in skins}) == 3, key
    assert len({s['board']['primary'] for s in skins}) == 3


def test_lower_third_never_overlaps_cards_or_compare():
    for kw in ({'cards': True}, {'compare': True}, {}):
        P, rep, _ = wl.whitelabel(fake_props(**kw), brand('DEMO_S5_VELMORA'))
        lt = P['skin']['club']['lowerThird']
        assert lt
        busy = [(c['start'], c['end']) for c in P['captions'] + P['cards'] + P['lowerThirds']]
        if P.get('compare'):
            busy.append((P['compare']['start'], P['compare']['end']))
        assert not [b for b in busy if b[0] < lt['end'] and b[1] > lt['start']], (kw, lt, busy)


def test_e2a_word_replaced_in_on_screen_text():
    P, rep, _ = wl.whitelabel(fake_props(e2a_text=True), brand('DEMO_S5_VELMORA'))
    assert P['titles'][0]['text'] == 'VBC READ' and rep['e2a_text_replaced'] == 1
    assert not any(i['check'] == 'e2a_text' for i in rep['issues'])


def test_refuses_real_clients_and_3d_formats():
    # format2skin: a 3D format is accepted only with Format2 props (segs); FormatReel-shaped props with format 'mind' still raise
    b = dict(brand('DEMO_S5_VELMORA'), is_demo=False)
    with pytest.raises(ValueError):
        wl.whitelabel(fake_props(), b)
    with pytest.raises(ValueError):
        wl.whitelabel(fake_props(fmt='mind'), brand('DEMO_S5_VELMORA'))


# ---------------------------------------------------------------- disclaimer always present
@pytest.mark.parametrize('bid', CLUBS)
def test_disclaimer_always_in_props(bid):
    for kw in ({}, {'cards': True}, {'compare': True}):
        P, rep, _ = wl.whitelabel(fake_props(**kw), brand(bid))
        assert P['skin']['club']['disclaimer'].startswith(wl.DISCLAIMER_ES)
        assert wl.DISCLAIMER_ES in rep['disclaimer']


def test_disclaimer_drawn_on_every_frame_including_clean_twin():
    src = open(TSX).read()
    reel = src[src.index('export const FormatReel'):]
    # the badge sits OUTSIDE the `p.clean ? null : <>...</>` block -> rendered in normal and clean frames (whenever a club is set)
    clean_block_end = reel.index('</>}')
    assert reel.index('{club ? <DisclaimerBadge text={club.disclaimer} /> : null}') > clean_block_end
    assert 'DisclaimerBadge' in src and "'DEMO CON MARCA FICTICIA'" in open(os.path.join(STUDIO, 'whitelabel_format.py')).read()


# ---------------------------------------------------------------- no E2A palette leak
@pytest.mark.parametrize('bid', CLUBS)
def test_no_e2a_colour_in_whitelabel_props(bid):
    P, rep, _ = wl.whitelabel(fake_props(cards=True), brand(bid))
    blob = json.dumps(P['skin']).upper()
    assert not [h for h in E2A_HEX if h in blob]
    assert not [i for i in rep['issues'] if i['check'] == 'e2a_palette_leak']
    for c in re.findall(r'#[0-9A-F]{6}', blob):
        assert not wl.e2a_near(c), (c, wl.e2a_near(c))


def _skin_code():
    """FormatReel source minus comments and minus the <e2a-look> block (the E2A default look + logo)"""
    src = open(TSX).read()
    a, b = src.index('// <e2a-look>'), src.index('// </e2a-look>')
    assert a < b and src.count('// <e2a-look>') == 1
    rest = src[:a] + src[b:]
    return src[a:b], '\n'.join(l for l in rest.splitlines() if not l.strip().startswith('//'))


def test_tsx_skin_path_never_reads_the_e2a_palette_or_logo():
    e2a, code = _skin_code()
    # the E2A palette / brand / logo are read ONLY inside the <e2a-look> block
    assert 'MG.' not in code and 'e2a-logo' not in code and 'E2A,' not in code and 'brand: E2A' not in code
    assert not [h for h in E2A_HEX if h in code.upper()]
    assert 'rgba(11,28,61' not in code     # the navy panel literal used by the E2A look / mg2
    assert 'MG.navyDeep' in e2a and "staticFile('brand/e2a-logo-2026.png')" in e2a
    # every skinned surface takes its look from lookOf(skin); the E2A-only mg2 components are used only off the skin path
    reel = code[code.index('export const FormatReel'):]
    assert "p.skin ? lookOf(p.skin, p.club) : E2A_LOOK" in reel
    assert reel.index('inCmp && S.skinned ?') < reel.index('<CorrectWrong')
    assert '{S.skinned ? <SkinLowerThird' in reel and reel.index('{S.skinned ? <SkinLowerThird') < reel.index('<SportsLowerThird')
    assert '{club ? <ClubMark club={club} /> : S.skinned ? null : <E2ALogo />}' in reel
    look = code[code.index('export const lookOf'):code.index('const LookCtx')]
    assert 'E2A' not in look and 'MG' not in look


def test_the_studio5_fork_is_gone():
    assert not os.path.exists(os.path.join(REPO, 'template', 'src', 'lab', 'studio5', 'ClubFormatReel.tsx'))
    assert 'ClubFormatReel' not in open(os.path.join(STUDIO, 'client_flow.py')).read()
    assert "'src/lab/formats/entry.tsx'" in open(os.path.join(STUDIO, 'client_flow.py')).read()


def test_skin_nudges_a_club_colour_that_equals_e2a_gold():
    b = dict(brand('DEMO_S5_VELMORA'), secondary='#C9A24D')
    P, rep, _ = wl.whitelabel(fake_props(), b)
    assert not wl.e2a_near(P['skin']['accent'])
    assert rep['status'] != 'ERROR' or any(i['check'] == 'accent' for i in rep['issues'])


def test_pixel_detector_sees_e2a_and_ignores_club_colours():
    e2a = Image.new('RGB', (200, 200), '#060F22')
    e2a.paste(Image.new('RGB', (40, 40), '#C9A24D'), (0, 0))
    s = wl.leak_split(e2a)
    assert not s['pass'] and s['navy'] > 0.9 and s['gold'] > 0.03
    for bid in CLUBS:
        sk = wl.whitelabel(fake_props(), brand(bid))[1]['skin']
        im = Image.new('RGB', (200, 200), sk['bgDeep'])
        im.paste(Image.new('RGB', (100, 100), sk['board']['primary']), (0, 0))
        im.paste(Image.new('RGB', (40, 40), sk['accent']), (120, 120))
        assert wl.leak_split(im)['pass'], bid


# ---------------------------------------------------------------- quote: measured vs assumed
def test_cost_assumptions_label_measured_and_assumed():
    cfg = json.load(open(ce.DEFAULT_CONFIG))
    m = cfg['measured_s2']
    for k in ('render_2d_format', 'render_3d_s_per_frame', 'voice_credits_per_8s_take', 'voice_credits_5_takes'):
        assert m[k]['tag'] == 'MEASURED' and m[k]['source']
    assert m['render_2d_format']['render_s_min'] == 43 and m['render_2d_format']['render_s_max'] == 75
    assert m['render_3d_s_per_frame']['value'] == 1.5 and m['voice_credits_5_takes']['value'] == 429
    assert (m['voice_credits_per_8s_take']['min'], m['voice_credits_per_8s_take']['max']) == (84, 90)
    assert 'ASSUMPTION' in cfg['client_flow']['_doc'] and cfg['client_flow']['voice_takes_per_video'] == 1


def test_client_quote_every_line_tagged():
    cfg = json.load(open(ce.DEFAULT_CONFIG))
    Q = ce.client_quote({'name': 't', 'duration_s': 23.2, 'include_3d_option': True}, cfg,
                        {'render_s': 35.8, 'concurrency': 2, 'source': 'unit run'})
    assert Q['lines'] and all(l['tag'] in ce.TAGS and l['source'] for l in Q['lines'])
    tags = {l['label']: l['tag'] for l in Q['lines']}
    assert tags['2D render measured on this run (concurrency 2)'] == 'MEASURED'
    assert tags['credits per 8 s take (min-max)'] == 'MEASURED' and tags['3D render s/frame'] == 'MEASURED'
    assert tags['credit price'] == 'ASSUMPTION' and tags['hourly rate'] == 'ASSUMPTION'
    # one voice take: 23.2 s at 84-90 credits / 8 s
    assert Q['totals']['voice_credits'] == [round(84 / 8 * 23.2), round(90 / 8 * 23.2)]
    assert Q['totals']['render_3d_option_s'] == round(1.5 * 696, 1)
    assert 'not an offer' in Q['disclaimer'] and 'DEMO CON MARCA FICTICIA' in Q['disclaimer']
    md = ce.quote_md(Q)
    assert '**MEASURED**' in md and '**ASSUMPTION**' in md


def test_client_quote_refuses_untagged_measurement():
    cfg = json.load(open(ce.DEFAULT_CONFIG))
    cfg['measured_s2']['render_3d_s_per_frame'] = {'value': 1.5}
    with pytest.raises(ValueError):
        ce.client_quote({'duration_s': 10}, cfg)


def test_studio3_estimator_unchanged():
    E = ce.estimate(json.load(open(os.path.join(STUDIO, 'jobs', 'club_monthly_pack.json'))), json.load(open(ce.DEFAULT_CONFIG)), ce.load_measured())
    assert E['totals']['human_hours'] > 0


# ---------------------------------------------------------------- requests + flow
@pytest.mark.parametrize('req', REQS)
def test_demo_requests_are_valid_and_fictional(req):
    r, b = cf.load_request(os.path.join(STUDIO, 'requests', req))
    assert b['is_demo'] is True and r['format'] in wl.FORMATS_2D
    assert 'FICTIONAL' in r['note']


def test_bad_request_rejected(tmp_path):
    p = tmp_path / 'r.json'
    p.write_text(json.dumps({'request_id': 'x', 'club': {'brand_json': 'template/src/lab/brands/DEMO_S5_VELMORA.json'}, 'input': {'text': 'a'},
                             'format': 'reel'}))     # format2skin: mind | detail | euro are accepted now; reel is not
    with pytest.raises(ValueError):
        cf.load_request(str(p))
    assert cf.main([str(p), '--out', str(tmp_path / 'o'), '--no-render']) == 2


def test_client_flow_end_to_end_no_render(tmp_path):
    rep = cf.run(os.path.join(STUDIO, 'requests', 's5_velmora_three.json'), str(tmp_path), do_render=False)
    st = {s['stage']: s['status'] for s in rep['stages']}
    assert rep['status'] == 'PASS', rep['stages']
    assert st['pipeline'] == 'PASS' and st['whitelabel'] == 'PASS' and st['render'] == 'SKIPPED'
    for f in ('club_props.json', 'identity_sheet.jpg', 'showcase.html', 'QUOTE.md', 'quote.json', 'identity/identity.json', 'README.md'):
        assert (tmp_path / f).exists(), f
    html = (tmp_path / 'showcase.html').read_text()
    assert html.count('DEMO CON MARCA FICTICIA') >= 2 and 'Velmora Basketball Club' in html
    P = json.loads((tmp_path / 'club_props.json').read_text())
    assert P['format'] == 'three' and P['skin']['club']['disclaimer'].startswith('DEMO CON MARCA FICTICIA')


# ---------------------------------------------------------------- opt-in render: leak detector on real stills (LAB_RENDER=1)
CHROME = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'


def _still(props, png, frame):
    import subprocess
    os.makedirs('/tmp/lab', exist_ok=True)
    r = subprocess.run(['flock', '/tmp/lab/render.lock', 'npx', 'remotion', 'still', 'src/lab/formats/entry.tsx', 'FormatReel', png,
                        f'--props={props}', f'--frame={frame}', '--gl=swangle', '--timeout=240000', f'--browser-executable={CHROME}', '--log=error'],
                       cwd=os.path.join(REPO, 'template'), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    return png


@pytest.mark.skipif(os.environ.get('LAB_RENDER') != '1', reason='renders 3 stills (set LAB_RENDER=1)')
def test_rendered_leak_check_trips_on_e2a_and_passes_on_skins(tmp_path):
    sys.path.insert(0, os.path.join(REPO, 'tools', 'lab', 'formats'))
    import subprocess
    src = tmp_path / 'three.json'
    subprocess.run([sys.executable, '-I', os.path.join(REPO, 'tools', 'lab', 'formats', 'build_format.py'), '--format', 'three',
                    '--plays', 'lab-s2-pnr-drop,lab-s2-pnr-switch,lab-s2-pnr-blitz', '--out', str(src)], check=True, capture_output=True)
    props = json.loads(src.read_text())
    e2a = wl.leak_split(_still(str(src), str(tmp_path / 'e2a.png'), 130))
    assert not e2a['pass'], e2a              # the detector sees the E2A look
    for bid in ('DEMO_S5_VELMORA', 'DEMO_P10_E_SCHOOL'):
        P, rep, _ = wl.whitelabel(props, brand(bid), f'lab/brands/{bid}_crest.png')
        pp = tmp_path / f'{bid}.json'
        pp.write_text(json.dumps(P))
        sk = wl.leak_split(_still(str(pp), str(tmp_path / f'{bid}.png'), 130))
        assert sk['pass'], (bid, sk)
