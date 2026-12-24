#!/usr/bin/env python3
"""E2A COACHING LAB 001 audio spec (tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py) and sound events
(tools/audio/e2a_sound_events.py, E2A Sound Design Library only, never a ball-bounce sound).
Voice = ONE Nathaniel take (flow 7dUlrlTgtzuXcb7tqKiR, gen alibME6k1CoL9yffN6cx, 53.44 s, 471 cr). NEVER regenerate. Chunks from
cl_edit.CH (cut only at the midpoints of real silences).
Music = E2A cinematic library cine-09 (heroic 118 BPM, drop 7.7, climax 28.2; ElevenLabs Music on the E2A account, no new
generation), extended by 10 bars for the 60 s edit: music/cinematic/cine-09-cl001-ext.mp3 = [0, 38.0] + [17.66, 45] (integer-bar
jump back, 30 ms crossfade). From 2.75 s: the drop lands on the solution title (4.95), the climax on the demo layup (25.45), the
repeated climax on "make it continuous" (43.8), the track's natural end on the CTA.
  python3 _make-cl-audio-spec.py SPEC.json EVENTS.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import cl_edit as ED  # noqa: E402

MUSIC_SRC, MUSIC_OFF = 'music/cinematic/cine-09-cl001-ext.mp3', 2.75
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
        return VOICE + (LIFT - VOICE) * up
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
    return {'id': 'e2a-coaching-lab-001-v001', 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': dur,
            'music': {'src': MUSIC_SRC, 'edit_offset': MUSIC_OFF, 'refGainDb': 0.0, 'fadeOut': 1.6,
                      'licence': 'E2A cinematic music library (music/cinematic/library.json, cine-09, active): ElevenLabs Music instrumental '
                                 'generated on the E2A account, owned by E2A; 10-bar extension edit only, no new generation'},
            'voice': {'raw': 'template/public/cl/nathaniel-cl001-take-raw.mp3',
                      'take': 'ElevenLabs flow 7dUlrlTgtzuXcb7tqKiR, gen alibME6k1CoL9yffN6cx (53.44 s, 471 cr). NEVER regenerate.',
                      'chunks': [[a, b, round(at - a, 3)] for a, b, at, _ in ED.CH]},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 36},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


META = json.load(open('/tmp/cl/plates-meta.json'))
MP = {m['id']: m for m in META['map']}
E0 = lambda sid: MP[sid]['edit'][0]
PLAY_A = json.load(open(os.path.join(H, '..', '..', '..', 'plays', 'cl-3v2.json')))['marks']


def at(sid, play_t):
    m = MP[sid]
    for (a, pa), (b, pb) in zip(m['remap'], m['remap'][1:]):
        if pb > pa and pa <= play_t <= pb:
            return m['edit'][0] + a + (b - a) * (play_t - pa) / (pb - pa)
    raise ValueError((sid, play_t))


EV = [
    (E0('h2') + 0.02, 'DECISION_FREEZE', -25, 'freeze on the forced shot: MISSED ADVANTAGE'),
    (E0('st') + 0.05, 'TACTICAL_TRANSITION', -26, 'solution title E2A COACHING LAB / DRILL 001'),
    (at('dm', PLAY_A['pass1']), 'OPTION_ACCENT', -28, 'the pass after the top defender stops the ball'),
    (at('dm', PLAY_A['layup_in']), 'FINAL_REVEAL', -25, 'the layup goes in (end of the demo)'),
    (E0('k1') + 0.03, 'GRAPHIC_MOVE', -28, 'coaching point 1 / 3 SPACING'),
    (E0('k2') + 0.03, 'GRAPHIC_MOVE', -28, 'coaching point 2 / 3 FIX THE DEFENDER'),
    (E0('k3') + 0.03, 'GRAPHIC_MOVE', -28, 'coaching point 3 / 3 READ AND REACT'),
    (W('save') - 0.08, 'MUSICAL_RESOLUTION', -25, 'CTA: SAVE THIS FOR YOUR NEXT PRACTICE')]


def events(voice):
    return {'version': 'CL001-V001', 'fps': 30, 'voice': voice, 'duration': round(ED.DUR, 3),
            'note': '8 subtle purposeful accents (freeze, title, pass, finish, three coaching points, CTA). Never a ball-bounce sound.',
            'events': [{'t': round(t, 3), 'type': ty, 'rel_db': db, 'visual': v, 'voice_mode': 'under'} for t, ty, db, v in EV],
            'words': '/tmp/cl/edit-words.json'}


out, evout = [a for a in sys.argv[1:] if not a.startswith('--')][:2]
json.dump(spec(), open(out, 'w'), indent=1)
json.dump(events(os.path.join(os.path.dirname(out), '01_VOICEOVER.wav')), open(evout, 'w'), indent=1)
print(out, evout, 'music', MUSIC_SRC, MUSIC_OFF, 'events', [(round(e[0], 2), e[1]) for e in EV])
