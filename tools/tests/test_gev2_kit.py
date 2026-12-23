"""GEV2 kit: every name of the kit can be expanded, the recipe has the times it promises, kits are far enough apart. No render.
The cameras need baked bodies: those tests are skipped without them ($GEV2_ANIM or /tmp/gev2/anim)."""
import json
import os
import re
import sys
from pathlib import Path

import pytest

R = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/gev2'))
import kit as K  # noqa: E402

STYLES = (R / 'template/src/gev2/styles.ts').read_text()
ANIM = Path(os.environ.get('GEV2_ANIM', '/tmp/gev2/anim'))


def test_every_file_of_the_kit_is_json_with_a_reason():
    for f in K.KIT.glob('*.json'):
        d = json.loads(f.read_text())
        if f.stem in ('looks', 'luces', 'camaras', 'equipaciones', 'exportar'):
            assert d and all(len(e['para']) > 8 for e in d.values()), f.name


def test_looks_and_lights_exist_in_the_engine():
    lights = (R / 'template/src/gev2/lights.ts').read_text()
    for e in K.load('looks').values():
        assert re.search(rf"\b{e['shot']['style']}\b", STYLES)
    for e in K.load('luces').values():
        assert re.search(rf"\b{e['shot']['overrides']['light']}\b", lights)


def test_the_two_teams_of_a_named_club_can_be_told_apart_in_grey():
    k = K.load('equipaciones')['albor']['shot']['overrides']['kits']
    assert K.colours(k['O']['jersey'], k['X']['jersey']) >= 25
    assert K.colours('#C8102E', '#0E5A4A') < 25          # red against green: only the hue differs


def test_short_names_become_a_spec_and_own_fields_win():
    s = K.shot({'look': 'tacticalPro', 'light': 'theatre', 'kits': 'albor', 'duration': 1, 'overrides': {'court': {'word': 'OTHER'}}})
    assert s['style'] == 'tacticalPro' and s['overrides']['light'] == 'theatre'
    assert s['overrides']['court']['word'] == 'OTHER' and s['overrides']['court']['key'].startswith('#')
    assert 'look' not in s and 'kits' not in s


def test_an_unknown_name_says_what_there_is():
    with pytest.raises(SystemExit) as e:
        K.shot({'look': 'nothing', 'duration': 1})
    assert 'signatureV2' in str(e.value)


@pytest.mark.skipif(not (ANIM / 'gev2-under.anim.json').exists(), reason='no baked bodies of gev2-under')
def test_the_recipe_becomes_a_complete_edit():
    E = K.expand(json.loads((K.KIT / 'receta.json').read_text()))
    assert len(E['shots']) == 4 and all(s['camera'] for s in E['shots'])
    assert all(isinstance(s['play'], dict) and s['anim'].endswith('gev2-under.anim.json') for s in E['shots'])
    assert not any(k in s for s in E['shots'] for k in ('look', 'view', 'light', 'kits'))


def test_a_finished_picture_replaces_the_3d_of_the_first_shot(tmp_path):
    f = tmp_path / 'cover.jpg'
    f.write_bytes(b'not a real picture')
    E = K.photo({'shots': [{'duration': 1}, {'duration': 1}], 'layers': [{'type': 'hook'}]}, f)
    assert E['shots'][0]['still'].startswith('data:image/jpeg;base64,') and 'still' not in E['shots'][1] and E['layers']
    with pytest.raises(SystemExit):
        K.photo({'shots': [{}]}, tmp_path / 'nothing.jpg')
