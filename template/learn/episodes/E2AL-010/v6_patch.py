#!/usr/bin/env python3
"""E2AL-010 V6 voice patch (owner review 2026-12-20, thread "Corregir dobles y outro del Learn 010"). 0 ElevenLabs credits.

Runs in _audio.sh AFTER _voice.py + splice_edge_fix (voice.wav = the V5 voice, sample-identical) and BEFORE the
generator / music / voice-dynamics, so the rest of the chain is the V5 chain:

1. 5:55  "D five stops the ball"  ->  "D three stops the ball" (in the replay of possession 3 the defender in the middle,
   in front of the dribbler, is X3 = D3; the defence is NOT changed). Words-only splice from the SAME Nathaniel take:
   "D three st-" of line 14 ("D three steps up", same sentence start, same 'st' cluster) replaces "D five st-" of line
   58; both cuts sit in digital-level silence (before the D, and inside the 't' closure of 'stops' / 'steps', < -55 dB).
   The source is 0.095 s shorter: the difference goes into the pause BEFORE the line, so nothing after it moves.
2. 6:08-6:11 outro: the 010 "E2A Learn. More than a game." is removed and the VIDEO 1 (E2AL-001) take of the same line
   (tight E2A -> Learn) is placed so that "E2A" starts when the end card is fully on screen (card + 0.6 s, the card's
   fade-in in E2ALearn.tsx Outro). The card time and the edit length stay at their V5 values (e2al010.v6.json).

  python3 learn/episodes/E2AL-010/v6_patch.py        (from template/)
"""
import json, os, subprocess
import numpy as np

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.dirname(os.path.dirname(os.path.dirname(D)))
SR = 48000
VOICE = os.path.join(T, 'public/e2al010/voice.wav')
TAKE001 = os.path.join(T, 'public/e2al001/take-raw.v3.flac')
CFG = json.load(open(os.path.join(D, 'e2al010.v6.json')))

# (1) times in the fitted voice.wav timeline (measured: 10 ms energy + >3.5 kHz ratio, see V6 ENTREGA)
DST = (354.400, 355.125)   # silence before 'D' (line 58)  ->  inside the 't' closure of 'stops'
SRC = (107.890, 108.475)   # silence before 'D' (line 14)  ->  inside the 't' closure of 'steps'
# (2) E2AL-001 take-raw.v3.flac: silence before 'E2A' -> after 'game.' (line 44); onset of 'E2A' at 264.575
SRC001 = (264.555, 267.280)
ONSET001 = 264.575
OLD_OUTRO = (368.10, 371.33)   # 010 'E2A Learn. More than a game.' (silence on both sides)
XF = int(0.004 * SR)


def load(p):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'],
                                        capture_output=True, check=True).stdout, dtype=np.float32).copy()


def save(x, p):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'pcm_s24le', p],
                   input=x.astype(np.float32).tobytes(), check=True)


def fade(seg):
    seg = seg.copy()
    r = np.linspace(0, 1, XF, dtype=np.float32)
    seg[:XF] *= r
    seg[-XF:] *= r[::-1]
    return seg


def main():
    x = load(VOICE)
    n0 = len(x)
    i = lambda t: int(round(t * SR))
    # 1. D five -> D three
    src = fade(x[i(SRC[0]):i(SRC[1])])
    a, b = i(DST[0]), i(DST[1])
    pad = (b - a) - len(src)
    assert 0 <= pad < int(0.15 * SR), pad
    x[a:b] = 0.0
    x[a + pad:b] = src
    # 2. outro: remove the 010 line, place the 001 line at card + lead
    x[i(OLD_OUTRO[0]):i(OLD_OUTRO[1])] = 0.0
    t1 = load(TAKE001)
    seg = fade(t1[i(SRC001[0]):i(SRC001[1])])
    at = CFG['outro_card'] + CFG['outro_voice_lead'] - (ONSET001 - SRC001[0])
    s = i(at)
    assert s > i(OLD_OUTRO[0]) and s + len(seg) < len(x), (at, len(x) / SR)
    x[s:s + len(seg)] += seg
    assert len(x) == n0
    save(x, VOICE)

    # words: line 58 text, line 60 = the 001 word times moved to the new place (same label offset as the take)
    fp = os.path.join(D, 'e2al010.fit.words.json')
    w = json.load(open(fp))
    json.dump(w, open('/tmp/e2al10/fit.words.v5.json', 'w'))   # the music plan keeps the V5 word times (identical bed)
    for k in w:
        if k['line'] == 58 and k['text'] == 'five':
            k['text'] = 'three'
    w001 = json.load(open(os.path.join(os.path.dirname(D), 'E2AL-001', 'e2al001.words.v3.json')))[-6:]
    assert [z['w'] for z in w001] == ['E2A', 'Learn.', 'More', 'than', 'a', 'game.'], w001
    off = at - SRC001[0]
    l60 = [k for k in w if k['line'] == 60]
    assert [k['text'] for k in l60] == [z['w'] for z in w001]
    for k, z in zip(l60, w001):
        k['start'], k['end'] = round(z['s'] + off, 3), round(min(z['e'] + off, CFG['end'] - 0.6), 3)
    json.dump(w, open(fp, 'w'))
    print(f'V6 patch: D three at {DST[0] + pad / SR:.3f} (pad {pad / SR:.3f} s), outro E2A onset at '
          f'{CFG["outro_card"] + CFG["outro_voice_lead"]:.3f} s ({len(seg) / SR:.2f} s from E2AL-001)')


if __name__ == '__main__':
    main()
