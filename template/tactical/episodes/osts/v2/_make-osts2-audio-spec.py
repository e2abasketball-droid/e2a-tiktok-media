#!/usr/bin/env python3
"""ONE SCREEN. TWO WAYS TO SCORE. V002: audio spec for tools/cinematic/music_director.py + tools/audio/e2a_voice_first_mixer.py,
and the sound events file for tools/audio/e2a_sound_events.py (E2A Sound Design Library only, never a ball-bounce sound).
Voice = ONE Nathaniel take A (flow J8810CZ1tXlez6XMqhaG, gen GbzQoPMoo3FahSanXC2R, 26.24 s). NEVER regenerate. Chunks from
osts_edit.CH, cut only at the midpoints of real silences. Music = ElevenLabs Music eleven_music_v2_5 30 s instrumental generated
for this video (same flow, gen 3bwmXwei6db46WG6XMJv, 225 cr): master from 3.0 s so the video ends while the track resolves
(natural musical tail, no hard stop); trial (OSTS_TRIAL=1) from 1.8 s with the 1.2 s cold open in front of the voice.
  python3 tactical/episodes/osts/_make-osts-audio-spec.py SPEC.json EVENTS.json"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
import osts2_edit as ED  # noqa: E402
TRIAL = ED.TRIAL
COLD = 0.0
MUSIC_OFF = 2.98 if TRIAL else 0.3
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
    """voice-first music automation as a piecewise function (owner V002 §11), then compressed to breakpoints:
    VOICE under speech, LIFT in voice-free gaps >= 0.6 s (after "that's your shot", after the layup, recap match cuts, CTA),
    VOICE - 2 dB under the three intriguing lines ("But the key...", "Now watch four", "But what if...")"""
    ph = phrases()
    lifts = [(a1 + 0.06, b0 - 0.08) for (a0, a1), (b0, b1) in zip(ph, ph[1:]) if b0 - a1 >= 0.6] + [(ph[-1][1] + 0.06, ED.DUR + 1)]
    dips = [] if TRIAL else [(ED.wt('But') - 0.15, ED.wt('ball', end=True) + 0.05), (ED.wt('Now') - 0.15, ED.wt('four', end=True) + 0.05),
            (ED.wt('But', 2) - 0.15, ED.wt('three', 3, end=True) + 0.05)]

    def g(t):
        def w(iv):     # 0..1 membership with RAMP s cosine-free linear edges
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
    pts = sorted(pts, key=lambda p: p[0])
    pts = [{'t': round(t, 3), 'gainDb': g, 'interp': 'cosine', 'event': ev, 'voicePriority': vp, 'duckingEnabled': vp == 'high', 'reason': ''}
           for t, g, ev, vp in pts]
    dur = round(ED.DUR + COLD, 3)
    pts.append({'t': dur, 'gainDb': LIFT, 'interp': 'cosine', 'event': 'end', 'voicePriority': 'none', 'duckingEnabled': False, 'reason': ''})
    chunks = [[a, b, round(at + COLD - a, 3)] for a, b, at, _ in ED.CH]
    return {'id': 'e2a-osts-v002' + ('-trial' if TRIAL else ''), 'note': 'Voice first. Measured + simulated; a human listening pass is still required.',
            'duration': dur,
            'music': {'src': 'template/public/osts/music-osts2.mp3', 'edit_offset': MUSIC_OFF, 'refGainDb': 0.0, 'fadeOut': 0.6,
                      'licence': 'ElevenLabs Music (paid plan), eleven_music_v2_5 30 s instrumental, generated 20 Dec 2026 for this video (V001), flow J8810CZ1tXlez6XMqhaG gen 3bwmXwei6db46WG6XMJv (225 cr); V002 = phrase edit at 100 BPM (bars 6 -> 2 repeated once at a bar line, 30 ms crossfade, 39.6 s), no new generation'},
            'voice': {'raw': 'template/public/osts/nathaniel-osts2-A.mp3',
                      'take': 'ElevenLabs flow J8810CZ1tXlez6XMqhaG, take A, TTS node DnlUn9MhSRV2K7ReIBVe, gen GbzQoPMoo3FahSanXC2R (26.24 s, 278 cr). NEVER regenerate.',
                      'chunks': chunks},
            'automation': pts,
            'duck': {'depthDb': 3.0, 'attackMs': 90, 'releaseMs': 650, 'lookaheadMs': 150, 'thresholdDb': -42, 'maxTotalCutDb': 26},
            'eq': {'midHz': 2700, 'midQ': 0.9, 'midCutDb': -6.0, 'lowMidHz': 900, 'lowMidCutDb': -2.0},
            'master': {'lufs': -14.0, 'limiterDb': -2.3},
            'mixes': {}}


# edit times of the visual events (from the plates remaps in _gen-osts-plates.py / plates-meta.json)
META = json.load(open('/tmp/os2/plates-meta.json'))
MP = {m['id']: m for m in META['map']}


def at(sid, play_t):
    """edit time of a play instant inside shot sid (from the plates remap)"""
    m = MP[sid]
    for (a, pa), (b, pb) in zip(m['remap'], m['remap'][1:]):
        if pb > pa and pa <= play_t <= pb:
            return m['edit'][0] + a + (b - a) * (play_t - pa) / (pb - pa)
    raise ValueError((sid, play_t))


sys.path.insert(0, H)
from osts2_lib import M  # noqa: E402
EV = [(0.20, 'HOOK_IMPACT', -16, 'ONE SCREEN. hook text'),
      (MP['s1']['edit'][0], 'TACTICAL_TRANSITION', -18, 'gold wipe hook -> tactical master'),
      (at('s1', M['A']['offscreen_hit']), 'SCREEN_IMPACT', -18, 'X3 runs into the off-ball screen of 4 (contact)'),
      (MP['rb']['edit'][0], 'SECOND_READ', -18, 'gold wipe into read 02'),
      (MP['rb']['edit'][0] + MP['rb']['remap'][2][0], 'DECISION_FREEZE', -19, 'read 02 suspension: both on 3, 4 free (gold lane)'),
      (at('rb2', M['B']['layup_in']), 'FINAL_REVEAL', -18, 'read 02: the layup drops')]


EVT = [(0.05, 'HOOK_IMPACT', -16, 'trial hook: read 02 opens cold (hard cut, no title card)'),
       (MP['rb']['remap'][2][0], 'DECISION_FREEZE', -19, 'read 02 suspension: both on 3, 4 free (gold lane)'),
       (at('rb2', M['B']['layup_in']) - MP['rb']['edit'][0], 'FINAL_REVEAL', -18, 'read 02: the layup drops'),
       (at('s1', M['A']['offscreen_hit']) + 7.35, 'SCREEN_IMPACT', -18, 'X3 runs into the off-ball screen of 4 (contact)')]


def events(voice):
    ev = sorted(EVT) if TRIAL else EV
    return {'version': 'trial' if TRIAL else 'master', 'fps': 30, 'voice': voice, 'duration': round(ED.DUR + COLD, 3),
            'note': '6 low-key events from the E2A Sound Design Library. Never a ball-bounce sound.',
            'events': [{'t': round(t, 3), 'type': ty, 'rel_db': db, 'visual': v, 'voice_mode': 'under'} for t, ty, db, v in ev],
            'words': '/tmp/os2/edit-words%s.json' % ('-trial' if TRIAL else '')}


out, evout = [a for a in sys.argv[1:] if not a.startswith('--')][:2]
json.dump(spec(), open(out, 'w'), indent=1)
json.dump(events(os.path.join(os.path.dirname(out), '01_VOICEOVER.wav')), open(evout, 'w'), indent=1)
print(out, evout)
