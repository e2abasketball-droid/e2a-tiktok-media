"""Sheets of the final report and the film of the styles: nothing forgotten, nothing too big, every cut on the beat. No render."""
import json
import os
import pathlib
import re
import sys

import pytest

R = pathlib.Path(__file__).resolve().parents[2]
for d in ('tools/gev2', 'tools/gev2/pieces'):
    sys.path.insert(0, str(R / d))
import compare_final as F  # noqa: E402
import legibility as L  # noqa: E402
import styles_film as M  # noqa: E402

ANIM = pathlib.Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim')) / 'gev2-spain.anim.json'
baked = pytest.mark.skipif(not ANIM.exists(), reason='no baked bodies on this machine')


def names_in_styles_ts():
    s = (R / 'template/src/gev2/styles.ts').read_text()
    return re.findall(r"^  (\w+): \{name: '", s, re.M)


def test_every_style_and_light_is_shown():
    want = names_in_styles_ts()
    assert len(want) >= 11
    assert sorted(x[0] for x in F.STYLES) == sorted(want) == sorted(L.AXES['styles'])
    assert sorted(x[0] for x in M.LOOKS) == sorted(want)
    assert sorted(x[0] for x in F.LIGHTS) == sorted(L.AXES['lights'])
    final = {n for n, *_, f in F.STYLES if f}
    assert final == {n for n, *_, f in F.LIGHTS if f} == {'signatureV2', 'cinematic3d', 'tacticalPro'}


def test_page_stays_small(tmp_path, monkeypatch):
    """the promise to the owner: at most 2,400 px wide and 1.5 MB, whatever is on the sheet"""
    import numpy as np
    monkeypatch.setattr(F, 'FINAL', tmp_path)
    noise = F.Image.fromarray(np.random.default_rng(1).integers(0, 255, (960, 540, 3), dtype=np.uint8).repeat(2, 0).repeat(2, 1))
    p = F.Page('00', 'Prueba', 'Una línea con acentos: ñ, á, ü, ¿?')
    p.row([('uno', [('ANTES', noise), ('AHORA', noise)]), ('dos', [('ANTES', noise), ('AHORA', noise)])])
    p.notes(('A', 'texto ' * 40), ('B', 'texto ' * 10))
    p.save('x')
    im = F.Image.open(tmp_path / 'x.jpg')
    assert im.width <= 2400 and p.y == im.height
    assert (tmp_path / 'x.jpg').stat().st_size < 1_500_000


def test_wrap_keeps_every_word():
    f = F.font('inter', 30, 500)
    t = 'La cámara sabe quién importa en cada momento'
    lines = F.wrap(t, f, 200)
    assert ' '.join(lines) == t and all(f.getlength(x) <= 200 for x in lines if ' ' in x)


@baked
def test_film_cuts_on_the_beat_and_compares_the_same_picture():
    E, n = M.build()
    beat, at = 60 / 118, 0.0
    assert 30 <= n / 30 <= 36
    first = E['shots'][0]
    for i, s in enumerate(E['shots']):
        assert abs(at - i * 6 * beat) <= 0.5 / 30 + 1e-3      # never more than half a frame beside the beat, and it does not add up
        assert s['camera'] == first['camera'] and s['time'] == first['time'] and s['anim'] == first['anim']
        at += s['duration']
    t0, t1 = first['time'][0][1], first['time'][-1][1]
    P = first['play']['marks']
    assert t0 < P['contact.pnr'] and t1 > P['lob.catch']      # both ends: the screen is seen, the ball is not cut in the air
    assert abs((t1 - t0) - 6 * beat) < 0.01                   # real speed
    low = [x for x in E['layers'] if x['type'] == 'lower']
    assert len(low) == len(E['shots'])
    for x in low:      # EDIT.md: 0.45 s + 0.055 s per letter
        assert x['t1'] - x['t0'] >= 0.45 + 0.055 * len(x['args']['title'] + x['args']['sub'])


@baked
def test_broadcast_tags_come_one_after_the_other():
    E, _ = M.build(only=['hybridBroadcast'])
    s, tags = E['shots'][0], E['shots'][0]['labels']
    assert [x['text'] for x in tags] == [f'{M.shirt("O1")} GUARD', f'{M.shirt("O5")} CENTER']
    assert tags[0]['clip'][1] < tags[1]['clip'][0] and tags[1]['clip'][1] <= s['duration']
    bug = next(x for x in E['layers'] if x['type'] == 'score')['args']
    assert {bug['beat'], *(x['beat'] for x in tags)} == {'broadcast'}      # one idea for the judge of the overlays
    assert bug['shot'] == s['shotClock']                                    # the clock in the hall and the one on the screen are the same
    assert [x['type'] for x in E['layers']] == ['lower', 'score']           # never more than two graphics (lint.ts)


@baked
def test_every_picture_of_the_sheets_exists_as_a_cell(monkeypatch):
    D, asked = F.cells(), []

    class Stop(Exception):
        pass

    class Ask(F.Pics):
        def get(self, old=(), new=(), scale=1.0):
            asked.extend([*old, *(x.partition('@')[0] for x in new)])
            raise Stop

    for n in ('01', '02', '03', '04', '05', '07', '08', '11'):
        with pytest.raises(Stop):
            F.SHEETS[n](Ask('', D))
    assert set(asked) <= set(D), set(asked) - set(D)
    assert json.dumps(D)      # plain data: the name of a picture is made from it
