#!/usr/bin/env python3
"""THE LAST MAN · ONE DEFENDER. TWO SHOOTERS. V001: audio spec for tools/cinematic/music_director.py +
tools/audio/e2a_voice_first_mixer.py, and the sound events file for tools/audio/e2a_sound_events.py (E2A Sound Design Library
only, never a ball-bounce sound).
Voice = ONE Nathaniel take B (flow 7I9hcydgJDpaHV3wIoqL, gen dCDOfniddykdhHRAWPox, 30.72 s). NEVER regenerate. Chunks from
lm_edit.CH, cut only at the midpoints of real silences.
Music = E2A cinematic library cine-10 (ElevenLabs Music eleven_music_v2_5 instrumental, E2A account, flow sAIdo6G6uFvhdvAaxyVU,
library music/cinematic/library.json, active), 45 s, 126 BPM, drop 7.5 s, climax 30.25 s: from 0.3 s the drop lands on the
drive and the climax on "At the same time" (both recoveries); no new generation, no music from the reference.
Arc (owner §11): hook hit under the voice, drive keeps moving, dilemma -2 dB, error accent, solution calmer, closeout and
recovery build, short satisfying tail.
  python3 tactical/episodes/lastman/_make-lm-audio-spec.py SPEC.json EVENTS.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import lm_edit as ED  # noqa: E402
MUSIC_OFF = 0.3
VOICE, LIFT, RAMP = -12.5, -10.5, 0.25
W = ED.wt


def phrases():
    ws = ED.edit_words()
    out, cur = [], [ws[0]]
    for w in ws[1:]:
        if w['start'] - cur[-1]['end'] > 0.35:
            out.append((cur[0]['start'], cur[-1]['end']))
            cur = [w]
        else:
            cur.append(w)
    out.append((cur[0]['start'], cur[-1]['end']))
    return out


def spec():
    ph = phrases()
    lifts = [(a1 + 0.06, b0 - 0.08) for (a0, a1), (b0, b1) in zip(ph, ph[1:]) if b0 - a1 >= 0.6] + [(ph[-1][1] + 0.06, ED.DUR + 1)]
    # the dilemma and the reset are calmer (owner §11: "baja ligeramente intensidad, deja escuchar las dos preguntas")
    dips = [(W('Now') - 0.15, W('shooters', 2, end=True) + 0.05), (W('Instead') - 0.15, W('difficult', end=True) + 0.05)]

    def g(t):
        def w(iv):
            a, b = iv
            if t <= a - RAMP or t >= b + RAMP:
                return 0.0
            if t < a:
                return (t - (a - RAMP)) / RAMP
            if t > b:
                return ((b + RAMP) - t) / RAMP
            return 1.0
        up = max([w(iv) for iv in lifts] + [0.0])
        dn = max([w(iv) for iv in dips] + [0.0])
        return VOICE + (LIFT - VOICE) * up - 2.0 * dn * (1 - up)
    pts, t, last = [], 0.0, None
    while t <= ED.DUR + 1e-6:
        v = round(g(t), 2)
        if last is None or abs(v - last[1]) > 1e-6 or abs(g(t + 0.05) - v) > 1e-6:
            pts.append((t, v, 'auto', 'none' if v >= LIFT - 1e-6 else 'high'))
        last = (t, v)
        t = round(t + 0.05, 3)
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in pts]
    dur = round(ED.DUR, 3)
    pts.append({'t': dur, 'gainDb': LIFT, 'interp': 'cosine', 'event': 'end', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    chunks = [[a, b, round(at - a, 3)] for a, b, at, _ in ED.CH]
    return {'id': 'e2a-lastman-v001', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.', 'duration': dur,
            'music': {'src': 'music/cinematic/cine-10.mp3', 'edit_offset': MUSIC_OFF, 'refGainDb': 0.0, 'fadeOut': 1.2,
                      'licence': 'E2A cinematic music library (music/cinematic/library.json, cine-10, active): ElevenLabs Music '
                                 'eleven_music_v2_5 instrumental generated on the E2A account (flow sAIdo6G6uFvhdvAaxyVU), owned by E2A; '
                                 'no new generation for this video'},
            'voice': {'raw': 'template/public/lm/nathaniel-lm-B.mp3',
                      'take': 'ElevenLabs flow 7I9hcydgJDpaHV3wIoqL, take B, TTS node Qb6XTq184VIzFt0naBOR, gen dCDOfniddykdhHRAWPox (30.72 s, 315.5 cr). NEVER regenerate.',
                      'chunks': chunks},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


META = json.load(open('/tmp/lm/plates-meta.json'))
MP = {m['id']: m for m in META['map']}
from lm_lib import M  # noqa: E402


def at(sid, play_t):
    m = MP[sid]
    for (a, pa), (b, pb) in zip(m['remap'], m['remap'][1:]):
        if pb > pa and pa <= play_t <= pb:
            return m['edit'][0] + a + (b - a) * (play_t - pa) / (pb - pa)
    raise ValueError((sid, play_t))


EV = [(0.15, 'HOOK_IMPACT', -16, 'ONE DEFENDER. hook text'),
      (MP['s2']['edit'][0] + 3.0, 'DECISION_FREEZE', -20, 'state B frozen: one defender, two shooters'),
      (at('w1', M['W']['GUESS']), 'THREAT_TAG', -19, 'TOO EARLY: X3 commits to the corner'),
      (at('w1', M['W']['shot_in']), 'FINAL_REVEAL', -20, 'the wing three drops (the mistake)'),
      (MP['r1']['edit'][0], 'SECOND_READ', -19, 'reset to the same state B'),
      (at('r3', M['R']['kick']), 'PASS_REVEAL', -21, 'the pass to the wing (closeout on the flight)'),
      (MP['r4']['edit'][0] + 0.05, 'TACTICAL_TRANSITION', -19, 'wide: both recoveries at the same time'),
      (W('covered', end=True) - 0.1, 'MUSICAL_RESOLUTION', -19, 'both shooters covered')]


def events(voice):
    return {'version': 'master', 'fps': 30, 'voice': voice, 'duration': round(ED.DUR, 3),
            'note': '8 low-key events from the E2A Sound Design Library. Never a ball-bounce sound.',
            'events': [{'t': round(t, 3), 'type': ty, 'rel_db': db, 'visual': v, 'voice_mode': 'under'} for t, ty, db, v in EV],
            'words': '/tmp/lm/edit-words.json'}


out, evout = [a for a in sys.argv[1:] if not a.startswith('--')][:2]
json.dump(spec(), open(out, 'w'), indent=1)
json.dump(events(os.path.join(os.path.dirname(out), '01_VOICEOVER.wav')), open(evout, 'w'), indent=1)
print(out, evout)
