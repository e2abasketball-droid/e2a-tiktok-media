#!/usr/bin/env python3
"""ZONE OVERLOAD V001 audio spec (tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py) and sound events
file (tools/audio/e2a_sound_events.py, E2A Sound Design Library only, never a ball-bounce sound).
Voice = ONE Nathaniel take (flow lhsy4LByT0cQa4Mh9hG3, gen hVAwfF1Wf4F8kO2eGPSf, 41.2 s, 347 cr). NEVER regenerate. Chunks from
zo_edit.CH (cut only at the midpoints of real silences); ZO_HOOK picks the hook chunk.
Music = E2A cinematic library (music/cinematic/library.json, ElevenLabs Music on the E2A account, no new generation):
  master / hook B / hook C: cine-10 (hybrid 126 BPM, 45 s, drop 7.5, climax 30.25) from 4.5 s (+|SHIFT| for B/C): the drop
  lands on "without shooting a single three", the climax on the finish after the WIDE OPEN freeze, the track's natural end
  (43.2 s) on the last frame;
  trial (--trial, hook B): cine-09 (heroic 118 BPM, drop 7.7, climax 28.2) from 5.15 s: climax on the WIDE OPEN of the trial.
  python3 _make-zo-audio-spec.py SPEC.json EVENTS.json [--trial]"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import zo_edit as ED  # noqa: E402
from zo_lib import M  # noqa: E402

TRIAL = '--trial' in sys.argv
SH = ED.SHIFT
MUSIC_SRC = 'music/cinematic/cine-09.mp3' if TRIAL else 'music/cinematic/cine-10.mp3'
MUSIC_OFF = 5.15 if TRIAL else round(4.5 - SH, 3)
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
    # calmer under "And here's the detail." (the intrigue beat) and the second read
    dips = [(W('And') - 0.15, W('detail', end=True) + 0.3), (W('If') - 0.15, W('attacking', end=True) + 0.1)]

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
    return {'id': 'e2a-zone-overload-v001-' + ED.HOOK + ('-trial' if TRIAL else ''), 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': dur,
            'music': {'src': MUSIC_SRC, 'edit_offset': MUSIC_OFF, 'refGainDb': 0.0, 'fadeOut': 1.4,
                      'licence': 'E2A cinematic music library (music/cinematic/library.json, %s, active): ElevenLabs Music eleven_music_v2_5 '
                                 'instrumental generated on the E2A account, owned by E2A; no new generation for this video' % MUSIC_SRC.split('/')[-1][:-4]},
            'voice': {'raw': 'template/public/zo/nathaniel-zo-take-raw.mp3',
                      'take': 'ElevenLabs flow lhsy4LByT0cQa4Mh9hG3, gen hVAwfF1Wf4F8kO2eGPSf (41.2 s, 347 cr; hook A + body + hook B + hook C). NEVER regenerate.',
                      'chunks': chunks},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 36},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


META = json.load(open('/tmp/zo/plates-meta.json'))
MP = {m['id']: m for m in META['map']}
Mm, Ms = M['M'], M['S']


def at(sid, play_t, pk=None):
    m = MP[sid]
    for (a, pa), (b, pb) in zip(m['remap'], m['remap'][1:]):
        if pb > pa and pa <= play_t <= pb:
            return m['edit'][0] + a + (b - a) * (play_t - pa) / (pb - pa) + SH
    raise ValueError((sid, play_t))


E0 = lambda sid: MP[sid]['edit'][0] + SH
EV = [] if TRIAL else [
    (W('destroy') - 0.03 if ED.HOOK == 'A' else 0.08, 'HOOK_IMPACT', -21, 'hook title on (DESTROY THE 2-3 ZONE / hook B-C title)'),
    (at('s1', Mm['stepup_hit']), 'SCREEN_IMPACT', -25, 'X1 runs into the step-up screen'),
    (at('s2', Mm['X3_STEP']), 'DEFENSIVE_SHIFT', -26, 'the low defender leaves his spot (force the help)'),
    (at('s3', Mm['pinMid_hit']), 'SCREEN_IMPACT', -26, 'O4 pins the middle defender'),
    (E0('s4') + 0.02, 'DECISION_FREEZE', -25, 'frozen low baseline camera: "here\'s the detail"'),
    (E0('s6a') + 0.02, 'FINAL_REVEAL', -22, 'WIDE OPEN freeze on the catch'),
    (E0('s7') + 0.02, 'SECOND_READ', -26, 'read 2: the low defender stays'),
    (W('make') - 0.05, 'MUSICAL_RESOLUTION', -24, 'MAKE IT MOVE.')]


def events(voice):
    return {'version': 'V001' + ('' if ED.HOOK == 'A' else '-' + ED.HOOK), 'fps': 30, 'voice': voice, 'duration': round(ED.DUR, 3),
            'note': '8 subtle purposeful accents (hook, screen, help, pin, freeze, wide open, read 2, resolution). Never a ball-bounce sound.',
            'events': [{'t': round(t, 3), 'type': ty, 'rel_db': db, 'visual': v, 'voice_mode': 'under'} for t, ty, db, v in EV],
            'words': '/tmp/zo/edit-words-%s.json' % ED.HOOK}


out, evout = [a for a in sys.argv[1:] if not a.startswith('--')][:2]
json.dump(spec(), open(out, 'w'), indent=1)
json.dump(events(os.path.join(os.path.dirname(out), '01_VOICEOVER.wav')), open(evout, 'w'), indent=1)
print(out, evout, 'music', MUSIC_SRC, MUSIC_OFF, 'events', [(round(e[0], 2), e[1]) for e in EV])
