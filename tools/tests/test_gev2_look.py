"""E2A Graphics Engine V2 / LOOK: the measuring tool (tools/gev2/legibility.py) on pictures whose answer is known.
  python3 -m pytest -q tools/tests/test_gev2_look.py"""
import importlib.util
import os
import re

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
S = importlib.util.spec_from_file_location('gev2_legibility', os.path.join(ROOT, 'tools', 'gev2', 'legibility.py'))
LG = importlib.util.module_from_spec(S)
S.loader.exec_module(LG)


def scene(kit_o=(20, 40, 90), kit_x=(240, 240, 235), floor=(200, 150, 90), ball=(200, 80, 30), digits=(255, 255, 255)):
    """1080 x 1920: one player of each team (a slab with digits 60 px high), a ball of 48 px"""
    img = np.zeros((1920, 1080, 3), np.uint8); img[:] = floor
    m = np.zeros_like(img); m[:] = (0, 0, 64)
    for x0, kit, cloth, dig in ((200, kit_o, (255, 0, 0), (255, 0, 255)), (640, kit_x, (0, 255, 0), (0, 255, 255))):
        img[800:1100, x0:x0 + 160] = kit; m[800:1100, x0:x0 + 160] = cloth
        img[860:920, x0 + 50:x0 + 80] = digits if x0 < 500 else (20, 30, 60); m[860:920, x0 + 50:x0 + 80] = dig
        img[1100:1200, x0 + 20:x0 + 60] = (120, 80, 60); m[1100:1200, x0 + 20:x0 + 60] = tuple(c // 2 for c in cloth)
    yy, xx = np.mgrid[0:1920, 0:1080]
    b = (yy - 1400) ** 2 + (xx - 540) ** 2 <= 24 ** 2
    img[b] = ball; m[b] = (0, 0, 255)
    return img, m


def test_sizes_are_exact():
    r = LG.measure(*scene())
    assert r['digits']['px'] == 60 and r['digits']['px360'] == 20.0 and len(r['digits']['seen']) == 2
    assert abs(r['ball']['px'] - 49) <= 1


def test_contrast_follows_the_kit():
    far = LG.measure(*scene())['views']['large']['O']['dE']
    near = LG.measure(*scene(kit_o=(190, 145, 88)))
    assert far > 50 and near['views']['large']['O']['dE'] < 8
    assert any('team O' in n for n in near['notes'])


def test_contrast_is_the_lab_distance():
    a, b = (20, 40, 90), (200, 150, 90)
    L = LG.lab(LG.linear(np.array([[a, b]], np.uint8)))[0]
    assert LG.measure(*scene(kit_o=a, floor=b))['views']['large']['O']['dE'] == pytest.approx(np.linalg.norm(L[0] - L[1]), abs=0.6)


def test_lab_reference_values():
    L = LG.lab(LG.linear(np.array([[(255, 255, 255), (255, 0, 0), (0, 0, 0)]], np.uint8)))[0]
    assert np.allclose(L[0], (100, 0, 0), atol=0.6) and np.allclose(L[1], (53.2, 80.1, 67.2), atol=0.8) and np.allclose(L[2], 0, atol=0.1)


def test_red_and_green_collapse_for_deuteranopia_only():
    r = LG.measure(*scene(kit_o=(150, 60, 40), floor=(90, 110, 40)))['views']
    assert r['deuteranopia']['O']['dE'] < 0.45 * r['large']['O']['dE']


def test_grey_keeps_only_lightness():
    r = LG.measure(*scene(kit_o=(20, 90, 200), floor=(140, 85, 30)))['views']
    assert r['large']['O']['dE'] > 60 and r['grey']['O']['dE'] < 12


def test_low_brightness_costs_contrast():
    r = LG.measure(*scene())['views']
    assert r['dim45']['O']['ratio'] < r['large']['O']['ratio'] and r['dim45']['X']['dE'] < r['large']['X']['dE']


def test_blown_and_crushed():
    img, m = scene(); img[:192] = 255; img[-192:] = 0
    r = LG.measure(img, m)
    assert r['blown'] == pytest.approx(10, abs=0.2) and r['crushed'] == pytest.approx(10, abs=0.2)
    assert any('blown' in n for n in r['notes'])


def test_clipped_cloth_is_counted_per_team():
    r = LG.measure(*scene(kit_o=(0, 0, 0), kit_x=(255, 255, 255)))['cloth_clip']
    assert r['O'] == {'blown': 0.0, 'crushed': 100.0} and r['X'] == {'blown': 100.0, 'crushed': 0.0}
    assert all(v == 0 for q in LG.measure(*scene())['cloth_clip'].values() for v in q.values())


def test_a_player_in_front_of_the_other_is_not_background():
    """the ring counts free floor only: a white defender behind a navy attacker must not raise his contrast"""
    img, m = scene(kit_o=(195, 148, 90)); img[800:1100, 360:400] = 255; m[800:1100, 360:400] = (0, 255, 0)
    assert LG.measure(img, m)['views']['large']['O']['dE'] < 8


def test_phone_version_is_360_wide():
    assert LG.version(scene()[0], 'phone').shape == (640, 360, 3)


def test_frame_times_ignore_the_first_frame_and_need_every_shot():
    log = '\n'.join(f'[browser] gev2 frame {f}: {ms} ms | pose 1 | calls 9 tris 9' for f, ms in ((0, 9000), (0, 2000), (1, 1300), (2, 1200), (0, 8000), (1, 1500), (2, 1600)))
    assert LG.frame_times(log, 2) == [1200, 1500]
    assert LG.frame_times(log, 3) is None and LG.frame_times('', 1) is None


def test_every_axis_has_an_override():
    assert set(LG.OVER) == set(LG.AXES)
    src = open(os.path.join(ROOT, 'template', 'src', 'gev2', 'lights.ts')).read()
    assert all(f'  {n}: {{' in src for n in LG.AXES['lights']) and len(LG.AXES['lights']) >= 12
    src = open(os.path.join(ROOT, 'template', 'src', 'gev2', 'styles.ts')).read()
    assert all(f'  {n}: {{' in src for n in LG.AXES['styles'])


# ---------------------------------------------------------------- presets as data (read from the TypeScript source)
import re  # noqa: E402

SRC = os.path.join(ROOT, 'template', 'src', 'gev2')


def names(file, const):
    """keys of one `export const X = {...} satisfies` table"""
    t = open(os.path.join(SRC, file)).read()
    body = t[t.index(f'export const {const} = {{'):]
    return set(re.findall(r'^  (\w+): \{', body[:body.index('} satisfies')], re.M))


def styles():
    t = open(os.path.join(SRC, 'styles.ts')).read()
    body = t[t.index('export const STYLES = {'):t.index('} satisfies Record<string, Style>')]
    parts = re.split(r'^  (\w+): \{name:', body, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


def test_the_three_final_directions_exist_and_the_old_names_still_work():
    S = styles()
    assert {'signatureV2', 'cinematic3d', 'tacticalPro'} <= set(S)
    assert {'signature', 'cinematic', 'tacticalStudio', 'darkElite', 'whiteLab', 'hybridBroadcast', 'nightGlass', 'goldenHour'} <= set(S)


def test_every_style_points_to_presets_that_exist():
    L, G, A, K, W = names('lights.ts', 'LIGHTS'), names('post.ts', 'GRADES'), names('Arena.tsx', 'ARENAS'), names('kits.ts', 'KITS'), names('Court.tsx', 'WOODS')
    for n, t in styles().items():
        get = lambda k: re.search(k + r": '(\w+)'", t)
        assert get('light')[1] in L and get('grade')[1] in G, n
        own = re.search(r'wood: \{([^}]*)\}', t)            # a board of its own (Court.tsx: WoodName | Wood) must be complete
        assert get('wood')[1] in W if own is None else set(re.findall(r'(\w+):', own[1])) >= {'light', 'dark', 'tone', 'grain', 'gap', 'rough', 'reflect'}, n
        assert get('arena') is None or get('arena')[1] in A, n
        o, x = re.search(r"kits: \{O: '(\w+)', X: '(\w+)'\}", t).groups()
        assert o in K and x in K and o != x and not {o, x} & {'maskO', 'maskX'}, n


def test_final_directions_share_one_court_design():
    S = styles()
    assert all('...E2A_COURT' in S[n] for n in ('signatureV2', 'cinematic3d', 'tacticalPro'))


def test_no_red_in_the_look():
    """red belongs to a defensive error alone: no court, arena, light or grade colour may be red (rim iron and ball are objects, not colours of the look)"""
    for f in ('styles.ts', 'lights.ts', 'post.ts'):
        for h in re.findall(r"'#([0-9A-Fa-f]{6})'", open(os.path.join(SRC, f)).read()):
            r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
            assert not (r > 150 and g < 0.45 * r and b < 0.45 * r), (f, h)


def test_the_varnish_never_goes_back_to_dots():
    """lamps stay out of the mirror image: neither the truss lamps nor the roof lamps are drawn by the mirror camera"""
    t = open(os.path.join(SRC, 'Arena.tsx')).read()
    assert 'face.layers.enable(1)' not in t and re.search(r'cam\.layers\.isEnabled\(0\) \? roof[^:]*: 0;', t)


@pytest.mark.parametrize('cam', ['tactical', 'hero', 'top'])
def test_the_flicker_test_has_a_still_camera(tmp_path, cam):
    """blink.py is only valid when nothing but the players moves: no follow camera, one second at normal speed, PRODUCTION"""
    import json, subprocess
    for style in ('signatureV2', 'cinematic3d', 'tacticalPro'):
        subprocess.run([f'{ROOT}/tools/gev2/flick.sh', style, cam, 'no-bundle', str(tmp_path)], env={**os.environ, 'DRY': '1'}, check=True, capture_output=True)
        s = json.load(open(tmp_path / f'flick_{style}_{cam}.json'))
        assert s['style'] == style and s['tier'] == 'PRODUCTION' and s['duration'] * s['fps'] == 30 and s['time'] == [[0, 2.0], [1, 3.0]]
        assert len(s['camera']) == 1 and all(isinstance(v, (int, float)) for v in s['camera'][0]['rig']['target'])


def test_varnish_check_finds_a_dot_and_its_disappearance():
    spec = importlib.util.spec_from_file_location('varnish_check', os.path.join(ROOT, 'tools/gev2/varnish_check.py'))
    V = importlib.util.module_from_spec(spec); spec.loader.exec_module(V)
    y, x = np.mgrid[0:240, 0:240]
    floor = np.full((240, 240), 60.0)
    dot = floor + 25 * np.exp(-((x - 120) ** 2 + (y - 120) ** 2) / (2 * 14 ** 2))
    n, before, after = V.dots(dot, floor)
    assert n == 1 and before > 8 and abs(after) < 0.01
    assert V.dots(floor, floor)[0] == 0 and V.text_range(floor) == 0


def test_owner_pages_show_every_preset_and_name_what_is_missing(tmp_path):
    """one field per preset, title with the real count, the frame of the style stands in for its own light / grade / floor, a hole is reported"""
    import sys
    from PIL import Image
    sys.path.insert(0, os.path.join(ROOT, 'tools/gev2'))
    import legibility as L
    import look_pages as P
    assert set(P.LAYOUT) == set(P.TITLE) and all(set(m) <= set(L.AXES[ax]) for ax, m in (('styles', P.USE), ('lights', P.USE), ('grades', P.USE), ('floors', P.FLOOR)))
    frame = lambda name: Image.new('RGB', (270, 480), '#808080').save(tmp_path / name)
    for ax in P.LAYOUT:
        for n in L.AXES[ax]:
            if n != P.BASE.get(ax): frame(f'{ax}_{n}_tactical.jpg')
    for ax, (cols, y0, y1) in P.LAYOUT.items():
        S, miss = P.page(ax, str(tmp_path), str(tmp_path / 'out')); a = np.asarray(S.convert('RGB')).astype(int)
        assert S.width == 2000 and not miss and (tmp_path / 'out' / f'{len(L.AXES[ax])}_{ax}.jpg').exists()
        grey = (abs(a - 128).max(-1) < 3).mean() * a.shape[0] * a.shape[1]; w = (2000 - 88 - (cols - 1) * 20) // cols
        assert abs(grey / (len(L.AXES[ax]) * w * w * (y1 - y0) * 16 / 9) - 1) < 0.02
    os.remove(tmp_path / 'styles_nightGlass_tactical.jpg')
    assert P.page('styles', str(tmp_path), str(tmp_path / 'out'))[1] == ['nightGlass']


def test_every_name_of_the_sheets_exists_in_the_engine():
    src = {k: open(os.path.join(ROOT, 'template/src/gev2', f)).read() for k, f in {'styles': 'styles.ts', 'lights': 'lights.ts', 'grades': 'post.ts', 'floors': 'Court.tsx'}.items()}
    for axis, text in src.items():
        for n in LG.AXES[axis]:
            assert re.search(rf'^\s*{n}: \{{', text, re.M), f'{axis}: {n}'


def test_look_lab_keeps_the_film_and_makes_one_frame_per_take():
    sp = importlib.util.spec_from_file_location('gev2_look_lab', os.path.join(ROOT, 'tools', 'gev2', 'look_lab.py'))
    lab = importlib.util.module_from_spec(sp); sp.loader.exec_module(lab)
    film = {'shots': [{'style': 'tacticalPro', 'duration': 9, 'cut': 1, 'fx': [1], 'overrides': {'arena': {'side': 25}}}]}
    s = lab.spec(film, 0, 60, [['a', {'light': 'tacticalV21'}], ['b', {}], ['c', {'court': {'wood': 'courtMatt'}}]], bare=True)
    assert s['duration'] == pytest.approx(3 / 30) and s['takes']['at'] == 2 and len(s['takes']['list']) == 3
    assert 'cut' not in s and 'fx' not in s and s['overrides'] == {'arena': {'side': 25}}
    assert 'fx' in lab.spec(film, 0, 60, [['a', {}]]) and film['shots'][0]['cut'] == 1
