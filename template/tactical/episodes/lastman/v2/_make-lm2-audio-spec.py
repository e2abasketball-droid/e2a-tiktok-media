#!/usr/bin/env python3
"""THE LAST MAN V002 (owner Master Revision Prompt V002 §4: music clearly lower than V001, voice first): audio spec for tools/cinematic/music_director.py +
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
import lm2_edit as ED  # noqa: E402
MUSIC_OFF = 0.0
TRIAL = ED.TRIAL   # LM2_TRIAL=1: trial reel = another E2A library track (cine-09, heroic 118 BPM, no new generation), only the hook-question dip
MUSIC_SRC = 'music/cinematic/cine-09.mp3' if TRIAL else 'music/cinematic/cine-10-lm2-ext.mp3'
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
    dips = [(W("what's") - 0.15, W('move', end=True) + 0.4)] if TRIAL else [(W("what's") - 0.15, W('move', end=True) + 0.4), (W('Now') - 0.15, W('shooters', 2, end=True) + 0.05), (W('Instead') - 0.15, W('difficult', end=True) + 0.05)]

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
    return {'id': 'e2a-lastman-v002' + ('-trial' if TRIAL else ''), 'note': 'Voice first. Measured + simulated; a human listening pass is still required.', 'duration': dur,
            'music': {'src': MUSIC_SRC, **({'licenceTrial': 'E2A cinematic music library cine-09 (active, ElevenLabs Music on the E2A account, owned by E2A), no new generation'} if TRIAL else {}), 'edit_offset': MUSIC_OFF, 'refGainDb': 0.0, 'fadeOut': 1.5 if TRIAL else 1.2,
                      'licence': 'E2A cinematic music library (music/cinematic/library.json, cine-10, active): ElevenLabs Music '
                                 'eleven_music_v2_5 instrumental generated on the E2A account (flow sAIdo6G6uFvhdvAaxyVU), owned by E2A; '
                                 'no new generation for this video; V002: phrase-edited +1 bar (bar 4 after the drop repeated, 30 ms crossfade) so the bed reaches the end card'},
            'voice': {'raw': 'template/public/lm/nathaniel-lm-v2.mp3',
                      'take': 'ElevenLabs flow 7I9hcydgJDpaHV3wIoqL, V002 take (challenge hook), TTS node Bs4YYgqrkdts1igQdX5o, gen s5B1JzpPkxGTahGByOSW (34.88 s, 349 cr). NEVER regenerate.',
                      'chunks': chunks},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 36},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


META = json.load(open('/tmp/lm2/plates-meta.json'))
MP = {m['id']: m for m in META['map']}
from lm2_lib import M  # noqa: E402


def at(sid, play_t):
    m = MP[sid]
    for (a, pa), (b, pb) in zip(m['remap'], m['remap'][1:]):
        if pb > pa and pa <= play_t <= pb:
            return m['edit'][0] + a + (b - a) * (play_t - pa) / (pb - pa)
    raise ValueError((sid, play_t))


EV = [] if TRIAL else [(0.1, 'HOOK_IMPACT', -21, 'BASKETBALL IQ TEST title on frame 0 (short beat under the voice)'),
      (at('w1', M['W']['shot_in']), 'FINAL_REVEAL', -23, 'the wing three drops (the mistake)'),
      (W('covered', end=True) - 0.1, 'MUSICAL_RESOLUTION', -23, 'both shooters covered')]   # trial: voice + music only


def events(voice):
    return {'version': 'V002', 'fps': 30, 'voice': voice, 'duration': round(ED.DUR, 3),
            'note': 'V002 §4: only 3 subtle accents (hook beat, mistake, resolution). Never a ball-bounce sound.',
            'events': [{'t': round(t, 3), 'type': ty, 'rel_db': db, 'visual': v, 'voice_mode': 'under'} for t, ty, db, v in EV],
            'words': '/tmp/lm2/edit-words.json'}


out, evout = [a for a in sys.argv[1:] if not a.startswith('--')][:2]
json.dump(spec(), open(out, 'w'), indent=1)
json.dump(events(os.path.join(os.path.dirname(out), '01_VOICEOVER.wav')), open(evout, 'w'), indent=1)
print(out, evout)
