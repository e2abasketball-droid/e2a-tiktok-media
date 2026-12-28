#!/usr/bin/env python3
"""ONE SCREEN. TWO WAYS TO SCORE. V001: audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py,
and the sound events file for tools/audio/e2a_sound_events.py (E2A Sound Design Library only, never a ball-bounce sound).
Voice = ONE Nathaniel take (flow J8810CZ1tXlez6XMqhaG, gen GqXkS7uDbrOaXfkmf0pk, 21.55 s). NEVER regenerate. Chunks from
osts_edit.CH, cut only at the midpoints of real silences. Music = ElevenLabs Music eleven_music_v2_5 30 s instrumental generated
for this video (same flow, gen 3bwmXwei6db46WG6XMJv, 225 cr): master from 3.0 s so the video ends while the track resolves
(natural musical tail, no hard stop); trial (OSTS_TRIAL=1) from 1.8 s with the 1.2 s cold open in front of the voice.
  python3 tactical/episodes/osts/_make-osts-audio-spec.py SPEC.json EVENTS.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import osts_edit as ED  # noqa: E402
TRIAL = ED.TRIAL
COLD = 1.2 if TRIAL else 0.0
MUSIC_OFF = 1.8 if TRIAL else 3.0
VOICE, LIFT, RAMP = -12.5, -11.0, 0.25


def phrases():
    ws = ED.edit_words()
    out, cur = [], [ws[0]]
    for w in ws[1:]:
        if w['start'] - cur[-1]['end'] > 0.35:
            out.append((cur[0]['start'] + COLD, cur[-1]['end'] + COLD))
            cur = [w]
        else:
            cur.append(w)
    out.append((cur[0]['start'] + COLD, cur[-1]['end'] + COLD))
    return out


def spec():
    pts = [(0.0, LIFT if TRIAL else VOICE, 'start', 'none' if TRIAL else 'high')]
    ph = phrases()
    if TRIAL:
        pts += [(ph[0][0] - 0.08 - RAMP, LIFT, 'cold open (music only)', 'none'), (ph[0][0] - 0.08, VOICE, 'voice in', 'high')]
    for (a0, a1), (b0, b1) in zip(ph, ph[1:]):
        if b0 - a1 < 0.6:
            continue
        up0, dn1 = a1 + 0.06, b0 - 0.08
        pts += [(up0, VOICE, 'gap starts', 'high'), (up0 + RAMP, LIFT, 'music breath (voice-free)', 'none'),
                (dn1 - RAMP, LIFT, 'gap ends', 'none'), (dn1, VOICE, 'voice back', 'high')]
    last = ph[-1][1] + 0.06
    pts += [(last, VOICE, 'last word ends', 'high'), (last + RAMP, LIFT, 'CTA (music only, resolving)', 'none')]
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in pts]
    dur = round(ED.DUR + COLD, 3)
    pts.append({'t': dur, 'gainDb': LIFT, 'interp': 'cosine', 'event': 'end', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    chunks = [[a, b, round(at + COLD - a, 3)] for a, b, at, _ in ED.CH]
    return {'id': 'e2a-osts-v001' + ('-trial' if TRIAL else ''), 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': dur,
            'music': {'src': 'template/public/osts/music-osts.mp3', 'edit_offset': MUSIC_OFF, 'refGainDb': 0.0, 'fadeOut': 0.6,
                      'licence': 'ElevenLabs Music (paid plan), eleven_music_v2_5 30 s instrumental, generated 20 Dec 2026 for this video, flow J8810CZ1tXlez6XMqhaG gen 3bwmXwei6db46WG6XMJv (225 cr)'},
            'voice': {'raw': 'template/public/osts/nathaniel-osts-raw.mp3',
                      'take': 'ElevenLabs flow J8810CZ1tXlez6XMqhaG, TTS node N1MEr4MIV6wsmtXShIbK, gen GqXkS7uDbrOaXfkmf0pk (21.55 s, 188 cr). NEVER regenerate.',
                      'chunks': chunks},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


# edit times of the visual events (from the plates remaps in _gen-osts-plates.py / plates-meta.json)
EV = [(0.20, 'HOOK_IMPACT', -16, 'ONE SCREEN. hook text'),
      (2.35, 'TACTICAL_TRANSITION', -18, 'gold wipe hook -> tactical master'),
      (8.157, 'SCREEN_IMPACT', -18, 'X3 runs into the off-ball screen of 4 (contact)'),
      (9.827, 'DECISION_FREEZE', -19, 'read 01 decision micro-freeze (3 catches, X3 trailing)'),
      (12.70, 'SECOND_READ', -18, 'gold wipe into read 02'),
      (17.463, 'FINAL_REVEAL', -18, 'read 02: the layup drops')]


def events(voice):
    ev = [e for e in EV if not (TRIAL and e[1] in ('TACTICAL_TRANSITION', 'SECOND_READ'))]
    ev = [(0.05, 'HOOK_IMPACT', -16, 'cold open hit')] + [(t + COLD, *r) for t, *r in ev if t > 1.0] if TRIAL else ev
    return {'version': 'trial' if TRIAL else 'master', 'fps': 30, 'voice': voice, 'duration': round(ED.DUR + COLD, 3),
            'note': '6 low-key events from the E2A Sound Design Library. Never a ball-bounce sound.',
            'events': [{'t': round(t, 3), 'type': ty, 'rel_db': db, 'visual': v, 'voice_mode': 'under'} for t, ty, db, v in ev],
            'words': '/tmp/os/edit-words%s.json' % ('-trial-shift' if TRIAL else '')}


out, evout = [a for a in sys.argv[1:] if not a.startswith('--')][:2]
json.dump(spec(), open(out, 'w'), indent=1)
json.dump(events(os.path.join(os.path.dirname(out), '01_VOICEOVER.wav')), open(evout, 'w'), indent=1)
print(out, evout)
