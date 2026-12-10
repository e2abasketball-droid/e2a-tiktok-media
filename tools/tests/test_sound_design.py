"""Sound Design System v1: library envelopes, banned sounds, voice never touched, density rules."""
import json, os, subprocess, sys, wave
import numpy as np

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'audio'))
from e2a_sfx_analyze import analyse_file  # noqa: E402
from e2a_sound_events import render, sha256  # noqa: E402

LIB = os.path.join(ROOT, 'template', 'public', 'sfx', 'e2a', 'library.json')


def test_library_files_clean_and_licensed():
    lib = json.load(open(LIB))
    assert len(lib['sounds']) >= 30
    cats = {s['category'] for s in lib['sounds']}
    assert len(cats) == 10
    for s in lib['sounds']:
        assert not any(b in s['id'] for b in ('bounce', 'dribble', 'squeak', 'crowd', 'explos', 'glitch'))
        m = analyse_file(os.path.join(os.path.dirname(LIB), s['file']))
        assert m['starts_at_zero'] and m['ends_at_zero'], s['id']
        assert m['dc_offset'] < 0.002 and m['peak_db'] <= -0.9, s['id']
        for k in ('use', 'avoid', 'licence', 'intensity', 'default_rel_db_vs_voice', 'variants'):
            assert k in s


def _voice(path, dur=6.0, sr=48000):
    t = np.arange(int(dur * sr)) / sr
    x = (0.1 * np.sin(2 * np.pi * 220 * t) * (np.sin(2 * np.pi * 2 * t) > 0)).astype(np.float32)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def test_events_never_touch_voice_and_merge_whooshes(tmp_path):
    v = str(tmp_path / 'voice.wav'); _voice(v)
    words = [{'text': 'STOP', 'start': 0.2, 'end': 0.5}, {'text': 'attack', 'start': 1.0, 'end': 1.4}, {'text': 'behind', 'start': 1.5, 'end': 2.0}]
    json.dump(words, open(tmp_path / 'w.json', 'w'))
    before = sha256(v)
    cfg = {'version': 't', 'voice': v, 'words': str(tmp_path / 'w.json'), 'library': LIB, 'events': [
        {'id': 'h', 'type': 'HOOK_IMPACT', 'at_word': 'STOP'},
        {'id': 'w1', 'type': 'GRAPHIC_MOVE', 't': 3.0, 'anchor': 'peak', 'visual': 'arrow', 'priority': 2},
        {'id': 'w2', 'type': 'GRAPHIC_MOVE', 't': 3.4, 'anchor': 'peak', 'visual': 'arrow 2', 'priority': 3},
        {'id': 'r', 'type': 'PASS_REVEAL', 't': 5.0},
        {'id': 'off', 'type': 'DECISION_FREEZE', 't': 4.0, 'enabled': False}]}
    json.dump(cfg, open(tmp_path / 'e.json', 'w'))
    rep = render(str(tmp_path / 'e.json'), str(tmp_path / 'out'))
    assert sha256(v) == before == rep['voice_sha256']
    ids = {p['id'] for p in rep['placed']}
    assert ids == {'h', 'w1', 'r'}
    st = {p['id']: p['status'] for p in rep['not_placed']}
    assert st == {'w2': 'merged', 'off': 'disabled'}
    r = [p for p in rep['placed'] if p['id'] == 'r'][0]
    assert abs(r['start_s'] + 2.0 - 5.0) < 1e-3   # riser_2s ends on its anchor
