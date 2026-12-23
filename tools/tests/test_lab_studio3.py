"""Lab S2 studio3: club identity generator, coach request, showcase (no render), cost estimator."""
import json
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
STUDIO = os.path.join(REPO, 'tools', 'lab', 'studio')
sys.path.insert(0, STUDIO)
import club_identity as ci  # noqa: E402
import coach_request as cr  # noqa: E402
import cost_estimator as ce  # noqa: E402

BR = os.path.join(REPO, 'template', 'src', 'lab', 'brands')
SPEC = os.path.join(REPO, 'tools', 'lab', 'factory', 'specs', 'p1-horns-two-reads.json')
BOARD = os.path.join(REPO, 'tools', 'lab', 'playbook', 'boards', 'pb2v-high-pnr-corner-lift.playbook.json')


def brand(i):
    return json.load(open(os.path.join(BR, i + '.json')))


# ---------------------------------------------------------------- 6.1 club identity
@pytest.mark.parametrize('bid', ['DEMO_P10_A_CLUB', 'DEMO_P10_B_ACADEMY_V2', 'DEMO_P10_C_FEDERATION', 'DEMO_P10_D_BRAND', 'DEMO_P10_E_SCHOOL'])
def test_demo_identities_pass(bid):
    I, rb = ci.resolve(brand(bid), crest=f'lab/brands/{bid}_crest.png')
    assert I['status'] in ('PASS', 'WARN'), I['issues']
    assert all(q['pass'] for q in I['qc'])
    assert I['disclaimer'].startswith('Concept identity')
    assert rb['v2']['display_font'] in ci.BUNDLED_FONTS and rb['v2']['body_font'] in ci.BUNDLED_FONTS


def test_three_identities_are_clearly_different():
    ids = [ci.resolve(brand(b))[0] for b in ('DEMO_P10_A_CLUB', 'DEMO_P10_D_BRAND', 'DEMO_P10_C_FEDERATION')]
    for key in (lambda I: I['layout'], lambda I: I['transition']['style'], lambda I: I['scoreboard'], lambda I: I['kit_style'],
                lambda I: I['kits']['O']['jersey'], lambda I: I['fonts']['display']):
        assert len({key(I) for I in ids}) == 3


def test_guest_kit_contrast_and_never_red():
    for b in os.listdir(BR):
        if not b.endswith('.json'):
            continue
        I, _ = ci.resolve(json.load(open(os.path.join(BR, b))))
        g = I['kits']['X']['jersey']
        assert not ci.ob.is_red_family(g)
        assert ci.ob.contrast(g, I['kits']['O']['jersey']) >= 3


def test_red_accent_is_moved_or_flagged():
    b = brand('DEMO_P10_A_CLUB')
    b['secondary'] = '#D7192B'   # red accent: rings would read as defensive errors
    I, _ = ci.resolve(b)
    assert not ci.ob.is_red_family(I['graphics']['overlay_accent']) or I['status'] == 'ERROR'
    assert any(i['check'] == 'overlay_accent' for i in I['issues'])


def test_unknown_font_falls_back_with_warn():
    I, rb = ci.resolve(brand('DEMO_P10_A_CLUB'), {'display_font': 'Comic Sans MS'})
    assert rb['v2']['display_font'] == 'Anton' and I['status'] == 'WARN'


def test_overrides_and_bad_transition():
    I, _ = ci.resolve(brand('DEMO_P10_A_CLUB'), {'layout': 'campaign', 'kit': 'contrast'})
    assert I['transition']['style'] == 'slash' and I['kit_style'] == 'contrast' and I['court']['floor'] == 'maple'
    I, _ = ci.resolve(brand('DEMO_P10_A_CLUB'), {'transition': 'spin'})
    assert I['status'] == 'ERROR'


def test_missing_crest_is_error():
    I, _ = ci.resolve(brand('DEMO_P10_A_CLUB'), crest='lab/brands/NOPE.png')
    assert I['status'] == 'ERROR'


def test_source_kinds():
    assert ci.source_kind(json.load(open(SPEC))) == 'factory_spec'
    assert ci.source_kind({'episode': {}}) == 'brand3d_props'
    assert ci.source_kind({'shots': [], 'plays': {}}) == 'episode'
    with pytest.raises(ValueError):
        ci.source_kind({'foo': 1})


def test_build_from_factory_spec(tmp_path):
    rc = ci.main([os.path.join(BR, 'DEMO_P10_D_BRAND.json'), SPEC, '--out', str(tmp_path)])
    assert rc == 0
    P = json.load(open(tmp_path / 'props.json'))
    ep = P['episode']
    assert ep['plays']['A']['id'] == 'horns-rp-a-help'      # same validated play, untouched id
    assert P['identity']['client_id'] == 'DEMO_P10_D_BRAND'
    ov = ep['shots'][0]['ov3']
    assert ov and all(o['color'] == P['identity']['graphics']['overlay_accent'] for o in ov)
    assert len(ov) <= 2                                       # Visual Standard v1: max 2 tactical overlays
    assert (tmp_path / 'IDENTITY.md').exists()
    # re-skin an existing props file (episode source) keeps the episode shots
    rc = ci.main([os.path.join(BR, 'DEMO_P10_A_CLUB.json'), str(tmp_path / 'props.json'), '--out', str(tmp_path / 'b')])
    P2 = json.load(open(tmp_path / 'b' / 'props.json'))
    assert rc == 0 and len(P2['episode']['shots']) == len(ep['shots']) and P2['brand']['client_id'] == 'DEMO_P10_A_CLUB'


# ---------------------------------------------------------------- 6.2 coach request
def test_text_request_is_blocked_with_hook_message(tmp_path):
    req = {'request_id': 't', 'concept': 'x', 'input': {'text': 'O5 screens'}, 'club': {'brand_json': os.path.join(BR, 'DEMO_P10_A_CLUB.json')}}
    rep = cr.run(req, str(tmp_path), hook=str(tmp_path / 'missing.py'))
    assert rep['status'] == 'BLOCKED_TEXT_INPUT' and 'text_to_board' in rep['stages'][0]['note']


def test_text_hook_is_used_when_present(tmp_path):
    hook = tmp_path / 'text2play.py'
    hook.write_text('import json\ndef text_to_board(text, play_id=None, name=None):\n    return json.load(open(%r))\n' % BOARD)
    board, note = cr.text_to_board('anything', 'c', str(hook))
    assert board['id'] and 'text2play' in note


def test_real_text2play_hook_builds_board():
    board, note = cr.text_to_board('1 has the ball at the top. 5 sets a ball screen for 1.', 'PnR demo')
    assert board and board['id'].startswith('lab-req-') and 'bbintel' in note


def test_board_request_end_to_end_no_render(tmp_path):
    req = {'request_id': 'e2e', 'concept': 'High PnR corner lift', 'input': {'board': BOARD},
           'club': {'brand_json': os.path.join(BR, 'DEMO_P10_C_FEDERATION.json')}, 'max_s': 6}
    rep = cr.run(req, str(tmp_path))
    assert rep['status'] == 'PASS', rep
    P = json.load(open(tmp_path / 'club_identity' / 'props.json'))
    assert P['identity']['layout'] == 'institutional'
    assert P['episode']['plays']['A']['id'].startswith('lab-board-')   # the board's own validated play, swapped in
    assert P['episode']['shots'][0]['ov3'] == []


def test_bad_club_colours_fail(tmp_path):
    req = {'request_id': 'bad', 'concept': 'x', 'input': {'board': BOARD},
           'club': {'name': 'Grey Mid Club', 'short': 'GM', 'type': 'club', 'colors': 'not-a-colour'}}
    rep = cr.run(req, str(tmp_path), skip_ts_qc=True)
    assert rep['status'] == 'FAIL' and rep['stages'][-1]['stage'] == 'club'


# ---------------------------------------------------------------- 6.4 cost estimator
JOB = {'name': 't', 'customisation': 'identity', 'revisions': 1, 'versions': 1, 'narration': True,
       'deliverables': [{'type': 'tactical_reel', 'duration_s': 30, 'count': 2}]}
CFG = json.load(open(ce.DEFAULT_CONFIG))


def test_measured_figures_found_with_sources():
    M = ce.load_measured()
    assert M['spf_brand3d']['value'] == pytest.approx(3.36) and M['spf_brand3d']['tag'] == 'MEASURED'
    assert M['spf_brand3d']['source'].startswith('docs/innovation-lab/factory/AUDIT.md:')
    assert M['spf_vi3d']['value'] >= M['spf_vi3d_bench_c1']['value']
    assert M['spf_2d']['value'] == pytest.approx(33.8 / 156, rel=1e-3)
    assert all(v['tag'] in ('MEASURED', 'DERIVED') for v in M.values())


def test_missing_measurement_fails(tmp_path):
    with pytest.raises(LookupError):
        ce.load_measured(str(tmp_path))


def test_every_line_tagged_and_totals_consistent():
    E = ce.estimate(JOB, CFG, ce.load_measured())
    assert {l['tag'] for l in E['lines']} <= {'MEASURED', 'ASSUMPTION', 'DERIVED'}
    assert {'MEASURED', 'ASSUMPTION', 'DERIVED'} <= {l['tag'] for l in E['lines']}
    t = E['totals']
    assert t['indicative_price'] == pytest.approx(t['total_cost'] / (1 - CFG['margin_target']), rel=1e-3)
    assert 'not an offer' in E['disclaimer']
    # render: 900 frames x 3.36 x 1.3 + overhead, x2 videos x (1 + 0.5) + 2 covers
    M = ce.load_measured()
    one = 900 * 3.36 * CFG['machine_load_factor'] + M['render_overhead_s']['value'] + M['bundle_s']['value']
    exp = (one * 2 * 1.5 + 2 * M['cover_still_s']['value']) / 3600
    assert t['render_hours'] == pytest.approx(exp, rel=1e-3)


def test_revisions_versions_customisation_monotonic():
    M = ce.load_measured()
    base = ce.estimate(JOB, CFG, M)['totals']
    more_rev = ce.estimate({**JOB, 'revisions': 3}, CFG, M)['totals']
    more_ver = ce.estimate({**JOB, 'versions': 3}, CFG, M)['totals']
    plays = ce.estimate({**JOB, 'customisation': 'identity_plus_plays'}, CFG, M)['totals']
    assert more_rev['render_hours'] > base['render_hours'] and more_rev['human_hours'] > base['human_hours']
    assert more_ver['render_hours'] > base['render_hours']
    assert plays['human_hours'] > base['human_hours']


def test_versions_reuse_the_voice_take():
    M = ce.load_measured()
    narr = lambda E: next(l['value'] for l in E['lines'] if l['label'].startswith('narration cost ('))
    assert narr(ce.estimate(JOB, CFG, M)) == narr(ce.estimate({**JOB, 'versions': 4, 'revisions': 3}, CFG, M))


def test_bad_margin_and_customisation_rejected():
    M = ce.load_measured()
    with pytest.raises(ValueError):
        ce.estimate(JOB, {**CFG, 'margin_target': 1.0}, M)
    with pytest.raises(ValueError):
        ce.estimate({**JOB, 'customisation': 'gold'}, CFG, M)


def test_cli_writes_md_and_json(tmp_path):
    jp = tmp_path / 'job.json'
    jp.write_text(json.dumps(JOB))
    assert ce.main([str(jp), '--md', str(tmp_path / 'e.md'), '--json', str(tmp_path / 'e.json')]) == 0
    assert 'MEASURED' in (tmp_path / 'e.md').read_text()


# ---------------------------------------------------------------- 6.3 showcase (no render)
def test_showcase_no_render(tmp_path):
    import showcase
    log = showcase.build('federation', str(tmp_path), render=False)
    st = dict((k, v) for k, v in log['steps'])
    assert st['01_reel_candidate'] in ('PASS', 'WARN') and st['02_tactical_animation'] == 'PASS' and st['05_pitch_pack'] == 'PASS'
    for f in ('SHOWCASE.md', '04_comparison_sheet.jpg', '03_education_sample/lesson_card.png', '05_format_proposal/one_page.pdf',
              '05_format_proposal/FORMAT_PROPOSAL.md', 'INTERNAL_ESTIMATE.md'):
        assert (tmp_path / f).exists(), f
    prop = (tmp_path / '05_format_proposal' / 'FORMAT_PROPOSAL.md').read_text()
    assert 'EUR' not in prop and 'No prices' in prop
    assert 'Concept identity' in (tmp_path / 'SHOWCASE.md').read_text()


def test_showcase_refuses_real_client(tmp_path):
    import showcase
    b = brand('DEMO_P10_A_CLUB')
    b['is_demo'] = False
    bp = tmp_path / 'real.json'
    bp.write_text(json.dumps(b))
    with pytest.raises(SystemExit):
        showcase.build('club', str(tmp_path / 'o'), str(bp), render=False)


def test_floor_switch_and_outro_follows_layout_override():
    I, rb = ci.resolve(brand('DEMO_P10_B_ACADEMY_V2'), {'layout': 'institutional', 'floor': 'maple'})
    assert I['status'] != 'ERROR', I['issues']
    assert I['court']['floor'] != 'maple' and any(i['check'] == 'floor' for i in I['issues'])
    assert rb['v2']['outro'] == 'institutional'


def test_apron_word_moves_the_crest():
    I, _ = ci.resolve(brand('DEMO_P10_A_CLUB'), {'apron': 'short'})
    assert I['court']['word'] == 'IV' and I['court']['logoY'] > 11
    I, _ = ci.resolve(brand('DEMO_P10_A_CLUB'))
    assert I['court']['word'] == '' and I['court']['logoY'] == 10.6
