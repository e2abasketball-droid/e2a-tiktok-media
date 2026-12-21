"""Tests for the V005 libfix tools (audio_audit_all, audio_candidate, sys7_short_text, take_edge_verify) on synthetic data.

  python3 -m pytest template/learn/tools/tests/test_v005_libfix.py -q
"""
import json
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import audio_audit_all as AA  # noqa: E402
import audio_candidate as AC  # noqa: E402
import sys7_short_text as ST  # noqa: E402
import take_edge_verify as TV  # noqa: E402

SR = 48000


def wav(path, y, ch=1):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'pcm_s24le', path],
                   input=np.ascontiguousarray(y, dtype=np.float32).tobytes(), check=True)


def programme(dur=30.0, seed=0, bed_amp=0.03):
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    bed = bed_amp * np.sin(2 * np.pi * 110 * t) + bed_amp / 3 * rng.standard_normal(len(t))
    bed *= np.clip((dur - t) / 1.5, 0, 1)                 # the bed fades out over the last 1.5 s (no abrupt end)
    voice = np.zeros(len(t))
    for a in np.arange(2.0, dur - 3, 1.5):
        i0, i1 = int(a * SR), int((a + 1.0) * SR)
        voice[i0:i1] = 0.2 * rng.standard_normal(i1 - i0)
    return (bed + voice).astype(np.float32), t


# ---------------------------------------------------------------- audio_audit_all
def test_resolve_picks_highest_version_and_parts():
    with tempfile.TemporaryDirectory() as d:
        ep = os.path.join(d, 'E2AL-007_X')
        for v in ('V2', 'V3_SYS7', 'V10', 'V4'):
            os.makedirs(os.path.join(ep, v))
        for p in ('M_V10.mp4.part01', 'M_V10.mp4.part00', 'M_V10.mp4.sha256', 'preview_clip.mp4'):
            open(os.path.join(ep, 'V10', p), 'w').close()
        open(os.path.join(ep, 'V10', 'ENTREGA_V10.md'), 'w').close()
        m = AA.resolve(d)
        assert m[0]['current'] == 'V10'
        assert [os.path.basename(f) for f in m[0]['master_files']] == ['M_V10.mp4.part00', 'M_V10.mp4.part01']
        assert m[0]['master_src'].startswith('concat:')
        assert m[0]['docs'][0].endswith('ENTREGA_V10.md')


def test_audit_clean_programme_passes_and_finds_defects():
    y, t = programme()
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'a.wav')
        wav(p, y * 0.9)
        r = AA.audit(p, eid='T')
        assert not r['dropouts'] and not r['silences_6s'] and not r['ending']['abrupt']
        assert r['clipping']['clip_runs'] == 0
        # defects: a 120 ms hole inside the narration, an 8 s silence, a clipped burst, an abrupt end
        z = y.copy()
        z[int(10.2 * SR):int(10.32 * SR)] = 0
        z[int(14 * SR):int(22 * SR)] = 0
        z[int(5 * SR):int(5 * SR) + 50] = 1.0
        z[-int(0.2 * SR):] = 0.3
        q = os.path.join(d, 'b.wav')
        wav(q, z)
        r = AA.audit(q, eid='T', extra={'version': 'V9'})
        codes = {i['code'] for i in r['issues']}
        assert {'CLIP', 'SILENCE', 'ABRUPT-END'} <= codes, codes
        assert r['verdict'] == 'P0'
        assert any(abs(dd['t'] - 10.2) < 0.03 for dd in r['dropouts'])


def test_words_that_do_not_fit_are_ignored():
    y, _ = programme(20)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'a.wav')
        wav(p, y)
        w = os.path.join(d, 'w.json')
        json.dump({'episode': {'words': [{'text': 'a', 'start': 1, 'end': 2}, {'text': 'b', 'start': 300, 'end': 301}]}}, open(w, 'w'))
        r = AA.audit(p, w, eid='T')
        assert r['words_source'] is None and 'do not fit' in r['words_note']


def test_table_writes_md_and_csv():
    with tempfile.TemporaryDirectory() as d:
        r1 = {'id': 'E2AL-001', 'version': 'V2', 'source_kind': 'x', 'error': 'no master'}
        json.dump(r1, open(os.path.join(d, 'E2AL-001.json'), 'w'))
        y, _ = programme(20)
        p = os.path.join(d, 'a.wav')
        wav(p, y)
        r2 = AA.audit(p, eid='E2AL-002', extra={'version': 'V3', 'source_kind': 'test'})
        json.dump(r2, open(os.path.join(d, 'E2AL-002.json'), 'w'))
        rows = AA.table([os.path.join(d, 'E2AL-001.json'), os.path.join(d, 'E2AL-002.json')], os.path.join(d, 't.md'), os.path.join(d, 't.csv'))
        assert len(rows) == 2
        md = open(os.path.join(d, 't.md')).read()
        assert 'BLOCKED' in md and 'E2AL-002' in md


# ---------------------------------------------------------------- audio_candidate
def test_null_outside_windows():
    y, _ = programme(90)
    z = y.copy()
    z[int(30 * SR):int(30.2 * SR)] += 0.3
    snr, lag, n0, n1 = AC.null_outside(y, z, [(30.0, 30.2)])
    assert snr > 100 and lag == 0
    snr2, _, _, _ = AC.null_outside(y, z, [])
    assert snr2 < 40
    sh = np.concatenate([np.zeros(37, np.float32), y])[:len(y)]
    assert AC.null_outside(y, sh, [])[1] == 37


def test_parse_windows():
    assert AC.parse_windows('1.5-2.0, 3-4') == [(1.5, 2.0), (3.0, 4.0)]
    assert AC.parse_windows('') == []


def test_listening_clip_is_19s():
    y, _ = programme(30)
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, 'a.wav'), os.path.join(d, 'b.wav')
        wav(a, y)
        wav(b, y * 0.5)
        c = AC.listening_clip(a, b, 10.0, os.path.join(d, 'c.mp3'))
        dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', os.path.join(d, 'c.mp3')],
                                   capture_output=True, text=True).stdout)
        assert 18.5 < dur < 19.6 and c['span_s'] == [5.5, 14.5]


# ---------------------------------------------------------------- sys7_short_text
def props_fixture():
    return {'episode': {'fps': 30, 'words': []}, 'learn': [
        {'type': 'caption', 'from': 10.0, 'to': 11.0, 'text': 'THE DEFENSE DID NOTHING WRONG · AND STILL GAVE UP A LAYUP'},
        {'type': 'caption', 'from': 12.2, 'to': 14.0, 'text': 'NEXT'},
        {'type': 'caption', 'from': 20.0, 'to': 21.3, 'text': 'NOT DONE YET'},
        {'type': 'chapter', 'from': 21.0, 'to': 24.0, 'text': 'CARD'},
        {'type': 'caption', 'from': 30.0, 'to': 30.8, 'text': 'NO BLIND JUMPS'},
        {'type': 'caption', 'from': 30.85, 'to': 32.0, 'text': 'X'}]}


def test_short_text_check_and_apply():
    p = props_fixture()
    props = [{'id': 'E', 't': 10.0, 'old': 'THE DEFENSE DID NOTHING WRONG · AND STILL GAVE UP A LAYUP', 'new': 'NO MISTAKE · STILL A LAYUP'},
             {'id': 'E', 't': 10.0, 'new': 'THE DEFENSE DID NOTHING WRONG AT ALL'},
             {'id': 'E', 't': 30.0, 'old': 'NO BLIND JUMPS', 'action': 'retime'},
             {'id': 'E', 't': 99.0, 'new': 'X'}]
    r = [ST.check_one(p, x) for x in props]
    assert r[0]['status'] == 'OK' and r[0]['new_words'] == 5 and abs(r[0]['room'] - 2.2) < 1e-6 and r[0]['max_words'] == 5
    assert r[1]['status'] == 'DOES_NOT_FIT'
    assert r[2]['status'] == 'RETIME_REQUIRED'
    assert r[3]['status'] == 'NOT_FOUND'
    rows = ST.apply(p, [props[0], props[2]], 'E')
    c = ST.find(p, 10.0)
    assert c['text'] == 'NO MISTAKE · STILL A LAYUP' and abs(c['to'] - (10 + 5 / 3.3 + 0.6)) < 1e-3
    assert rows[0]['frames'][0] <= int(9.7 * 30) and rows[0]['frames'][1] >= int(c['to'] * 30)
    assert ST.find(p, 30.0)['text'] == 'NO BLIND JUMPS'


def test_extend_respects_card():
    p = props_fixture()
    r = ST.check_one(p, {'id': 'E', 't': 20.0, 'old': 'NOT DONE YET', 'action': 'extend'})
    assert abs(r['room'] - 1.0) < 1e-6 and r['status'] == 'DOES_NOT_FIT'


# ---------------------------------------------------------------- take_edge_verify
def test_take_edge_verify_runs_on_identical_take():
    y, _ = programme(12, seed=3, bed_amp=0.002)
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, 'a.wav')
        wav(p, y)
        out = TV.verify_edges(p, [p])
        assert out and all(o['match'] > 0.9 for o in out)
