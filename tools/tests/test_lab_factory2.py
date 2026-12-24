"""Tests for the Wave C factory2 gates (tools/lab/factory): synced subtitles, MG intro/outro join, centre-logo orientation,
cover safe-area sheet. No Remotion: the renderer is replaced by ffmpeg test clips where a video is needed."""
import copy
import json
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
FACTORY = os.path.join(REPO, 'tools', 'lab', 'factory')
sys.path.insert(0, FACTORY)

import run_production as rp  # noqa: E402
import subtitles as st  # noqa: E402
from spec import SpecError, load_spec  # noqa: E402

WORDS = os.path.join(HERE, 'fixtures', 'lab_factory_words.json')
BASE = {
    'id': 'test-spec2', 'concept': 'Low man helps', 'content_type': 'defensive_iq', 'format': '9:16', 'duration_s': 12,
    'script': {'lines': [['hook', 'One defender. Two shooters.'], ['explanation', 'The low man helps, the split reads the pass.']]},
    'plays': [{'id': 'lab-lm-right'}],
    'render': {'t0': 0.6, 't1': 5.6},
}


def spec(**over):
    s = copy.deepcopy(BASE)
    s.update(over)
    return s


def ff(args):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args], check=True)


def wav(path, secs):
    ff(['-f', 'lavfi', '-i', f'sine=frequency=220:duration={secs}', str(path)])
    return str(path)


def clip(path, frames, color='navy', crf='18', size='108x192'):
    ff(['-f', 'lavfi', '-i', f'color=c={color}:s={size}:r=30', '-frames:v', str(frames), '-c:v', 'libx264', '-crf', crf,
        '-pix_fmt', 'yuv420p', str(path)])
    return str(path)


# ------------------------------------------------------------------------------------------------ subtitles.py
def test_load_words_keeps_spoken_words_only():
    W = st.load_words(WORDS)
    texts = [w['text'] for w in W]
    assert '[calm]' not in texts and '(breath)' not in texts and ' ' not in texts
    assert texts[:2] == ['One', 'defender.'] and len(W) == 29
    assert st.load_words(WORDS, offset=1.0)[0]['start'] == pytest.approx(1.2)
    assert st.load_words([{'text': 'Hi', 'start': 0, 'end': 0.2}])[0]['text'] == 'Hi'   # plain list (episodes/*.words.json)


def test_phrase_groups_follow_the_white_standard():
    cues = st.cues_from_words(st.load_words(WORDS))
    texts = [' '.join(c[2]) for c in cues]
    assert texts[0] == 'One defender.' and texts[1] == 'Two shooters.'          # sentence ends close a group
    assert texts[2] == 'The drive beats the first defender'                     # clause comma closes a long group (comma dropped)
    assert texts[-1] == 'Would you stay between?'                              # pause > 0.4 s before "Would"
    assert not any(c[2][-1].split()[-1].lower() in st.WEAK for c in cues)     # no cue ends on "and" / "the"
    assert st.check_cues(cues) == []
    for a, b, lines in cues:
        assert 1 <= len(lines) <= 2 and all(len(l) <= st.LINE_CHARS for l in lines) and b > a
    for (a0, b0, _), (a1, _, _) in zip(cues, cues[1:]):
        assert b0 <= a1 - st.MIN_GAP_S + 1e-9                                    # never overlapping
    assert cues[0][0] == pytest.approx(0.20) and cues[0][1] == pytest.approx(1.30 - st.MIN_GAP_S)   # tail clipped before the next cue


def test_long_run_without_punctuation_is_split_into_two_line_cues():
    W = [{'text': w, 'start': i * 0.3, 'end': i * 0.3 + 0.25} for i, w in enumerate(('the split defender stays between both shooters and waits '
                                                                                     'for the ball to leave the hand before he moves').split())]
    cues = st.cues_from_words(W)
    assert len(cues) >= 2 and st.check_cues(cues) == []
    assert any(len(c[2]) == 2 for c in cues)


def test_sentence_case_lowers_caps_emphasis_keeps_acronyms():
    assert st.sentence_case(["You're", 'NEVER', 'going', 'PRO.', 'NO', 'HANDOFF!', 'the', 'NBA', 'way']) == \
        ["You're", 'never', 'going', 'pro.', 'No', 'handoff!', 'The', 'NBA', 'way']
    assert st.sentence_case(['what', 'it', 'takes...', 'to', 'GO', 'PRO?']) == ['What', 'it', 'takes...', 'to', 'go', 'pro?']


def test_srt_format_and_checks():
    assert st.srt_time(3723.456) == '01:02:03,456'
    srt = st.to_srt([(0.2, 1.3, ['One defender.']), (1.5, 2.0, ['Two', 'shooters.'])])
    assert srt.startswith('1\n00:00:00,200 --> 00:00:01,300\nOne defender.\n\n2\n') and 'Two\nshooters.' in srt
    bad = [(0.0, 1.0, ['<font color="gold">key</font>']), (0.5, 0.4, ['a', 'b', 'c'])]
    probs = st.check_cues(bad)
    assert any('markup' in p for p in probs) and any('overlaps' in p for p in probs) and any('3 lines' in p for p in probs)


def test_placeholder_is_labelled():
    cues = st.placeholder_cues([['hook', 'One defender.'], ['x', 'Two shooters now.']], 10)
    assert all(c[2][0].startswith('[PLACEHOLDER] ') for c in cues)


# ------------------------------------------------------------------------------------------------ subtitles gate
def test_subtitles_gate_synced_with_existing_take(tmp_path):
    take = wav(tmp_path / 'take.wav', 10)
    s = load_spec(spec(narrator={'audio': 'existing', 'take': take, 'words': WORDS}))
    r = rp.g_subtitles({'spec': s, 'out': str(tmp_path)})
    assert r['status'] == 'PASS', r
    srt = open(os.path.join(REPO, r['artifacts']['srt']) if not os.path.isabs(r['artifacts']['srt']) else r['artifacts']['srt']).read()
    assert 'PLACEHOLDER' not in srt and srt.startswith('1\n00:00:00,200 --> ')
    assert any('SYNCED SRT' in d for d in r['details'])


def test_subtitles_gate_catches_words_of_another_take(tmp_path):
    take = wav(tmp_path / 'short.wav', 3)
    s = load_spec(spec(narrator={'audio': 'existing', 'take': take, 'words': WORDS}))
    r = rp.g_subtitles({'spec': s, 'out': str(tmp_path)})
    assert r['status'] == 'FAIL' and r['errors'][0]['check'] == 'WORDS_TAKE_MISMATCH'


def test_subtitles_gate_audio_off_keeps_a_labelled_placeholder(tmp_path):
    s = load_spec(spec())
    r = rp.g_subtitles({'spec': s, 'out': str(tmp_path)})
    assert r['status'] == 'PASS' and 'srt_placeholder' in r['artifacts'] and 'srt' not in r['artifacts']
    p = r['artifacts']['srt_placeholder']
    assert p.endswith('.PLACEHOLDER.srt') and '[PLACEHOLDER]' in open(p).read()


def test_words_need_an_existing_take(tmp_path):
    with pytest.raises(SpecError) as ex:
        load_spec(spec(narrator={'audio': 'off', 'words': WORDS}))
    assert any('needs audio existing' in p for p in ex.value.problems)


# ------------------------------------------------------------------------------------------------ logo orientation
@pytest.mark.parametrize('yaws,flip', [([0, 0], True), ([-8], True), ([180], False), ([170, -170], False), ([120], False), ([60, 80], True)])
def test_logo_flip_follows_camera_yaw(yaws, flip):
    cams = [{'at': i, 'rig': {'type': 'orbit', 'target': [0, 0, 0], 'dist': 20, 'pitch': 60, 'yaw': y, 'fov': 40}} for i, y in enumerate(yaws)]
    assert rp.logo_flip_for(cams)[0] is flip
    assert rp.logo_flip_for([{'at': 0, 'rig': {'type': 'pov'}}])[0] is False


def test_props_logo_upright_is_opt_in(tmp_path):
    src = json.load(open(load_spec(spec())['_play_paths']['lab-lm-right']))
    orig = (src.get('courtLook') or {}).get('logoFlip')
    for opt, yaw, want in ((False, 0, orig), (False, 180, orig), (True, 0, True), (True, 180, False)):
        keys = [{'at': 0, 'rig': {'type': 'orbit', 'target': [0, 2, 0.6], 'dist': 24, 'pitch': 70, 'yaw': yaw, 'fov': 44}}]
        s = load_spec(spec(render={'t0': 0.6, 't1': 5.6, 'logo_upright': opt}))
        r = rp.g_props({'spec': s, 'out': str(tmp_path), 'cam_keys': keys})
        assert r['status'] == 'PASS'
        P = json.load(open(tmp_path / 'props.json'))
        assert (P['play'].get('courtLook') or {}).get('logoFlip') == want, (opt, yaw)
        assert any('logo_upright' in d for d in r['details']) == opt
    assert json.load(open(s['_play_paths']['lab-lm-right'])) == src          # the play file itself is never touched


# ------------------------------------------------------------------------------------------------ MG join
def test_concat_is_lossless_when_encodes_match(tmp_path):
    a, b = clip(tmp_path / 'a.mp4', 15), clip(tmp_path / 'b.mp4', 20, 'gold')
    mode, r = rp.concat_clips([a, b], str(tmp_path / 'ab.mp4'))
    assert r.returncode == 0 and mode.startswith('stream copy')
    assert int(rp.probe_stream(str(tmp_path / 'ab.mp4'))['nb_frames']) == 35


def test_concat_reencodes_when_encodes_differ(tmp_path):
    a, b = clip(tmp_path / 'a.mp4', 10), clip(tmp_path / 'b.mp4', 10, size='216x384')
    mode, r = rp.concat_clips([a, b], str(tmp_path / 'ab.mp4'))
    assert r.returncode != 0 or mode.startswith('re-encode')
    assert mode.startswith('re-encode') and 'width' in mode


def test_mg_gate_joins_intro_and_outro(tmp_path, monkeypatch):
    cand = clip(tmp_path / 'cand.mp4', 30, 'white')
    calls = []

    def fake_remotion(kind, entry, comp, out, props_path, extra=(), timeout=0):
        calls.append((kind, comp, json.load(open(props_path))))
        clip(out, 12)
        return subprocess.CompletedProcess([], 0, '', ''), 0.0, 0.1
    monkeypatch.setattr(rp, 'remotion_locked', fake_remotion)
    s = load_spec(spec(mg={'intro': {'component': 'IQChallengeIntro', 'props': {'question': 'Who does he guard?'}},
                           'outro': {'component': 'ConceptReveal', 'props': {'concept': 'THE SPLIT'}, 'plate': 'navy'}}))
    ctx = {'spec': s, 'out': str(tmp_path), 'mp4': cand}
    r = rp.g_mg(ctx)
    assert r['status'] == 'PASS', r
    assert [c[1] for c in calls] == ['FactoryMG', 'FactoryMG']
    assert calls[0][2]['plate'].startswith('data:image/jpeg;base64,') and 'plate' not in calls[1][2]
    # no props.json -> no clean scene possible: the raw frame is blurred so the clip's HUD title does not read twice
    assert calls[0][2]['blur'] == rp.MG_PLATE_BLUR and 'blur' in r['info']['intro']['plate']
    assert r['info']['frames'] == 54 and r['info']['join'].startswith('stream copy')
    assert os.path.exists(ctx['mp4_mg'])


def test_mg_frame_plate_is_a_clean_hud_off_scene_for_vi3d(tmp_path, monkeypatch):
    cand = clip(tmp_path / 'cand.mp4', 30, 'white')
    json.dump({'play': {'id': 'p'}, 't0': 0.6, 't1': 5.6, 'rate': 1.0, 'title': 'HUD TITLE'}, open(tmp_path / 'props.json', 'w'))
    calls = []

    def fake_remotion(kind, entry, comp, out, props_path, extra=(), timeout=0):
        calls.append((kind, comp, json.load(open(props_path))))
        if kind == 'still':
            ff(['-f', 'lavfi', '-i', 'color=c=green:s=108x192', '-frames:v', '1', out])
        else:
            clip(out, 12)
        return subprocess.CompletedProcess([], 0, '', ''), 0.0, 0.1
    monkeypatch.setattr(rp, 'remotion_locked', fake_remotion)
    s = load_spec(spec(mg={'intro': {'component': 'ConceptReveal', 'props': {'concept': 'A'}},
                           'outro': {'component': 'ConceptReveal', 'props': {'concept': 'B'}}}))
    assert s['render']['renderer'] == 'vi3d'
    r = rp.g_mg({'spec': s, 'out': str(tmp_path), 'mp4': cand})
    assert r['status'] == 'PASS', r
    assert [(c[0], c[1]) for c in calls] == [('still', 'FactoryPlate'), ('render', 'FactoryMG')] * 2
    assert calls[0][2]['scene']['t0'] == 0.6 and calls[2][2]['scene']['t0'] == 5.6   # first / last play time
    assert calls[1][2]['plate'].startswith('data:image/jpeg;base64,') and 'blur' not in calls[1][2]
    assert 'hud off' in r['info']['intro']['plate']


def test_mg_gate_is_opt_in_and_spec_refuses_unknown_component(tmp_path):
    assert rp.g_mg({'spec': load_spec(spec()), 'out': str(tmp_path), 'mp4': 'x.mp4'})['status'] == 'SKIP'
    with pytest.raises(SpecError):
        load_spec(spec(mg={'intro': {'component': 'NoSuchIntro'}}))


# ------------------------------------------------------------------------------------------------ cover QC sheet
def test_cover_guides_sheet(tmp_path):
    from PIL import Image
    png = tmp_path / 'c.png'
    Image.new('RGB', (1080, 1920), (11, 28, 61)).save(png)
    out = tmp_path / 'g.jpg'
    rp.cover_guides(str(png), str(out))
    im = Image.open(out)
    assert im.size == ((1080 * 3 + 40) // 3, 1920 // 3)
