#!/usr/bin/env python3
"""Tests for tools/lab/client/onboard_brand.py (good and bad inputs). Run:
  python3 -m pytest -q tools/lab/client/test_onboard_brand.py     (or: python3 tools/lab/client/test_onboard_brand.py)"""
import contextlib, io, json, os, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import onboard_brand as ob  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ROOT = ob.ROOT

def run(*args):
    """returns (rc, preflight dict or None, out dir)"""
    d = tempfile.mkdtemp(prefix='onboard_test_')
    argv = list(args) + ['--out', d, '--crest-dir', d]
    if '--ts' in argv:
        argv.remove('--ts')
    else:
        argv.append('--skip-ts-qc')
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            rc = ob.main(argv)
        except SystemExit as e:   # argparse usage error
            rc = 1 if e.code else 0
    rd = os.path.join(d, 'preflight')
    pf = [f for f in os.listdir(rd) if f.endswith('.preflight.json')] if os.path.isdir(rd) else []
    return rc, (json.load(open(os.path.join(rd, pf[0]))) if pf else None), d

def codes(pf, sev=None):
    return [i['code'] for i in pf['findings'] if sev is None or i['severity'] == sev]

def logo(path, size=(800, 800), mode='RGBA', mark=0.8, colour=(240, 240, 240, 255), empty=False):
    im = Image.new(mode, size, (0, 0, 0, 0) if mode == 'RGBA' else (255, 255, 255))
    if not empty:
        w, h = size; m = (1 - mark) / 2
        ImageDraw.Draw(im).ellipse([w * m, h * m, w * (1 - m), h * (1 - m)], fill=colour if mode == 'RGBA' else colour[:3])
    im.save(path); return path

BASE = ['--name', 'Kestrel Bay College Basketball', '--short', 'KB', '--type', 'academy', '--tone', 'school']

class WaveF(unittest.TestCase):
    """Wave F polishmg: opt-in league / school types, Talvero fixed variant (amber accent, supersedes)"""
    def test_league_and_school_types(self):
        for kind, eyebrow in (('league', 'League tactics'), ('school', 'School basketball programme')):
            rc, pf, d = run('--name', 'Ostrava Pine Basketball', '--short', 'OP', '--type', kind, '--colors', '#1D2B6B,#F2C14E', '--id', f'DEMO_T_{kind.upper()}')
            self.assertEqual(rc, 0, pf['findings'])
            self.assertEqual(pf['brand']['v2']['kind'], kind); self.assertEqual(pf['brand']['v2']['eyebrow'], eyebrow)
            self.assertEqual(pf['tone'], ob.TONE_ALIASES.get(ob.TYPE_DEFAULT_TONE[kind], ob.TYPE_DEFAULT_TONE[kind]))
            self.assertIn(f'not a real {kind}', open(os.path.join(d, 'preflight', f'DEMO_T_{kind.upper()}.preflight.md')).read())
        self.assertEqual(ob.TYPE_DEFAULT_TONE['academy'], 'development')   # existing types unchanged

    def test_school_demo_file_is_the_onboarding_output(self):
        rc, pf, d = run(*BASE[:5], 'school', '--colors', '#123F35,#8FD3E8', '--id', 'DEMO_P10_E_SCHOOL', '--rival', 'VIS')
        self.assertEqual(rc, 0, pf['findings'])
        self.assertEqual(json.load(open(os.path.join(d, 'DEMO_P10_E_SCHOOL.json'))),
                         json.load(open(os.path.join(ROOT, 'template', 'src', 'lab', 'brands', 'DEMO_P10_E_SCHOOL.json'))))

    def test_talvero_original_fails_red_and_v2_passes(self):
        common = ['--name', 'Talvero Rise Academy', '--short', 'TR', '--type', 'academy', '--tone', 'development', '--rival', 'DEV', '--floor', 'ash']
        rc, pf, _ = run(*common, '--colors', '#FFF6EA,#D9531A,#1E1E24', '--id', 'DEMO_P10_B_ACADEMY')
        self.assertEqual(rc, 2); self.assertIn('accent_vs_error', codes(pf, 'ERROR'))
        rc, pf, d = run(*common, '--colors', '#FFF6EA,#B86E00,#1E1E24', '--id', 'DEMO_P10_B_ACADEMY_V2', '--supersedes', 'DEMO_P10_B_ACADEMY')
        self.assertEqual(rc, 0, pf['findings']); self.assertEqual(pf['warnings'], 0)
        self.assertNotIn('accent_vs_error', codes(pf))
        b = json.load(open(os.path.join(d, 'DEMO_P10_B_ACADEMY_V2.json')))
        self.assertEqual(b['supersedes'], 'DEMO_P10_B_ACADEMY')
        self.assertEqual(b, json.load(open(os.path.join(ROOT, 'template', 'src', 'lab', 'brands', 'DEMO_P10_B_ACADEMY_V2.json'))))


class Good(unittest.TestCase):
    def test_good_two_colours_full_chain(self):
        rc, pf, d = run(*BASE, '--colors', '#123F35,#8FD3E8', '--id', 'DEMO_T_GOOD', '--ts')
        self.assertEqual(rc, 0, pf['findings'])
        self.assertEqual(pf['status'], 'PASS')
        b = json.load(open(os.path.join(d, 'DEMO_T_GOOD.json')))
        self.assertTrue(b['is_demo']); self.assertEqual(b['v2']['kind'], 'academy')
        self.assertTrue(all(q['pass'] for q in pf['qc']))
        self.assertIn('ts_qc', codes(pf, 'INFO'))              # lab-brand-qc.mts ran and passed
        self.assertTrue(os.path.isfile(os.path.join(d, 'DEMO_T_GOOD_crest.png')))
        self.assertTrue(os.path.isfile(os.path.join(d, 'preflight', 'DEMO_T_GOOD.preflight.md')))

    def test_single_colour_derives_accent(self):
        rc, pf, _ = run(*BASE, '--colors', '#1D2B6B')
        self.assertEqual(rc, 0, pf['findings'])
        self.assertIn('accent_derived', codes(pf))
        self.assertNotEqual(pf['brand']['secondary'], '#1D2B6B')

    def test_bad_text_colour_is_replaced(self):
        rc, pf, _ = run(*BASE, '--colors', '#123F35,#8FD3E8,#2A2A2A')
        self.assertEqual(rc, 0); self.assertIn('ink_low_contrast', codes(pf, 'FIXED'))
        self.assertGreaterEqual(ob.contrast(pf['brand']['ink'], pf['brand']['primary']), 4.5)

    def test_red_identity_is_only_a_warning(self):
        rc, pf, _ = run('--name', 'Ashgrove Rovers', '--short', 'AR', '--type', 'club', '--colors', '#B3122E,#D5DAE1')
        self.assertEqual(rc, 0, pf['findings']); self.assertIn('primary_red_family', codes(pf, 'WARN'))

    def test_accent_low_contrast_autofixed(self):
        # light primary + mid orange: fails the rival-kit check, darkened in hue (the P10 B case: #E85D1A)
        rc, pf, _ = run('--name', 'Duneview Juniors', '--short', 'DJ', '--type', 'academy', '--colors', '#FFF6EA,#3FA34D')
        self.assertIn('accent_adjusted', codes(pf, 'FIXED'))
        self.assertTrue(all(q['pass'] for q in pf['qc']))

    def test_real_client_with_authorised_logo(self):
        p = logo(os.path.join(tempfile.mkdtemp(), 'l.png'))
        rc, pf, d = run('--name', 'Client Test Club', '--short', 'CT', '--type', 'club', '--colors', '#0E2A47,#F2C14E',
                        '--real-client', '--logo', p, '--logo-authorised')
        self.assertEqual(rc, 0, pf['findings'])
        self.assertFalse(pf['brand']['is_demo']); self.assertIn('real_client', codes(pf, 'WARN'))
        self.assertTrue(os.path.isfile(os.path.join(d, 'CLIENT_CT_logo.png')))

    def test_port_matches_existing_demos(self):
        # the Python port must give the numbers lab-brand-qc.mts printed for the P10 demos (README of the showroom)
        want = {'A_CLUB': 13.52, 'B_ACADEMY': 4.45, 'C_FEDERATION': 7.42, 'D_BRAND': 19.67}
        for k, v in want.items():
            b = json.load(open(os.path.join(ROOT, f'template/src/lab/brands/DEMO_P10_{k}.json')))
            q = {r['check']: r for r in ob.derive_qc(b)}
            self.assertAlmostEqual(q['number_on_jersey']['value'], v, places=1)
            self.assertTrue(all(r['pass'] for r in q.values()), k)

class Bad(unittest.TestCase):
    def test_mid_tone_primary_fails_then_autofix(self):
        rc, pf, d = run(*BASE, '--colors', '#7A7A7A,#0B3D91')
        self.assertEqual(rc, 2); self.assertIn('primary_mid_tone', codes(pf, 'ERROR'))
        self.assertFalse([f for f in os.listdir(d) if f.endswith('.json') and 'preflight' not in f])  # no brand JSON
        rc, pf, _ = run(*BASE, '--colors', '#7A7A7A,#0B3D91', '--autofix-primary')
        self.assertEqual(rc, 0, pf['findings']); self.assertIn('primary_mid_tone', codes(pf, 'FIXED'))

    def test_red_accent_refused(self):
        rc, pf, _ = run(*BASE, '--colors', '#0B1F3A,#E3262B')
        self.assertEqual(rc, 2); self.assertIn('accent_is_red', codes(pf, 'ERROR'))

    def test_accent_close_to_error_red_refused(self):
        rc, pf, _ = run(*BASE, '--colors', '#FFF6EA,#D9531A')
        self.assertEqual(rc, 2); self.assertIn('accent_vs_error', codes(pf, 'ERROR'))

    def test_colour_close_to_court(self):
        rc, pf, _ = run(*BASE, '--colors', '#141414,#B5793F')   # tan accent on maple parquet
        self.assertTrue({'court_floor', 'court_close'} & set(codes(pf)), pf['findings'])
        if 'court_floor' in codes(pf):
            self.assertNotEqual(pf['brand']['v2']['floor'], 'maple')

    def test_wordmark_overflow_switches_intro(self):
        # 'BASKETBALL' at 200 px Inter Tight is ~1270 px > the 900 px grid card (seen clipped in the first E still)
        rc, pf, _ = run(*BASE, '--colors', '#123F35,#8FD3E8')
        self.assertIn('wordmark_overflow', codes(pf, 'FIXED')); self.assertNotEqual(pf['brand']['v2']['intro'], 'grid')
        rc, pf, _ = run(*BASE, '--colors', '#123F35,#8FD3E8', '--intro', 'grid')   # forced layout: reported, not changed
        self.assertIn('wordmark_overflow', codes(pf, 'WARN')); self.assertEqual(pf['brand']['v2']['intro'], 'grid')

    def test_real_name_refused_for_demo(self):
        rc, pf, _ = run('--name', 'Sydney Kings Academy', '--short', 'SK', '--type', 'academy', '--colors', '#2A1A5E,#F2C14E')
        self.assertEqual(rc, 2); self.assertIn('real_name', codes(pf, 'ERROR'))

    def test_bad_inputs(self):
        for cols in ('#12345G', '#111111,#222222,#333333,#444444'):
            rc, pf, _ = run(*BASE, '--colors', cols); self.assertEqual(rc, 2, cols)
        rc, pf, _ = run('--name', 'Xy Test', '--short', 'TOOLONG', '--type', 'academy', '--colors', '#123F35')
        self.assertIn('bad_short', codes(pf, 'ERROR'))
        rc, pf, _ = run(*BASE[:5], 'stadium', '--colors', '#123F35')
        self.assertEqual(rc, 2)   # type must be club | academy | federation | brand | league | school

    def test_logo_problems(self):
        t = tempfile.mkdtemp()
        cases = {'logo_too_small': ('ERROR', logo(os.path.join(t, 's.png'), size=(120, 120))),
                 'logo_no_alpha': ('WARN', logo(os.path.join(t, 'n.png'), mode='RGB', colour=(20, 60, 160, 255))),
                 'logo_empty': ('ERROR', logo(os.path.join(t, 'e.png'), empty=True)),
                 'logo_padding': ('WARN', logo(os.path.join(t, 'p.png'), mark=0.3)),
                 'logo_low_contrast': ('WARN', logo(os.path.join(t, 'c.png'), colour=(20, 64, 54, 255)))}
        for code, (sev, path) in cases.items():
            rc, pf, _ = run(*BASE, '--colors', '#123F35,#8FD3E8', '--logo', path)
            self.assertIn(code, codes(pf, sev), (code, pf['findings']))
        rc, pf, _ = run(*BASE, '--colors', '#123F35,#8FD3E8', '--logo', os.path.join(t, 'missing.png'))
        self.assertIn('logo_missing', codes(pf, 'ERROR'))
        rc, pf, _ = run('--name', 'Client Test Club', '--short', 'CT', '--type', 'club', '--colors', '#0E2A47,#F2C14E',
                        '--real-client', '--logo', cases['logo_padding'][1])
        self.assertIn('logo_not_authorised', codes(pf, 'ERROR'))

class PitchPack(unittest.TestCase):
    def test_sheet_for_every_demo(self):
        import pitch_pack
        d = tempfile.mkdtemp()
        for k in ('A_CLUB', 'B_ACADEMY', 'C_FEDERATION', 'D_BRAND', 'E_SCHOOL'):
            with contextlib.redirect_stdout(io.StringIO()):   # stills dir empty: framed gaps, layout must still fit
                pitch_pack.main([os.path.join(ROOT, f'template/src/lab/brands/DEMO_P10_{k}.json'), d, k, os.path.join(d, k)])
            im = Image.open(os.path.join(d, k + '.jpg'))
            self.assertEqual(im.size, (1654, 2339))
            self.assertGreater(os.path.getsize(os.path.join(d, k + '.pdf')), 10000)

if __name__ == '__main__':
    unittest.main(verbosity=2)
