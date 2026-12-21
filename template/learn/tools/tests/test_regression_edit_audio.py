#!/usr/bin/env python3
"""Regression tests of the E2A Continuous Learning System (V005): edit, captions, narration text, outro and audio.

Each test rebuilds ONE historic owner correction as a minimal synthetic fixture (props dict, SRT text, WAV/MP4 generated
with numpy/ffmpeg in a temp dir; never a master) and asserts the detector named in docs/e2a-learn/knowledge/errors.json
catches the defect and stays quiet on the corrected version.

  python3 -m pytest template/learn/tools/tests/test_regression_edit_audio.py -q
"""
import copy, os, shutil, subprocess, sys, tempfile, wave
import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
TOOLS = os.path.dirname(HERE)
sys.path.insert(0, TOOLS)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, 'tools', 'learn_knowledge'))
import learn_qa as Q  # noqa: E402
import detectors as D  # noqa: E402
import text_lint as T  # noqa: E402
import audio_detectors as A  # noqa: E402
from test_learn_qa import base_play, episode  # noqa: E402

SR = 48000
FFMPEG = shutil.which('ffmpeg') is not None


def words(seq, t0=0.5, step=0.3, dur=0.25):
    return [{'text': w, 'start': round(t0 + step * i, 3), 'end': round(t0 + step * i + dur, 3)} for i, w in enumerate(seq)]


def codes(fs, sev=('warn', 'error')):
    return [f['code'] for f in fs if f['severity'] in sev]


def write_wav(path, x, sr=SR):
    y = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((y * 32767).astype('<i2').tobytes())


def speech(dur, seed=0, level=0.05):
    """Speech stand-in: a harmonic voice with a moving pitch plus breath noise (never a real take)."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * SR)) / SR
    ph = 2 * np.pi * np.cumsum(120 + 30 * np.sin(2 * np.pi * 3 * t)) / SR
    return sum(np.sin(k * ph) / k for k in range(1, 15)) * level + rng.normal(0, level / 5, len(t))


# ------------------------------------------------------------------------------------------------ edit / props
def mistake_props(with_fix=True, spoken=True):
    L = [{'type': 'verdict', 'from': 1.0, 'to': 3.0, 'kind': 'mistake', 'label': 'MISTAKE #1'}]
    if with_fix:
        L.append({'type': 'verdict', 'from': 3.0, 'to': 5.5, 'kind': 'correct', 'label': 'THE RIGHT WAY'})
    w = words('The low man waits under the rim and the help is late .'.split(), 1.1) if spoken else []
    w += words('Read early and stop the ball before the restricted area .'.split(), 3.2)
    return {'episode': {'words': w, 'shots': [], 'plays': {}}, 'learn': L}


def test_err_edit_mistake_no_fix_053():
    """E2AL-053 V2 4:40: mistake #1 shown with no spoken fix; QUALITY_RULES 9/16: MISTAKE #N + THE RIGHT WAY."""
    assert 'K-MISTAKE-NO-FIX' in codes(D.mistake_pairs(mistake_props(with_fix=False)))
    assert 'K-MISTAKE-SILENT' in codes(D.mistake_pairs(mistake_props(spoken=False)))
    assert D.mistake_pairs(mistake_props()) == []


def outro_props(pause=0.38, start=10.2, card=10.0, twice=False):
    w = words('Recover under control .'.split(), 7.0)
    seq = [('E2A', start, start + 0.35), ('Learn.', start + 0.35 + pause, start + 0.75 + pause)]
    t = seq[-1][2] + 0.38
    for x in ('More', 'than', 'a', 'game.'):
        seq.append((x, t, t + 0.2)); t += 0.25
    w += [{'text': a, 'start': round(b, 3), 'end': round(c, 3)} for a, b, c in seq]
    if twice:
        w = w[:3] + [dict(x, start=x['start'] - 6, end=x['end'] - 6) for x in w[3:]] + w[3:]
    return {'episode': {'words': w, 'shots': [], 'plays': {}}, 'learn': [{'type': 'outro', 'from': card, 'to': card + 4.5}]}


def test_err_av_outro_nonstandard_010():
    """E2AL-010/018 V*: 'E2A ... Learn' from the episode's own take with a long pause, voice before the end card.
    Fix: E2AL-001's line, starting with the card, said once."""
    assert 'K-OUTRO' in codes(D.outro(outro_props(pause=1.4)))
    assert 'K-OUTRO' in codes(D.outro(outro_props(start=8.3, card=10.0)))
    assert 'K-OUTRO' in codes(D.outro(outro_props(twice=True)))
    assert codes(D.outro(outro_props())) == []


def ring_props(ring='X5'):
    play = base_play(8.0)
    shot = {'id': '10-stop', 'at': 0.0, 'play': 'p', 'remap': [[0, 0], [8.0, 8.0]],
            'ov3': [{'type': 'ring', 'player': ring, 'from': 1.0, 'to': 3.0}]}
    pr = episode(play, shots=[shot], words=words('D three stops the ball , everyone sprints back .'.split(), 1.2))
    return pr


def test_err_narr_say_ring_010():
    """E2AL-010 V5 5:55: narration and ring disagree on which defender stops the ball (D5 ring vs D3 action)."""
    assert 'K-SAY-RING' in codes(D.say_ring(ring_props('X5')))
    assert D.say_ring(ring_props('X3')) == []


def test_err_edit_fix_not_propagated_010():
    """E2AL-010 V6: the double dribble of play `contain` also appeared in ch7 and ch10; a fix must list every shot."""
    play = base_play(6.0)
    shots = [{'id': f's{i}', 'at': a, 'play': 'p', 'remap': [[0, 0], [6.0, 6.0]]} for i, a in enumerate((0.0, 211.0, 304.0))]
    pr = episode(play, shots=shots, T=310.0)
    assert [s['shot'] for s in D.fix_scope(pr, 'p')] == ['s0', 's1', 's2']
    assert 'K-REUSED-PLAY' in codes(D.reused_plays(pr), ('info',))


def test_err_anim_legs_flag_008():
    """E2AL-008/011/014/051-059 V*: v33 lunge/fall legs; root fix = v33legs on EVERY play of the episode."""
    pr = episode(dict(base_play(), v33=True))
    assert 'K-LEGS-FLAG' in codes(D.legs_flag(pr))
    pr['episode']['plays']['p']['v33legs'] = True
    assert D.legs_flag(pr) == []


def test_err_av_bounce_sfx_rule():
    """Owner rule 18 Nov (CLAUDE.md rule 2): no ball-bounce / sneaker SFX, engine autoSfx off."""
    pr = episode(base_play())
    pr['episode']['autoSfx'] = True
    pr['episode']['shots'][0]['sfx'] = [{'src': 'sfx/ball_bounce_02.mp3', 'at': 1.0}]
    assert codes(D.bounce_sfx(pr)).count('K-BOUNCE-SFX') == 2
    clean = episode(base_play())
    clean['episode']['autoSfx'] = False
    assert D.bounce_sfx(clean) == []


def test_err_caption_short_sys7():
    """SYS-7 (E2AL-017 V2; 55 S-CAP-SHORT in V2.1): a caption needs words/3.3 + 0.6 s."""
    cap = lambda a, b, txt: {'type': 'caption', 'from': a, 'to': b, 'text': txt}
    L = [cap(1.0, 1.8, 'THE PARTNER CLOSES THE CENTRAL DRIVING LANE'), {'type': 'end', 'from': 6, 'to': 6}]
    assert 'S-CAP-SHORT' in codes(Q.scan(episode(base_play(), learn=L), 'FX')[1])
    L[0]['to'] = 1.0 + 7 / 3.3 + 0.6 + 0.05
    assert 'S-CAP-SHORT' not in codes(Q.scan(episode(base_play(), learn=L), 'FX')[1])


# ------------------------------------------------------------------------------------------------ text
def test_err_text_xref_sys11_020():
    """E2AL-020 V1 'In lesson sixteen,' / 048 'E2AL-022' in titles: other videos are cited by title (SYS-11)."""
    assert 'K-XREF' in codes(T.lint_text('In lesson sixteen, we saw the closeout.'))
    assert 'K-XREF' in codes(T.lint_text('Same play as E2AL-022.'))
    assert 'K-XREF' not in codes(T.lint_text('In Closeouts and Defensive Footwork, we saw the closeout.'))


def test_err_text_us_spelling_sys10():
    """SYS-10: US spelling in captions/SRT (defense, offense, recognize, center)."""
    assert 'K-SPELLING' in codes(T.lint_text('GOOD DEFENCE STARTS IN THE CENTRE', where='caption'))
    assert 'K-SPELLING' not in codes(T.lint_text('GOOD DEFENSE STARTS IN THE CENTER', where='caption'))


def test_err_narr_overstated_001():
    """E2AL-001 V2 (CORRECTION_TRACKER 001-01/04): 'Two defenders cannot cover three' / one rotation shown as the only one."""
    assert 'K-ABSOLUTE' in codes(T.lint_text('Two defenders cannot cover three.'), ('info',))
    assert 'K-ABSOLUTE' not in codes(T.lint_text('The two defenders struggle to cover all three.'), ('info',))


def test_err_text_srt_limits_sys6():
    """SYS-6: SRT cues <= 2 lines x 42 characters and 1.0-7.0 s."""
    bad = ('1\n00:00:01,000 --> 00:00:01,500\nThis line is far too long for a mobile subtitle cue, really\n\n'
           '2\n00:00:02,000 --> 00:00:10,500\nOne\nTwo\nThree\n')
    good = '1\n00:00:01,000 --> 00:00:03,000\nThe low man stops the ball\nbefore the restricted area.\n'
    c = codes(T.lint_srt(bad))
    assert c.count('K-SRT') >= 4
    assert T.lint_srt(good) == []


# ------------------------------------------------------------------------------------------------ audio
def test_err_av_beep_in_take_056():
    """E2AL-056 V3 3:08: a ~667 Hz, 70 ms harmonic burst inside the Nathaniel take between 'moves,' and 'not'."""
    x = speech(3.0)
    assert A.tone_bursts(x) == []
    i, n = int(1.5 * SR), int(0.07 * SR)
    x[i:i + n] += 0.3 * np.sin(2 * np.pi * 667 * np.arange(n) / SR)
    f = A.tone_bursts(x)
    assert f and abs(f[0]['t0'] - 1.5) < 0.05


def test_err_av_music_too_loud():
    """Memory 12-lessons: music only 4-9 dB under the voice masked the narration (mix v7 ~21 dB, briefs 12-16 dB)."""
    v = speech(4.0)
    rng = np.random.default_rng(3)
    music_loud = rng.normal(0, 1, len(v)) * A.np.sqrt(np.mean(v ** 2)) * 10 ** (-6 / 20)
    music_ok = music_loud * 10 ** (-12 / 20)
    f, med = A.music_under_voice(v, music_loud)
    assert codes(f) == ['K-MUSIC-LOUD'] and 4 < med < 8
    f, med = A.music_under_voice(v, music_ok)
    assert f == [] and med > 16


@pytest.mark.skipif(not FFMPEG, reason='ffmpeg not installed')
def test_err_av_loudness_out_of_norm():
    """Owner 29 Nov (CLAUDE.md rule 10): -14 LUFS +-1, TP <= -1 dBTP. A master at the legacy -16 LUFS target
    (superseded on 29 Nov; branch docs still said -16) is flagged (F-LOUDNESS), as is any level off the +-1 LU window."""
    d = tempfile.mkdtemp()
    try:
        mp4 = os.path.join(d, 'hot.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=0x0B1C3D:s=320x180:r=30:d=4', '-f', 'lavfi',
                        '-i', 'anoisesrc=d=4:c=pink:a=0.9', '-shortest', '-c:v', 'libx264', '-c:a', 'aac', mp4], check=True)
        fs, info = Q.check_file(mp4)
        assert 'F-LOUDNESS' in codes(fs) and abs(info['lufs'] + 14) > 1
        fk, _ = A.loudness(mp4)
        assert 'K-LOUDNESS' in codes(fk)
    finally:
        shutil.rmtree(d)


@pytest.mark.skipif(not FFMPEG, reason='ffmpeg not installed')
def test_err_edit_av_length_shortest():
    """final_v3.sh ('no -shortest': the stream copy cut the last video frames): video and audio must have one length."""
    d = tempfile.mkdtemp()
    try:
        mp4 = os.path.join(d, 'cut.mp4')
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=0x0B1C3D:s=320x180:r=30:d=2', '-f', 'lavfi',
                        '-i', 'sine=f=220:d=3', '-c:v', 'libx264', '-c:a', 'aac', mp4], check=True)
        assert 'F-AV-LEN' in codes(Q.check_file(mp4)[0])
    finally:
        shutil.rmtree(d)


@pytest.mark.skipif(not FFMPEG, reason='ffmpeg not installed')
def test_err_av_splice_remnant_wav():
    """Audit 16 Dec (INFORME_PALABRAS_CORTADAS): v3_splice cut the original take 0.2-0.3 s late, leaving the onset of the
    next word ('Th..', 'O..') isolated before a digital-silence gap. splice_edge_audit.py exits 1 on such a remnant."""
    d = tempfile.mkdtemp()
    try:
        x = np.concatenate([speech(1.0), np.zeros(int(0.08 * SR)), speech(0.08, seed=4), np.zeros(int(0.5 * SR)), speech(1.0, seed=5)])
        bad, good = os.path.join(d, 'bad.wav'), os.path.join(d, 'good.wav')
        write_wav(bad, x)
        y = x.copy()
        i0 = int(1.0 * SR)
        y[i0:i0 + int(0.58 * SR)] = 0.0
        write_wav(good, y)
        tool = os.path.join(TOOLS, 'splice_edge_audit.py')
        rb = subprocess.run([sys.executable, tool, bad], capture_output=True, text=True)
        rg = subprocess.run([sys.executable, tool, good], capture_output=True, text=True)
        assert rb.returncode == 1, rb.stdout + rb.stderr
        assert rg.returncode == 0, rg.stdout + rg.stderr
    finally:
        shutil.rmtree(d)
